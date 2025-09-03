from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
import io

def build_pdf(english_level: str, topic: str, article: str, questions=None, solutions=None) -> bytes:
    """
    Create a PDF with the article, questions (if any), and answer key (if present).
    Returns raw PDF bytes suitable for st.download_button.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    flowables = []

    # Header
    flowables.append(Paragraph(f"<b>{topic}</b>", styles["Title"]))
    flowables.append(Paragraph(f"Level: {english_level}", styles["Normal"]))
    flowables.append(Spacer(1, 12))

    # Article
    flowables.append(Paragraph("<b>Article</b>", styles["Heading2"]))
    for p in (article or "").split("\n\n"):
        if p.strip():
            flowables.append(Paragraph(p.strip(), styles["Normal"]))
            flowables.append(Spacer(1, 8))

    # Questions
    if questions:
        flowables.append(Paragraph("<b>Questions</b>", styles["Heading2"]))
        for i, q in enumerate(questions, 1):
            flowables.append(Paragraph(f"{q['question']}", styles["Normal"]))
            for opt in q.get("options", []):
                flowables.append(Paragraph(f"- {opt}", styles["Normal"]))
            flowables.append(Spacer(1, 6))

    # Solutions
    if solutions:
        flowables.append(Paragraph("<b>Answer Key</b>", styles["Heading2"]))
        for line in solutions:
            flowables.append(Paragraph(line, styles["Normal"]))

    # Build PDF
    doc.build(flowables)
    pdf_bytes = buffer.getvalue()
    buffer.close()
    return pdf_bytes