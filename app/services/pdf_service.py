import os
from io import BytesIO
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT

# Brand Colors
GOLD = colors.HexColor('#C9A227')
DARK = colors.HexColor('#1A1A2E')
LIGHT_GRAY = colors.HexColor('#F5F5F5')
WHITE = colors.white


def generate_invoice_pdf(reservation, user, room, room_type, hotel, payment):
    """Generate a professional PDF invoice for a reservation and return bytes."""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4,
                            leftMargin=2*cm, rightMargin=2*cm,
                            topMargin=2*cm, bottomMargin=2*cm)
    story = []
    styles = getSampleStyleSheet()

    # ---- Custom Styles ----
    title_style = ParagraphStyle('Title', parent=styles['Normal'],
        fontSize=26, textColor=GOLD, alignment=TA_CENTER,
        fontName='Times-Bold', spaceAfter=8)
    subtitle_style = ParagraphStyle('Subtitle', parent=styles['Normal'],
        fontSize=11, textColor=DARK, alignment=TA_CENTER,
        fontName='Times-Italic', spaceBefore=4, spaceAfter=8)
    heading_style = ParagraphStyle('Heading', parent=styles['Normal'],
        fontSize=13, textColor=DARK, fontName='Times-Bold',
        spaceBefore=10, spaceAfter=4)
    normal_style = ParagraphStyle('Body', parent=styles['Normal'],
        fontSize=10, textColor=DARK, fontName='Times-Roman')
    right_style = ParagraphStyle('Right', parent=styles['Normal'],
        fontSize=10, textColor=DARK, alignment=TA_RIGHT)

    # ---- Header ----
    story.append(Paragraph("THE VESPERA COLLECTION", title_style))
    story.append(Spacer(1, 6))
    story.append(Paragraph("Premium Accommodation &amp; Hospitality", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=2, color=GOLD, spaceAfter=12))

    # Invoice Info Table
    invoice_data = [
        [Paragraph('<b>INVOICE</b>', heading_style), ''],
        [f'Invoice No: #{payment.id:05d}', f'Date: {payment.created_at.strftime("%d %B %Y")}'],
        [f'Transaction ID: {payment.transaction_id}', f'Status: {payment.payment_status}'],
    ]
    inv_table = Table(invoice_data, colWidths=[10*cm, 7.5*cm])
    inv_table.setStyle(TableStyle([
        ('FONTNAME', (0,0), (-1,-1), 'Times-Roman'),
        ('FONTSIZE', (0,0), (-1,-1), 10),
        ('TEXTCOLOR', (0,0), (-1,-1), DARK),
        ('ALIGN', (1,0), (1,-1), 'RIGHT'),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
    ]))
    story.append(inv_table)
    story.append(Spacer(1, 10))

    # ---- Guest & Hotel Info ----
    story.append(HRFlowable(width="100%", thickness=1, color=LIGHT_GRAY, spaceAfter=8))
    guest_hotel_data = [
        [Paragraph('<b>GUEST INFORMATION</b>', heading_style), Paragraph('<b>HOTEL INFORMATION</b>', heading_style)],
        [f'Name: {user.username}', f'Hotel: {hotel.name}'],
        [f'Email: {user.email}', f'City: {hotel.city}, {hotel.country}'],
        [f'Reservation ID: #{reservation.id:06d}', f'Phone: {hotel.phone or "N/A"}'],
    ]
    info_table = Table(guest_hotel_data, colWidths=[8.75*cm, 8.75*cm])
    info_table.setStyle(TableStyle([
        ('FONTNAME', (0,0), (-1,-1), 'Times-Roman'),
        ('FONTSIZE', (0,0), (-1,-1), 10),
        ('TEXTCOLOR', (0,0), (-1,-1), DARK),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
    ]))
    story.append(info_table)
    story.append(Spacer(1, 10))

    # ---- Stay Details ----
    story.append(HRFlowable(width="100%", thickness=1, color=LIGHT_GRAY, spaceAfter=8))
    story.append(Paragraph("STAY DETAILS", heading_style))

    stay_data = [
        ['Room Number', 'Room Type', 'Check-In', 'Check-Out', 'Nights', 'Guests'],
        [
            room.room_number,
            room_type.name,
            reservation.check_in_date.strftime('%d %b %Y'),
            reservation.check_out_date.strftime('%d %b %Y'),
            str(reservation.total_nights),
            str(reservation.number_of_guests)
        ]
    ]
    stay_table = Table(stay_data, colWidths=[2.5*cm, 4*cm, 3*cm, 3*cm, 2*cm, 2.5*cm])
    stay_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), DARK),
        ('TEXTCOLOR', (0,0), (-1,0), WHITE),
        ('FONTNAME', (0,0), (-1,0), 'Times-Bold'),
        ('FONTNAME', (0,1), (-1,-1), 'Times-Roman'),
        ('FONTSIZE', (0,0), (-1,-1), 9),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [WHITE, LIGHT_GRAY]),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#DDDDDD')),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(stay_table)
    story.append(Spacer(1, 16))

    # ---- Price Breakdown ----
    story.append(HRFlowable(width="100%", thickness=1, color=LIGHT_GRAY, spaceAfter=8))
    story.append(Paragraph("PRICE BREAKDOWN", heading_style))

    room_subtotal = reservation.room_price * reservation.total_nights
    price_data = [
        ['Description', 'Amount'],
        [f'Room Rate ({reservation.room_price:.2f}/night × {reservation.total_nights} nights)', f'${room_subtotal:.2f}'],
        [f'Taxes ({room_type.tax_rate*100:.0f}%)', f'${reservation.tax_amount:.2f}'],
        ['Service Fee', f'${reservation.service_fee:.2f}'],
        ['', ''],
        [Paragraph('<b>TOTAL AMOUNT</b>', ParagraphStyle('tot', parent=styles['Normal'], fontName='Times-Bold', fontSize=11)), 
         Paragraph(f'<b>${reservation.total_price:.2f}</b>', ParagraphStyle('totr', parent=styles['Normal'], fontName='Times-Bold', fontSize=11, alignment=TA_RIGHT))],
    ]
    price_table = Table(price_data, colWidths=[12.5*cm, 5*cm])
    price_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), DARK),
        ('TEXTCOLOR', (0,0), (-1,0), WHITE),
        ('FONTNAME', (0,0), (-1,0), 'Times-Bold'),
        ('FONTNAME', (0,1), (-1,-2), 'Times-Roman'),
        ('FONTSIZE', (0,0), (-1,-1), 10),
        ('ALIGN', (1,0), (1,-1), 'RIGHT'),
        ('ROWBACKGROUNDS', (0,1), (-1,-3), [WHITE, LIGHT_GRAY]),
        ('LINEABOVE', (0,-1), (-1,-1), 1.5, GOLD),
        ('BACKGROUND', (0,-1), (-1,-1), colors.HexColor('#FDF6DC')),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(price_table)
    story.append(Spacer(1, 10))

    # Payment Method
    story.append(Paragraph(f'<b>Payment Method:</b> {payment.payment_method}', normal_style))
    story.append(Spacer(1, 20))

    # ---- Footer ----
    story.append(HRFlowable(width="100%", thickness=2, color=GOLD, spaceBefore=8, spaceAfter=8))
    footer_style = ParagraphStyle('Footer', parent=styles['Normal'],
        fontSize=9, textColor=colors.gray, alignment=TA_CENTER, fontName='Times-Italic')
    story.append(Paragraph("Thank you for choosing The Vespera Collection!", footer_style))
    story.append(Paragraph("For inquiries: reservations@vesperacollection.com | +383 44 000 000", footer_style))
    story.append(Paragraph(f"Invoice generated on {datetime.utcnow().strftime('%d %B %Y at %H:%M UTC')}", footer_style))

    doc.build(story)
    buffer.seek(0)
    return buffer.read()
