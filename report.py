import io
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

from analysis import analyze_email

NAVY = colors.HexColor("#1e3a8a")
RED = colors.HexColor("#dc2626")
GREEN = colors.HexColor("#16a34a")
LIGHT = colors.HexColor("#e0e7ff")


def risk_level(probability):
    if probability >= 70:
        return "High risk"
    if probability >= 40:
        return "Suspicious"
    return "Low risk"


def build_report_pdf(scan, username):
    """Creates a PDF for one saved scan and returns the file as bytes."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=20 * mm,
        rightMargin=20 * mm,
        topMargin=20 * mm,
        bottomMargin=20 * mm,
        title="Phishing Scan Report",
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("ReportTitle", parent=styles["Title"], textColor=NAVY)
    heading_style = ParagraphStyle("ReportHeading", parent=styles["Heading2"], textColor=NAVY)
    body = styles["BodyText"]
    note_style = ParagraphStyle("ReportNote", parent=styles["BodyText"], fontSize=8, textColor=colors.grey)

    prediction = scan["prediction"]
    probability = scan["phishing_probability"]
    is_phishing = prediction == "Phishing"

    # Checks the saved preview again to list links and suspicious wording
    analysis = analyze_email(scan["email_preview"])

    story = []
    story.append(Paragraph("Email Phishing Scan Report", title_style))
    story.append(Paragraph("Account: " + escape(username), body))
    story.append(Paragraph("Scanned on: " + escape(scan["scanned_at"]), body))
    story.append(Spacer(1, 10))

    summary = Table(
        [
            ["Result", prediction.upper()],
            ["Phishing risk score", str(probability) + "%"],
            ["Risk level", risk_level(probability)],
        ],
        colWidths=[60 * mm, 100 * mm],
    )
    summary.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), LIGHT),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#94a3b8")),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTNAME", (1, 0), (1, 0), "Helvetica-Bold"),
        ("TEXTCOLOR", (1, 0), (1, 0), RED if is_phishing else GREEN),
        ("PADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(summary)
    story.append(Spacer(1, 16))

    story.append(Paragraph("Email preview", heading_style))
    story.append(Paragraph(escape(scan["email_preview"]), body))
    story.append(Paragraph("Only the first 200 characters of each email are saved, for privacy.", note_style))
    story.append(Spacer(1, 10))

    story.append(Paragraph("Links found: " + str(analysis["links_found"]), heading_style))
    if not analysis["links"]:
        story.append(Paragraph("No links found in this email.", body))
    for link in analysis["links"]:
        if link["warnings"]:
            text = "<b>" + escape(link["url"]) + "</b>: " + escape("; ".join(link["warnings"]))
        else:
            text = escape(link["url"]) + " (no warnings)"
        story.append(Paragraph("&bull; " + text, body))
    story.append(Spacer(1, 10))

    story.append(Paragraph("Suspicious writing patterns", heading_style))
    if analysis["text_findings"]:
        for finding in analysis["text_findings"]:
            story.append(Paragraph("&bull; " + escape(finding), body))
    else:
        story.append(Paragraph("No common phishing wording detected.", body))
    story.append(Spacer(1, 16))

    story.append(Paragraph(
        "Note: the link and wording checks used the saved preview, so they may not cover the whole email. "
        "This report is an estimate from a machine learning model and is not guaranteed proof of phishing. "
        "Never click links or open attachments from emails you do not trust.",
        note_style,
    ))

    doc.build(story)
    return buffer.getvalue()