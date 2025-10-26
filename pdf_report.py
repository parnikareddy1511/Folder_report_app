from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors

def _state_color(neglect_days: int):
    if neglect_days <= 3:
        return "Green", colors.HexColor("#10B981")   # green
    elif neglect_days <= 14:
        return "Amber", colors.HexColor("#FBBF24")   # lighter amber
    else:
        return "Red", colors.HexColor("#EF4444")     # red

def _extract_days_only(neglect_str: str) -> int:
    """Extracts just the number of days from a string like '12 days 3 hrs 5 mins'"""
    try:
        parts = neglect_str.split()
        for i, part in enumerate(parts):
            if part.lower().startswith("day"):
                return int(parts[i - 1])
    except Exception:
        pass
    return 0  # fallback if parsing fails

def build_pdf_report(out_path: str, rows):
    """
    rows: [ [File Path, File Name, Size (KB), Last Modified, Neglect Time, StateEmoji], ... ]
    We recompute state color from Neglect (days), so the PDF is always accurate.
    """
    doc = SimpleDocTemplate(
        out_path,
        pagesize=landscape(A4),
        rightMargin=18, leftMargin=18, topMargin=22, bottomMargin=22
    )

    # Header
    data = [[
        "File Path", "File Name", "Size (KB)",
        "Last Modified", "Neglect Time", "State"
    ]]

    # Body
    body = []
    for r in rows:
        path, name, size_kb, last_mod, neglect_str, _ = r
        neglect_days = _extract_days_only(neglect_str)
        _, state_rgb = _state_color(neglect_days)
        bullet = "●"
        state_para = Paragraph(
            f'<para align="center"><font color="{state_rgb.hexval()}">{bullet}</font></para>',
            ParagraphStyle("state", alignment=1, fontSize=9)
        )
        body.append([path, name, size_kb, last_mod, neglect_str, state_para])

    data.extend(body)

    table = Table(data, repeatRows=1)
    ts = TableStyle([
        # header
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#F9FAFB")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.HexColor("#111827")),
        ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE", (0,0), (-1,0), 11),
        ("ALIGN", (0,0), (-1,0), "LEFT"),
        # body
        ("FONTNAME", (0,1), (-1,-1), "Helvetica"),
        ("FONTSIZE", (0,1), (-1,-1), 9),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, colors.HexColor("#FAFAFB")]),
        ("GRID", (0,0), (-1,-1), 0.25, colors.HexColor("#E5E7EB")),
        ("LEFTPADDING", (0,0), (-1,-1), 6),
        ("RIGHTPADDING", (0,0), (-1,-1), 6),
        ("TOPPADDING", (0,0), (-1,-1), 4),
        ("BOTTOMPADDING", (0,0), (-1,-1), 4),
        # column highlights
        ("BACKGROUND", (4,1), (4,-1), colors.HexColor("#FFFBEB")),  # Neglect Time
        ("BACKGROUND", (5,1), (5,-1), colors.HexColor("#ECFEFF")),  # State
    ])
    table.setStyle(ts)

    doc.build([Spacer(1, 8), table])