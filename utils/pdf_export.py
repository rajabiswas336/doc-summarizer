"""
utils/pdf_export.py
Generate a styled PDF report from summary results using ReportLab.
"""

from datetime import datetime


def generate_pdf_report(results: list) -> bytes:
    """Return PDF bytes for a list of {name, summary, link, status} dicts."""
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import cm
        from reportlab.lib import colors
        from reportlab.platypus import (
            SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
        )
        import io

        buf = io.BytesIO()
        doc = SimpleDocTemplate(
            buf,
            pagesize=A4,
            leftMargin=2 * cm,
            rightMargin=2 * cm,
            topMargin=2 * cm,
            bottomMargin=2 * cm,
        )

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            "Title", parent=styles["Title"],
            fontSize=22, textColor=colors.HexColor("#1a1a2e"),
            spaceAfter=6,
        )
        subtitle_style = ParagraphStyle(
            "Subtitle", parent=styles["Normal"],
            fontSize=10, textColor=colors.HexColor("#666"),
            spaceAfter=20,
        )
        heading_style = ParagraphStyle(
            "DocHeading", parent=styles["Heading2"],
            fontSize=13, textColor=colors.HexColor("#16213e"),
            spaceBefore=14, spaceAfter=4,
        )
        body_style = ParagraphStyle(
            "Body", parent=styles["Normal"],
            fontSize=10, leading=15,
            textColor=colors.HexColor("#333"),
        )
        error_style = ParagraphStyle(
            "Error", parent=body_style,
            textColor=colors.HexColor("#c0392b"),
        )

        story = []
        story.append(Paragraph("Document Summarizer Report", title_style))
        story.append(Paragraph(
            f"Generated on {datetime.now().strftime('%B %d, %Y at %H:%M')}  •  {len(results)} document(s)",
            subtitle_style,
        ))
        story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#1a1a2e")))
        story.append(Spacer(1, 0.4 * cm))

        for i, item in enumerate(results, 1):
            name = item.get("name", "Untitled")
            summary = item.get("summary", "")
            link = item.get("link", "")
            status = item.get("status", "success")

            story.append(Paragraph(f"{i}. {name}", heading_style))

            if link and link != "#":
                story.append(Paragraph(
                    f'<link href="{link}"><font color="#2980b9">Open in Google Drive ↗</font></link>',
                    body_style,
                ))
                story.append(Spacer(1, 0.15 * cm))

            para_style = error_style if status == "error" else body_style
            story.append(Paragraph(summary, para_style))
            story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#ddd")))
            story.append(Spacer(1, 0.2 * cm))

        doc.build(story)
        buf.seek(0)
        return buf.read()

    except ImportError:
        # Minimal fallback without ReportLab
        lines = ["Document Summarizer Report", "=" * 60, ""]
        for i, item in enumerate(results, 1):
            lines.append(f"{i}. {item.get('name', 'Untitled')}")
            lines.append(item.get("summary", ""))
            lines.append("-" * 40)
        return "\n".join(lines).encode("utf-8")
