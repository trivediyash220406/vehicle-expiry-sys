import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT

OUT_DIR = "challans_pdf"


def generate_pdf(challan) -> str:
    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, f"challan_{challan.id}.pdf")

    doc = SimpleDocTemplate(path, pagesize=A4,
                            rightMargin=20 * mm, leftMargin=20 * mm,
                            topMargin=20 * mm, bottomMargin=20 * mm)

    styles = getSampleStyleSheet()
    title_s = ParagraphStyle("T", parent=styles["Title"], fontSize=20,
                              textColor=colors.HexColor("#1e293b"),
                              alignment=TA_CENTER, spaceAfter=4)
    sub_s   = ParagraphStyle("S", parent=styles["Normal"], fontSize=11,
                              alignment=TA_CENTER, textColor=colors.grey, spaceAfter=14)
    note_s  = ParagraphStyle("N", parent=styles["Normal"], fontSize=10,
                              alignment=TA_CENTER, textColor=colors.red)

    story = []

    story.append(Paragraph("TRAFFIC CHALLAN", title_s))
    story.append(Paragraph("Vehicle Expiry Enforcement System — Official Notice", sub_s))
    story.append(HRFlowable(width="100%", thickness=2,
                             color=colors.HexColor("#4f46e5")))
    story.append(Spacer(1, 8 * mm))

    data = [
        ["Challan ID",    f"#{challan.id}",          "Issue Date",   challan.issue_date],
        ["Plate Number",  challan.plate_number,       "Fine Amount",  f"Rs. {challan.amount:,}"],
        ["Owner Name",    challan.owner_name,         "Reg. Expiry",  challan.expiry_date],
        ["Phone",         challan.owner_phone,        "Status",       "UNPAID"],
        ["Email",         challan.owner_email,        "",             ""],
        ["Violation",     challan.reason,             "",             ""],
    ]

    light_blue = colors.HexColor("#e0e7ff")
    tbl = Table(data, colWidths=[40 * mm, 70 * mm, 38 * mm, 42 * mm])
    tbl.setStyle(TableStyle([
        ("BACKGROUND",  (0, 0), (0, -1), light_blue),
        ("BACKGROUND",  (2, 0), (2, -1), light_blue),
        ("FONTNAME",    (0, 0), (-1, -1), "Helvetica"),
        ("FONTNAME",    (0, 0), (0, -1),  "Helvetica-Bold"),
        ("FONTNAME",    (2, 0), (2, -1),  "Helvetica-Bold"),
        ("FONTSIZE",    (0, 0), (-1, -1), 10),
        ("GRID",        (0, 0), (-1, -1), 0.5, colors.grey),
        ("VALIGN",      (0, 0), (-1, -1), "MIDDLE"),
        ("PADDING",     (0, 0), (-1, -1), 6),
        ("SPAN",        (1, 4), (3, 4)),
        ("SPAN",        (1, 5), (3, 5)),
    ]))
    story.append(tbl)
    story.append(Spacer(1, 12 * mm))

    story.append(HRFlowable(width="100%", thickness=1, color=colors.red))
    story.append(Spacer(1, 4 * mm))
    story.append(Paragraph(
        "⚠  Pay this challan within 30 days and renew your vehicle registration "
        "at the nearest RTO. Failure to comply may lead to further legal action "
        "including vehicle impoundment.",
        note_s,
    ))

    doc.build(story)
    return path
