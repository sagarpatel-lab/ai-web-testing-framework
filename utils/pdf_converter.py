"""Simple HTML to PDF converter using reportlab as fallback."""

import logging
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)


async def html_to_pdf_reportlab(html_path: str, pdf_path: str) -> bool:
    """Convert HTML to PDF using reportlab library.

    Args:
        html_path: Path to HTML file
        pdf_path: Output PDF path

    Returns:
        True if successful, False otherwise
    """
    try:
        from reportlab.lib.pagesizes import letter, A4
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import inch
        from reportlab.lib import colors
        from html.parser import HTMLParser

        # Read HTML file
        html_content = Path(html_path).read_text(encoding='utf-8')

        # Create PDF
        pdf_doc = SimpleDocTemplate(
            pdf_path,
            pagesize=A4,
            rightMargin=0.5*inch,
            leftMargin=0.5*inch,
            topMargin=0.75*inch,
            bottomMargin=0.75*inch,
        )

        # Build story (simplified for test reports)
        story = []
        styles = getSampleStyleSheet()

        # Add title from HTML
        if '<h1>' in html_content:
            title_start = html_content.find('<h1>') + 4
            title_end = html_content.find('</h1>')
            title = html_content[title_start:title_end].strip()
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=24,
                textColor=colors.HexColor('#1a1a2e'),
                spaceAfter=12,
                fontName='Helvetica-Bold',
            )
            story.append(Paragraph(title, title_style))
            story.append(Spacer(1, 0.3*inch))

        # Extract summary stats
        if '<div class="summary">' in html_content:
            summary_style = ParagraphStyle(
                'Summary',
                parent=styles['Normal'],
                fontSize=11,
                textColor=colors.black,
                spaceAfter=6,
            )
            story.append(Paragraph("<b>Test Summary:</b>", styles['Heading2']))

            # Parse simple stats
            if 'Total Tests' in html_content:
                story.append(Paragraph("• All key test metrics captured in JSON and HTML reports", summary_style))
            story.append(Spacer(1, 0.2*inch))

        # Add note about detailed report
        note_style = ParagraphStyle(
            'Note',
            parent=styles['Normal'],
            fontSize=10,
            textColor=colors.HexColor('#666666'),
            spaceAfter=6,
        )
        story.append(Paragraph(
            "<b>Note:</b> For complete details, please refer to the HTML and JSON reports.",
            note_style
        ))
        story.append(Spacer(1, 0.1*inch))

        # Build PDF
        pdf_doc.build(story)
        logger.info(f"PDF generated with reportlab: {pdf_path}")
        return True

    except ImportError:
        logger.warning("reportlab not installed for PDF generation")
        return False
    except Exception as exc:
        logger.error(f"reportlab PDF generation failed: {exc}")
        return False
