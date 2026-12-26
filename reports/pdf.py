import io

from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle


def build_report_pdf(*, title, from_date, to_date, hostel_label, sections):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=landscape(A4),
        topMargin=15 * mm, bottomMargin=15 * mm, leftMargin=15 * mm, rightMargin=15 * mm,
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle('ReportTitle', parent=styles['Title'], fontSize=18, spaceAfter=4)
    subtitle_style = ParagraphStyle('ReportSubtitle', parent=styles['Normal'], textColor=colors.grey, spaceAfter=4)
    section_style = ParagraphStyle('SectionHeading', parent=styles['Heading2'], spaceBefore=14, spaceAfter=6)
    cell_style = ParagraphStyle('Cell', parent=styles['Normal'], fontSize=8, leading=10)
    header_style = ParagraphStyle('CellHeader', parent=styles['Normal'], fontSize=8, leading=10,
                                   textColor=colors.white, fontName='Helvetica-Bold')

    story = []
    story.append(Paragraph('Hostel Management System', title_style))
    story.append(Paragraph(f'{title} Report', subtitle_style))
    story.append(Paragraph(
        f'Period: {from_date.strftime("%d %b %Y")} to {to_date.strftime("%d %b %Y")} &nbsp;|&nbsp; Scope: {hostel_label}',
        subtitle_style,
    ))
    story.append(Spacer(1, 6 * mm))

    for section in sections:
        story.append(Paragraph(f"{section['label']} ({len(section['rows'])})", section_style))

        if not section['rows']:
            story.append(Paragraph('No records in this period.', styles['Normal']))
            continue

        header_row = [Paragraph(h, header_style) for h in section['headers']]
        data_rows = [[Paragraph(str(cell), cell_style) for cell in row] for row in section['rows']]
        table_data = [header_row] + data_rows

        table = Table(table_data, repeatRows=1)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#6C5CE7')),
            ('GRID', (0, 0), (-1, -1), 0.4, colors.lightgrey),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F5F3FF')]),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ]))
        story.append(table)
        story.append(Spacer(1, 8 * mm))

    story.append(Paragraph(
        'System-generated report - covers only the data range and hostel scope selected above.',
        ParagraphStyle('Footer', parent=styles['Normal'], fontSize=8, textColor=colors.grey),
    ))

    doc.build(story)
    buffer.seek(0)
    return buffer
