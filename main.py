import sys, os
from PyQt5.QtWidgets import QApplication, QMainWindow
from PyQt5.QtGui import QFont, QIcon
from ui import MainPanel

APP_TITLE = "Folder Report"

def apply_qss(app):
    qss_path = os.path.join(os.path.dirname(__file__), "styles", "elegant.qss")
    if os.path.exists(qss_path):
        with open(qss_path, "r", encoding="utf-8") as f:
            app.setStyleSheet(f.read())

def main():
    app = QApplication(sys.argv)
    app.setApplicationName(APP_TITLE)
    app.setFont(QFont("Segoe UI", 10))   # nice modern Windows font
    apply_qss(app)

    win = QMainWindow()
    win.setWindowTitle(APP_TITLE)
    win.setWindowIcon(QIcon(os.path.join("styles", "app_icon.ico")))  # ← custom icon added here
    win.setMinimumSize(980, 640)

    central = MainPanel()
    win.setCentralWidget(central)

    win.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()