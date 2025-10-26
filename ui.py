from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QTableWidget,
    QTableWidgetItem, QHeaderView, QStatusBar, QFileDialog,
    QLabel, QLineEdit, QComboBox, QDateEdit, QTimeEdit
)
from PyQt5.QtCore import Qt, QDate, QTime
from PyQt5.QtGui import QColor, QBrush
from pdf_report import build_pdf_report
from scanner import assign_state
from email_sender import send_pdf_report
from scheduler import AutoScheduler
import os, time
from datetime import datetime

NEGLECT_RANGES = {
    "green": [0, 3],
    "amber": [4, 14],
    "red":   [15, 9999],
}

class MainPanel(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Folder Report")
        self.selected_files = []
        self.email_list = []
        self.scheduler = None

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        # --- Email input section ---
        email_row = QHBoxLayout()
        email_row.addWidget(QLabel("Email addresses (comma-separated):"))
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("example1@email.com, example2@email.com")
        email_row.addWidget(self.email_input)

        self.btn_edit_email = QPushButton("Edit")
        self.btn_save_email = QPushButton("Save")
        email_row.addWidget(self.btn_edit_email)
        email_row.addWidget(self.btn_save_email)
        layout.addLayout(email_row)

        # --- Auto Scheduler section ---
        schedule_row = QHBoxLayout()
        schedule_row.addWidget(QLabel("Schedule Date:"))
        self.date_picker = QDateEdit()
        self.date_picker.setDate(QDate.currentDate())
        self.date_picker.setCalendarPopup(True)
        schedule_row.addWidget(self.date_picker)

        schedule_row.addWidget(QLabel("Time:"))
        self.time_picker = QTimeEdit()
        self.time_picker.setTime(QTime.currentTime())
        schedule_row.addWidget(self.time_picker)

        schedule_row.addWidget(QLabel("Frequency:"))
        self.freq_dropdown = QComboBox()
        self.freq_dropdown.addItems([
            "Hourly", "Daily", "Every 2 Days", "Every 3 Days",
            "Weekly", "Fortnightly", "Monthly", "Every 6 Months", "Yearly"
        ])
        schedule_row.addWidget(self.freq_dropdown)

        self.btn_schedule = QPushButton("Send PDF Report")
        schedule_row.addWidget(self.btn_schedule)
        layout.addLayout(schedule_row)

        # --- Top buttons ---
        top = QHBoxLayout()
        self.btn_pick = QPushButton("Add Folder")
        self.btn_generate = QPushButton("Generate PDF")
        top.addWidget(self.btn_pick)
        top.addStretch(1)
        top.addWidget(self.btn_generate)
        layout.addLayout(top)

        # --- Table ---
        self.table = QTableWidget(0, 6)
        self.table.setAlternatingRowColors(True)
        self.table.setHorizontalHeaderLabels([
            "File Path", "File Name", "Size (KB)",
            "Last Modified", "Neglect Time", "State"
        ])
        hdr = self.table.horizontalHeader()
        hdr.setSectionResizeMode(0, QHeaderView.Stretch)
        hdr.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        hdr.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        hdr.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        hdr.setSectionResizeMode(4, QHeaderView.ResizeToContents)
        hdr.setSectionResizeMode(5, QHeaderView.ResizeToContents)
        layout.addWidget(self.table, 1)

        font = self.table.font()
        font.setPointSize(12)
        self.table.setFont(font)

        # --- Status bar ---
        self.status = QStatusBar()
        layout.addWidget(self.status)

        # Wire buttons
        self.btn_pick.clicked.connect(self.add_folder)
        self.btn_generate.clicked.connect(self.generate_pdf)
        self.btn_generate.setEnabled(False)
        self.btn_save_email.clicked.connect(self.save_emails)
        self.btn_edit_email.clicked.connect(self.edit_emails)
        self.btn_schedule.clicked.connect(self.schedule_report)

    def save_emails(self):
        raw = self.email_input.text()
        emails = [e.strip() for e in raw.split(",") if e.strip()]
        self.email_list = emails
        self.email_input.clear()
        self.status.showMessage(f"Saved {len(emails)} email(s)")

    def edit_emails(self):
        self.email_input.setText(", ".join(self.email_list))
        self.status.showMessage("Loaded saved emails for editing")

    def schedule_report(self):
        date = self.date_picker.date().toPyDate()
        time_ = self.time_picker.time().toPyTime()
        freq = self.freq_dropdown.currentText()
        start_dt = datetime.combine(date, time_)

        def scheduled_task():
            self.status.showMessage("Auto Scheduler triggered PDF generation")
            self.generate_pdf()

        self.scheduler = AutoScheduler(start_dt, freq, scheduled_task)
        self.status.showMessage(f"Auto Scheduler started: {start_dt} every {freq}")

    def add_folder(self):
        folder = QFileDialog.getExistingDirectory(
            self,
            "Select a folder to scan",
            os.path.expanduser("~")
        )
        if not folder:
            self.status.showMessage("No folder selected.")
            return

        new_files = []
        for root, _, files in os.walk(folder):
            for name in files:
                full_path = os.path.join(root, name)
                if full_path not in self.selected_files:
                    new_files.append(full_path)

        if not new_files:
            self.status.showMessage("No new files found in folder.")
            return

        self.selected_files.extend(new_files)
        self.populate_table_from_files(new_files)
        self.btn_generate.setEnabled(True)
        self.status.showMessage(f"Added {len(new_files)} file(s). Total: {len(self.selected_files)}")

    def populate_table_from_files(self, files):
        hl_neglect = QBrush(QColor("#FFFBEB"))
        now = time.time()

        for fp in files:
            try:
                st = os.stat(fp)
            except Exception:
                continue

            name = os.path.basename(fp)
            size_kb = round(st.st_size / 1024.0, 1)
            last_modified_dt = datetime.fromtimestamp(st.st_mtime)
            seconds = int(now - st.st_mtime)

            days = seconds // 86400
            hours = (seconds % 86400) // 3600
            mins = (seconds % 3600) // 60
            neglect_str = f"{days} days {hours} hrs {mins} mins"

            state = assign_state(days, NEGLECT_RANGES)
            circle = "🟢" if state == "green" else ("🟠" if state == "amber" else "🔴")
            circle_item = QTableWidgetItem(circle)
            circle_item.setTextAlignment(Qt.AlignCenter)

            r = self.table.rowCount()
            self.table.insertRow(r)
            self.table.setRowHeight(r, 80)

            items = [
                QTableWidgetItem(fp),
                QTableWidgetItem(name),
                QTableWidgetItem(str(size_kb)),
                QTableWidgetItem(last_modified_dt.strftime("%Y-%m-%d %H:%M")),
                QTableWidgetItem(neglect_str),
                circle_item
            ]

            items[4].setBackground(hl_neglect)

            for it in items:
                it.setFlags(it.flags() & ~Qt.ItemIsEditable)

            for c, it in enumerate(items):
                self.table.setItem(r, c, it)

    def generate_pdf(self):
        if self.table.rowCount() == 0:
            self.status.showMessage("No data to export.")
            return

        out_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save PDF report",
            "report.pdf",
            "PDF Files (*.pdf)"
        )
        if not out_path:
            self.status.showMessage("Export cancelled.")
            return

        rows = []
        for r in range(self.table.rowCount()):
            row = []
            for c in range(self.table.columnCount()):
                item = self.table.item(r, c)
                row.append(item.text() if item else "")
            rows.append(row)

        try:
            build_pdf_report(out_path, rows)
            self.status.showMessage(f"PDF saved: {out_path}")
        except Exception as e:
            self.status.showMessage(f"PDF failed: {e}")
            return

        if self.email_list:
            try:
                send_pdf_report(out_path, self.email_list)
                self.status.showMessage(f"PDF emailed to: {', '.join(self.email_list)}")
            except Exception as e:
                self.status.showMessage(f"Email failed: {e}")
        else:
            self.status.showMessage("No email addresses saved.")