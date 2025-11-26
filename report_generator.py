# report_generator.py
import os
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import inch
from docx import Document


def generate_report_txt(summaries: list, report_name: str = "research_report.txt") -> str:
    """
    Generate a plain text report.
    """
    report_folder = "reports"
    os.makedirs(report_folder, exist_ok=True)
    report_path = os.path.join(report_folder, report_name)

    with open(report_path, "w", encoding="utf-8") as f:
        f.write("=== RESEARCH REPORT ===\n\n")
        for s in summaries:
            f.write(f"Source: {s['file_path']}\n")
            f.write(f"Summary:\n{s['summary']}\n")
            f.write("=" * 50 + "\n")
    return report_path


def generate_report_pdf(summaries: list, report_name: str = "research_report.pdf") -> str:
    report_folder = "reports"
    os.makedirs(report_folder, exist_ok=True)
    report_path = os.path.join(report_folder, report_name)

    # PDF setup
    doc = SimpleDocTemplate(report_path, pagesize=A4)
    styles = getSampleStyleSheet()
    story = []

    title = Paragraph("<b>Research Report</b>", styles["Title"])
    story.append(title)
    story.append(Spacer(1, 0.2 * inch))

    for s in summaries:
        src = Paragraph(f"<b>Source:</b> {s['file_path']}", styles["Heading3"])
        story.append(src)
        story.append(Spacer(1, 0.1 * inch))

        summary = Paragraph(s["summary"].replace("\n", "<br/>"), styles["BodyText"])
        story.append(summary)
        story.append(Spacer(1, 0.3 * inch))

    doc.build(story)
    return report_path


def generate_report_html(summaries: list, report_name: str = "research_report.html") -> str:
    """
    Generate an HTML report.
    """
    report_folder = "reports"
    os.makedirs(report_folder, exist_ok=True)
    report_path = os.path.join(report_folder, report_name)

    html_content = "<html><head><title>Research Report</title></head><body>"
    html_content += "<h1>Research Assistant Report</h1>"
    for s in summaries:
        html_content += f"<h2>Source: {s['file_path']}</h2>"
        html_content += f"<p>{s['summary']}</p><hr>"
    html_content += "</body></html>"

    with open(report_path, "w", encoding="utf-8") as f:
        f.write(html_content)
    return report_path


def generate_report_docx(summaries: list, report_name: str = "research_report.docx") -> str:
    """
    Generate a DOCX report.
    """
    report_folder = "reports"
    os.makedirs(report_folder, exist_ok=True)
    report_path = os.path.join(report_folder, report_name)

    doc = Document()
    doc.add_heading("Research Assistant Report", 0)

    for s in summaries:
        doc.add_heading(f"Source: {s['file_path']}", level=1)
        doc.add_paragraph(s["summary"])

    doc.save(report_path)
    return report_path
