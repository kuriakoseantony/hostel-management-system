import io

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle


def build_receipt_pdf(*, bill, payment):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        topMargin=25 * mm, bottomMargin=25 * mm, leftMargin=25 * mm, rightMargin=25 * mm,
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle('ReceiptTitle', parent=styles['Title'], fontSize=18, spaceAfter=4)
    subtitle_style = ParagraphStyle('ReceiptSubtitle', parent=styles['Normal'], textColor=colors.grey, spaceAfter=20)

    story = []
    story.append(Paragraph('Hostel Management System', title_style))
    story.append(Paragraph('Fee Payment Receipt', subtitle_style))

    details = [
        ['Receipt No.', payment.receipt_no],
        ['Student', bill.student.get_full_name() or bill.student.username],
        ['Billing Month', bill.billing_month.strftime('%B %Y')],
        ['Card Used', f'**** {payment.card_last4}'],
        ['Base Amount', f'Rs. {bill.base_amount}'],
        ['Meal Skip Discount', f'- Rs. {bill.discount_amount}'],
        ['Total Paid', f'Rs. {payment.amount}'],
        ['Verified By', payment.verified_by.get_full_name() or payment.verified_by.username],
        ['Verified On', payment.verified_at.strftime('%d %b %Y, %H:%M')],
    ]
    table = Table(details, colWidths=[60 * mm, 90 * mm])
    table.setStyle(TableStyle([
        ('FONTSIZE', (0, 0), (-1, -1), 11),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('LINEBELOW', (0, 0), (-1, -2), 0.5, colors.lightgrey),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        ('LINEABOVE', (0, -1), (-1, -1), 1, colors.black),
    ]))
    story.append(table)

    story.append(Spacer(1, 30 * mm))
    story.append(Paragraph(
        'This is a system-generated mock receipt for demonstration purposes - no real payment gateway was used.',
        ParagraphStyle('Footer', parent=styles['Normal'], fontSize=8, textColor=colors.grey),
    ))

    doc.build(story)
    buffer.seek(0)
    return buffer
