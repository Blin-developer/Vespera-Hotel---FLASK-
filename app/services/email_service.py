"""
Email service for Vespera Hotel.
Sends professional HTML emails for booking confirmations, inquiries,
password resets, and welcome messages.
Falls back to console logging when SMTP is not configured (demo mode).
"""
import logging
from io import BytesIO
from flask import current_app, url_for
from flask_mail import Message
from app.extensions import mail

logger = logging.getLogger(__name__)


def _is_mail_configured():
    """Check if SMTP credentials are provided."""
    return bool(current_app.config.get('MAIL_USERNAME') and current_app.config.get('MAIL_PASSWORD'))


def _send_or_log(msg, pdf_attachment=None):
    """Send email if SMTP is configured, otherwise log to console."""
    if pdf_attachment:
        msg.attach(
            pdf_attachment['filename'],
            'application/pdf',
            pdf_attachment['data']
        )
    if _is_mail_configured():
        try:
            mail.send(msg)
            logger.info(f"Email sent to {msg.recipients}")
            return True
        except Exception as e:
            logger.error(f"Failed to send email: {e}")
            return False
    else:
        # Demo mode — log to console
        logger.info("=" * 60)
        logger.info(f"[DEMO EMAIL] To: {msg.recipients}")
        logger.info(f"[DEMO EMAIL] Subject: {msg.subject}")
        logger.info(f"[DEMO EMAIL] Body preview: {msg.body[:300] if msg.body else '(HTML only)'}")
        if pdf_attachment:
            logger.info(f"[DEMO EMAIL] Attachment: {pdf_attachment['filename']}")
        logger.info("=" * 60)
        
        def safe_print(text):
            try:
                print(text)
            except UnicodeEncodeError:
                # Replace unsupported characters (like emojis) with '?' or plain alternatives
                print(text.encode('ascii', 'replace').decode('ascii'))

        safe_print("\n" + "=" * 60)
        safe_print("  [DEMO EMAIL]")
        safe_print(f"  To: {msg.recipients}")
        safe_print(f"  Subject: {msg.subject}")
        if msg.body:
            safe_print(f"  Body: {msg.body[:500]}")
        if pdf_attachment:
            safe_print(f"  Attachment: {pdf_attachment['filename']}")
        safe_print("=" * 60 + "\n")
        return True


# ──────────────────────────────────────────────────────────
# Booking Confirmation Email
# ──────────────────────────────────────────────────────────
def send_booking_confirmation_email(reservation, user, room, room_type, hotel, payment, pdf_bytes=None):
    """Send professional booking confirmation with optional PDF invoice."""
    subject = f"Your Reservation is Confirmed — #{reservation.id:06d} | The Vespera Collection"
    
    # Absolute URLs for action buttons
    manage_url = url_for('auth.profile', _external=True)
    invoice_url = url_for('booking.download_invoice', reservation_id=reservation.id, _external=True)
    website_url = url_for('main.home', _external=True)

    # Dates
    check_in_str = reservation.check_in_date.strftime('%A, %d %B %Y')
    check_out_str = reservation.check_out_date.strftime('%A, %d %B %Y')
    booking_time_str = reservation.created_at.strftime('%d %B %Y at %H:%M') if reservation.created_at else datetime.utcnow().strftime('%d %B %Y at %H:%M')

    body = f"""Dear {user.username},

Your reservation at The Vespera Collection is confirmed.

Reservation Reference: #{reservation.id:06d}
Hotel: {hotel.name} — {hotel.city}, {hotel.country}
Room Type: {room_type.name} (Room #{room.room_number})
Check-in: {check_in_str}
Check-out: {check_out_str}
Nights: {reservation.total_nights}
Guests: {reservation.number_of_guests}

Payment Status: Paid
Total Amount: ${reservation.total_price:.2f}
Payment Method: {payment.payment_method}
Transaction ID: {payment.transaction_id}
Invoice Ref: INV-{reservation.id:06d}

You can manage your booking at: {manage_url}
Download your PDF invoice: {invoice_url}

Thank you for choosing The Vespera Collection. We look forward to hosting you.

Warm regards,
The Vespera Concierge Team
reservations@vesperacollection.com | +383 44 000 000
"""

    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
      <meta charset="utf-8">
      <meta name="viewport" content="width=device-width, initial-scale=1.0">
      <title>Booking Confirmed</title>
      <style>
        @import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,600;0,700;1,400&family=Inter:wght@300;400;500;600&display=swap');
        body {{
          margin: 0; padding: 0; width: 100% !important; background-color: #07080b; font-family: 'Inter', system-ui, sans-serif; -webkit-font-smoothing: antialiased; color: #f3f4f6;
        }}
        .email-wrapper {{
          width: 100%; background-color: #07080b; padding: 40px 10px; box-sizing: border-box;
        }}
        .email-container {{
          max-width: 600px; margin: 0 auto; background-color: #0c0e14; border: 1px solid rgba(212, 175, 55, 0.15); border-radius: 8px; overflow: hidden; box-shadow: 0 10px 30px rgba(0,0,0,0.5);
        }}
        .email-header {{
          background: linear-gradient(135deg, #121622, #07080b); padding: 40px 30px; text-align: center; border-bottom: 2px solid #d4af37;
        }}
        .brand-logo {{
          font-family: 'Cormorant Garamond', Georgia, serif; font-size: 28px; color: #d4af37; font-weight: 700; letter-spacing: 4px; margin: 0; text-transform: uppercase;
        }}
        .brand-subtitle {{
          color: #9ca3af; font-size: 11px; letter-spacing: 3px; margin: 8px 0 0; text-transform: uppercase; font-weight: 500;
        }}
        .email-body {{
          padding: 40px 30px;
        }}
        .greeting {{
          font-family: 'Cormorant Garamond', Georgia, serif; font-size: 24px; color: #d4af37; margin: 0 0 15px; font-weight: 600;
        }}
        .intro-text {{
          font-size: 15px; line-height: 1.8; color: #e5e7eb; margin: 0 0 30px; font-weight: 300;
        }}
        .details-heading {{
          font-family: 'Cormorant Garamond', Georgia, serif; font-size: 18px; color: #d4af37; margin: 0 0 10px; font-weight: 600; text-transform: uppercase; letter-spacing: 1px; border-bottom: 1px solid rgba(212, 175, 55, 0.15); padding-bottom: 5px;
        }}
        .details-table {{
          width: 100%; border-collapse: collapse; margin-bottom: 30px;
        }}
        .details-table td {{
          padding: 12px 10px; font-size: 13.5px; border-bottom: 1px solid rgba(255,255,255,0.03); vertical-align: top;
        }}
        .details-table tr:last-child td {{
          border-bottom: none;
        }}
        .label {{
          color: #9ca3af; width: 40%; font-weight: 500;
        }}
        .value {{
          color: #f3f4f6; font-weight: 400; text-align: right;
        }}
        .price-breakdown {{
          width: 100%; border-collapse: collapse; margin-bottom: 35px; background: rgba(18, 22, 34, 0.6); border-radius: 6px; overflow: hidden;
        }}
        .price-breakdown td {{
          padding: 12px 15px; font-size: 13.5px; border-bottom: 1px solid rgba(212, 175, 55, 0.08);
        }}
        .price-breakdown tr:last-child td {{
          border-bottom: none;
        }}
        .price-total td {{
          font-size: 16px; font-weight: bold; color: #d4af37 !important; border-top: 1.5px solid #d4af37; padding-top: 15px; padding-bottom: 15px;
        }}
        .actions-container {{
          text-align: center; margin: 35px 0; display: block;
        }}
        .btn {{
          display: inline-block; background: linear-gradient(135deg, #d4af37 0%, #aa882c 100%); color: #07080b !important; text-decoration: none; padding: 12px 25px; border-radius: 4px; font-weight: 600; font-size: 13px; text-transform: uppercase; letter-spacing: 1px; transition: all 0.3s ease; box-shadow: 0 4px 12px rgba(212,175,55,0.25); margin: 5px;
        }}
        .btn-outline {{
          display: inline-block; background: transparent; color: #d4af37 !important; border: 1.5px solid #d4af37; text-decoration: none; padding: 11px 24px; border-radius: 4px; font-weight: 600; font-size: 13px; text-transform: uppercase; letter-spacing: 1px; transition: all 0.3s ease; margin: 5px;
        }}
        .concierge-section {{
          border-top: 1px solid rgba(212, 175, 55, 0.15); padding-top: 30px; margin-top: 30px; text-align: center;
        }}
        .concierge-title {{
          font-family: 'Cormorant Garamond', Georgia, serif; font-size: 20px; color: #d4af37; margin: 0 0 10px; font-weight: 600;
        }}
        .concierge-text {{
          font-size: 13.5px; line-height: 1.7; color: #9ca3af; margin: 0 0 20px; font-weight: 300;
        }}
        .email-footer {{
          background-color: #07080b; padding: 30px 20px; text-align: center; border-top: 1px solid rgba(212, 175, 55, 0.1);
        }}
        .footer-logo {{
          font-family: 'Cormorant Garamond', Georgia, serif; font-size: 18px; color: #d4af37; letter-spacing: 2px; font-weight: 600; margin: 0 0 15px; text-transform: uppercase;
        }}
        .footer-links {{
          margin-bottom: 20px;
        }}
        .footer-links a {{
          color: #9ca3af; text-decoration: none; font-size: 12px; margin: 0 10px; transition: color 0.3s;
        }}
        .footer-links a:hover {{
          color: #d4af37;
        }}
        .footer-info {{
          color: #6b7280; font-size: 11px; line-height: 1.8; margin: 0; font-weight: 300;
        }}
        .social-icons {{
          margin: 15px 0 0;
        }}
        .social-icons span {{
          color: #9ca3af; font-size: 14px; margin: 0 8px; display: inline-block;
        }}
      </style>
    </head>
    <body>
      <div class="email-wrapper">
        <div class="email-container">
          
          <!-- Header -->
          <div class="email-header">
            <div class="brand-logo">THE VESPERA COLLECTION</div>
            <div class="brand-subtitle">Luxury Redefined</div>
          </div>
          
          <!-- Body -->
          <div class="email-body">
            <div class="greeting">Your Reservation is Confirmed</div>
            <div class="intro-text">
              Dear <strong>{user.username}</strong>,<br><br>
              We are delighted to confirm your upcoming stay at <strong>{hotel.name}</strong>. Thank you for choosing The Vespera Collection. Our hosts and concierge team are already preparing for your arrival to guarantee a seamless, bespoke luxury experience.
            </div>
            
            <!-- Reservation Specs -->
            <div class="details-heading">Stay Details</div>
            <table class="details-table">
              <tr>
                <td class="label">Reservation ID</td>
                <td class="value" style="font-weight: 600; color: #d4af37;">#{reservation.id:06d}</td>
              </tr>
              <tr>
                <td class="label">Guest Name</td>
                <td class="value">{user.username}</td>
              </tr>
              <tr>
                <td class="label">Guest Email</td>
                <td class="value">{user.email}</td>
              </tr>
              <tr>
                <td class="label">Hotel Name</td>
                <td class="value">{hotel.name} &mdash; {hotel.city}, {hotel.country}</td>
              </tr>
              <tr>
                <td class="label">Room Type</td>
                <td class="value">{room_type.name} (Room #{room.room_number})</td>
              </tr>
              <tr>
                <td class="label">Check-In Date</td>
                <td class="value">{check_in_str} (3:00 PM)</td>
              </tr>
              <tr>
                <td class="label">Check-Out Date</td>
                <td class="value">{check_out_str} (12:00 PM)</td>
              </tr>
              <tr>
                <td class="label">Length of Stay</td>
                <td class="value">{reservation.total_nights} Night(s)</td>
              </tr>
              <tr>
                <td class="label">Number of Guests</td>
                <td class="value">{reservation.number_of_guests} Guest(s)</td>
              </tr>
              <tr>
                <td class="label">Booking Date & Time</td>
                <td class="value">{booking_time_str}</td>
              </tr>
              <tr>
                <td class="label">Booking Status</td>
                <td class="value" style="color: #10b981; font-weight: 600;">Confirmed</td>
              </tr>
            </table>
            
            <!-- Payment Specs -->
            <div class="details-heading">Payment Details</div>
            <table class="details-table">
              <tr>
                <td class="label">Invoice Reference</td>
                <td class="value">INV-{reservation.id:06d}</td>
              </tr>
              <tr>
                <td class="label">Payment Method</td>
                <td class="value">{payment.payment_method}</td>
              </tr>
              <tr>
                <td class="label">Payment Status</td>
                <td class="value" style="color: #10b981; font-weight: 600;">Paid</td>
              </tr>
              <tr>
                <td class="label">Transaction ID</td>
                <td class="value">{payment.transaction_id}</td>
              </tr>
            </table>
            
            <!-- Price Summary -->
            <div class="details-heading">Charge Summary</div>
            <table class="price-breakdown">
              <tr>
                <td style="color: #9ca3af;">Room Accommodation ({reservation.total_nights} nights)</td>
                <td style="text-align: right; color: #f3f4f6;">${reservation.room_price * reservation.total_nights:.2f}</td>
              </tr>
              <tr>
                <td style="color: #9ca3af;">Taxes & Tourism Fees</td>
                <td style="text-align: right; color: #f3f4f6;">${reservation.tax_amount:.2f}</td>
              </tr>
              <tr>
                <td style="color: #9ca3af;">Luxury Service Surcharge</td>
                <td style="text-align: right; color: #f3f4f6;">${reservation.service_fee:.2f}</td>
              </tr>
              <tr class="price-total">
                <td style="color: #d4af37; font-weight: 600;">Total Charged & Paid</td>
                <td style="text-align: right; font-weight: 700; color: #d4af37;">${reservation.total_price:.2f}</td>
              </tr>
            </table>
            
            <!-- Call to Actions -->
            <div class="actions-container">
              <a href="{invoice_url}" class="btn">Download Invoice (PDF)</a>
              <a href="{manage_url}" class="btn-outline">Manage Booking</a>
            </div>
            
            <!-- Concierge Message -->
            <div class="concierge-section">
              <div class="concierge-title">Bespoke Concierge Services</div>
              <div class="concierge-text">
                Should you require private airport chauffeur transfers, reservations at our Michelin-starred restaurants, spa wellness bookings, or have any special requests, please contact our guest relations desk prior to your arrival.
              </div>
              <a href="{website_url}" class="btn-outline" style="padding: 8px 20px; font-size: 11px;">Visit Our Website</a>
            </div>
            
          </div>
          
          <!-- Footer -->
          <div class="email-footer">
            <div class="footer-logo">THE VESPERA COLLECTION</div>
            <div class="footer-links">
              <a href="{website_url}">Destinations</a> | 
              <a href="{website_url}">Experiences</a> | 
              <a href="{website_url}">Privacy Policy</a>
            </div>
            <div class="footer-info">
              The Vespera Collection &bull; 100 Luxury Way &bull; London, UK &bull; W1A 1LL<br>
              concierge@vesperacollection.com &bull; +383 44 000 000<br>
              &copy; 2026 The Vespera Collection. All rights reserved.
            </div>
            <div class="social-icons">
              <span>Instagram</span> &bull; <span>LinkedIn</span> &bull; <span>Facebook</span>
            </div>
          </div>
          
        </div>
      </div>
    </body>
    </html>
    """

    msg = Message(subject=subject, recipients=[user.email], body=body, html=html)

    attachment = None
    if pdf_bytes:
        attachment = {
            'filename': f'invoice_{reservation.id:06d}.pdf',
            'data': pdf_bytes
        }

    return _send_or_log(msg, pdf_attachment=attachment)


# ──────────────────────────────────────────────────────────
# Admin Notification Email — New Booking
# ──────────────────────────────────────────────────────────
def send_new_booking_admin_email(reservation, user, room, room_type, hotel, payment):
    """Notify admin of a new confirmed booking."""
    admin_email = current_app.config.get('ADMIN_EMAIL', 'admin@hotel.com')
    subject = f"⚡ [New Booking] #{reservation.id:06d} — {user.username} at {hotel.name}"

    # Action URLs
    view_booking_url = url_for('admin.edit_reservation', res_id=reservation.id, _external=True)
    view_customer_url = url_for('admin.edit_user', user_id=user.id, _external=True)
    dashboard_url = url_for('admin.dashboard', _external=True)

    # Date formatting
    check_in_str = reservation.check_in_date.strftime('%A, %d %B %Y')
    check_out_str = reservation.check_out_date.strftime('%A, %d %B %Y')
    booking_time_str = reservation.created_at.strftime('%d %B %Y at %H:%M') if reservation.created_at else datetime.utcnow().strftime('%d %B %Y at %H:%M')

    body = f"""New booking confirmed on The Vespera Collection.

GUEST DETAILS:
Username: {user.username}
Email: {user.email}

BOOKING DETAILS:
Booking ID: #{reservation.id:06d}
Hotel: {hotel.name} — {hotel.city}, {hotel.country}
Room: {room_type.name} (Room #{room.room_number})
Check-in: {check_in_str}
Check-out: {check_out_str}
Nights: {reservation.total_nights}
Guests: {reservation.number_of_guests}
Booking Date: {booking_time_str}

PAYMENT SUMMARY:
Total Amount: ${reservation.total_price:.2f}
Payment Method: {payment.payment_method}
Payment Status: {payment.payment_status}
Transaction ID: {payment.transaction_id}

Manage Booking: {view_booking_url}
View Customer: {view_customer_url}
Open Admin Dashboard: {dashboard_url}
"""

    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
      <meta charset="utf-8">
      <meta name="viewport" content="width=device-width, initial-scale=1.0">
      <title>New Booking Received</title>
      <style>
        @import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600;700&family=Inter:wght@300;400;500;600&display=swap');
        body {{
          margin: 0; padding: 0; width: 100% !important; background-color: #07080b; font-family: 'Inter', system-ui, sans-serif; color: #f3f4f6;
        }}
        .email-wrapper {{
          width: 100%; background-color: #07080b; padding: 40px 10px; box-sizing: border-box;
        }}
        .email-container {{
          max-width: 600px; margin: 0 auto; background-color: #0c0e14; border: 1px solid rgba(212, 175, 55, 0.15); border-radius: 8px; overflow: hidden;
        }}
        .email-header {{
          background: linear-gradient(135deg, #121622, #07080b); padding: 30px; text-align: center; border-bottom: 2px solid #d4af37;
        }}
        .brand-logo {{
          font-family: 'Cormorant Garamond', Georgia, serif; font-size: 24px; color: #d4af37; font-weight: 700; letter-spacing: 3px; margin: 0; text-transform: uppercase;
        }}
        .brand-subtitle {{
          color: #9ca3af; font-size: 10px; letter-spacing: 2px; margin: 6px 0 0; text-transform: uppercase; font-weight: 500;
        }}
        .email-body {{
          padding: 35px 30px;
        }}
        .alert-title {{
          font-family: 'Cormorant Garamond', Georgia, serif; font-size: 22px; color: #d4af37; margin: 0 0 5px; font-weight: 600; text-align: center;
        }}
        .alert-subtitle {{
          color: #9ca3af; font-size: 12px; margin: 0 0 25px; text-align: center; text-transform: uppercase; letter-spacing: 1px;
        }}
        .details-heading {{
          font-family: 'Cormorant Garamond', Georgia, serif; font-size: 16px; color: #d4af37; margin: 25px 0 10px; font-weight: 600; text-transform: uppercase; letter-spacing: 1px; border-bottom: 1px solid rgba(212, 175, 55, 0.15); padding-bottom: 4px;
        }}
        .details-table {{
          width: 100%; border-collapse: collapse; margin-bottom: 20px;
        }}
        .details-table td {{
          padding: 10px 8px; font-size: 13px; border-bottom: 1px solid rgba(255,255,255,0.03); vertical-align: top;
        }}
        .details-table tr:last-child td {{
          border-bottom: none;
        }}
        .label {{
          color: #9ca3af; width: 35%; font-weight: 500;
        }}
        .value {{
          color: #f3f4f6; font-weight: 400; text-align: right;
        }}
        .actions-container {{
          text-align: center; margin: 30px 0; display: block;
        }}
        .btn {{
          display: inline-block; background: linear-gradient(135deg, #d4af37 0%, #aa882c 100%); color: #07080b !important; text-decoration: none; padding: 10px 20px; border-radius: 4px; font-weight: 600; font-size: 12px; text-transform: uppercase; letter-spacing: 1px; transition: all 0.3s ease; margin: 5px;
        }}
        .btn-outline {{
          display: inline-block; background: transparent; color: #d4af37 !important; border: 1.5px solid #d4af37; text-decoration: none; padding: 9px 19px; border-radius: 4px; font-weight: 600; font-size: 12px; text-transform: uppercase; letter-spacing: 1px; transition: all 0.3s ease; margin: 5px;
        }}
        .email-footer {{
          background-color: #07080b; padding: 25px; text-align: center; border-top: 1px solid rgba(212, 175, 55, 0.1);
        }}
        .footer-info {{
          color: #6b7280; font-size: 10px; line-height: 1.6; margin: 0; font-weight: 300;
        }}
      </style>
    </head>
    <body>
      <div class="email-wrapper">
        <div class="email-container">
          
          <!-- Header -->
          <div class="email-header">
            <div class="brand-logo">VESPERA COLLECTION</div>
            <div class="brand-subtitle">Admin System Notification</div>
          </div>
          
          <!-- Body -->
          <div class="email-body">
            <div class="alert-title">⚡ New Booking Received</div>
            <div class="alert-subtitle">Reservation Reference: #{reservation.id:06d}</div>
            
            <!-- Guest Details -->
            <div class="details-heading">Customer Information</div>
            <table class="details-table">
              <tr>
                <td class="label">Username</td>
                <td class="value" style="font-weight:600;">{user.username}</td>
              </tr>
              <tr>
                <td class="label">Email Address</td>
                <td class="value">{user.email}</td>
              </tr>
            </table>
            
            <!-- Stay Details -->
            <div class="details-heading">Stay Information</div>
            <table class="details-table">
              <tr>
                <td class="label">Hotel</td>
                <td class="value">{hotel.name} &mdash; {hotel.city}, {hotel.country}</td>
              </tr>
              <tr>
                <td class="label">Room Type</td>
                <td class="value">{room_type.name} (Room #{room.room_number})</td>
              </tr>
              <tr>
                <td class="label">Check-In Date</td>
                <td class="value">{check_in_str}</td>
              </tr>
              <tr>
                <td class="label">Check-Out Date</td>
                <td class="value">{check_out_str}</td>
              </tr>
              <tr>
                <td class="label">Length of Stay</td>
                <td class="value">{reservation.total_nights} Night(s)</td>
              </tr>
              <tr>
                <td class="label">Number of Guests</td>
                <td class="value">{reservation.number_of_guests} Guest(s)</td>
              </tr>
              <tr>
                <td class="label">Booking Date & Time</td>
                <td class="value">{booking_time_str}</td>
              </tr>
            </table>
            
            <!-- Payment Details -->
            <div class="details-heading">Payment Information</div>
            <table class="details-table">
              <tr>
                <td class="label">Total Amount Paid</td>
                <td class="value" style="color:#d4af37; font-weight:600;">${reservation.total_price:.2f}</td>
              </tr>
              <tr>
                <td class="label">Payment Method</td>
                <td class="value">{payment.payment_method}</td>
              </tr>
              <tr>
                <td class="label">Payment Status</td>
                <td class="value" style="color:#10b981; font-weight:600;">{payment.payment_status}</td>
              </tr>
              <tr>
                <td class="label">Transaction ID</td>
                <td class="value">{payment.transaction_id}</td>
              </tr>
            </table>
            
            <!-- Quick Actions -->
            <div class="actions-container">
              <a href="{view_booking_url}" class="btn">View Booking</a>
              <a href="{view_customer_url}" class="btn-outline">View Customer</a>
              <a href="{dashboard_url}" class="btn-outline">Open Admin Dashboard</a>
            </div>
            
          </div>
          
          <!-- Footer -->
          <div class="email-footer">
            <div class="footer-info">
              This is an automated operational email generated by The Vespera Collection reservation system.<br>
              &copy; 2026 The Vespera Collection. All rights reserved.
            </div>
          </div>
          
        </div>
      </div>
    </body>
    </html>
    """

    msg = Message(subject=subject, recipients=[admin_email], body=body, html=html)
    return _send_or_log(msg)


# ──────────────────────────────────────────────────────────
# Inquiry Confirmation Email (to User)
# ──────────────────────────────────────────────────────────
def send_inquiry_confirmation_email(contact_message):
    """Send confirmation email to user after submitting an inquiry."""
    subject = f"We Received Your Inquiry — The Vespera Collection"

    body = f"""Dear {contact_message.name},

Thank you for contacting The Vespera Collection. We have received your message and our concierge team will respond within 24 hours.

Your Inquiry Details:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Subject:  {contact_message.subject}
Message:  {contact_message.message}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Reference ID: #INQ-{contact_message.id:05d}

If your matter is urgent, please call us directly at +383 44 000 000.

Warm regards,
The Vespera Collection Concierge Team
"""

    html = f"""
    <div style="max-width:600px;margin:0 auto;font-family:'Georgia',serif;background:#0D0D1A;color:#F3F4F6;padding:0;">
      <div style="background:linear-gradient(135deg,#1A1A2E,#0D0D1A);padding:40px 30px;text-align:center;border-bottom:2px solid #D4AF37;">
        <h1 style="font-size:28px;color:#D4AF37;margin:0;letter-spacing:3px;">VESPERA ✦</h1>
        <p style="color:#9CA3AF;font-size:12px;letter-spacing:2px;margin:8px 0 0;">THE COLLECTION</p>
      </div>
      <div style="padding:30px;">
        <h2 style="color:#D4AF37;font-size:20px;margin:0 0 20px;">Inquiry Received</h2>
        <p style="color:#E5E7EB;line-height:1.7;">Dear <strong>{contact_message.name}</strong>,</p>
        <p style="color:#E5E7EB;line-height:1.7;">Thank you for reaching out. We have received your inquiry and our dedicated concierge team will respond within <strong style="color:#D4AF37;">24 hours</strong>.</p>
        <div style="background:#1A1A2E;padding:20px;border-radius:8px;margin:25px 0;border-left:3px solid #D4AF37;">
          <p style="color:#D4AF37;font-size:13px;font-weight:bold;margin:0 0 8px;">Subject: {contact_message.subject}</p>
          <p style="color:#9CA3AF;font-size:13px;margin:0;line-height:1.6;">{contact_message.message[:500]}</p>
        </div>
        <p style="color:#9CA3AF;font-size:12px;">Reference ID: <strong style="color:#E5E7EB;">#INQ-{contact_message.id:05d}</strong></p>
      </div>
      <div style="background:#1A1A2E;padding:25px 30px;text-align:center;border-top:1px solid #2A2A3E;">
        <p style="color:#6B7280;font-size:11px;margin:0;">The Vespera Collection | reservations@vesperacollection.com</p>
      </div>
    </div>
    """

    msg = Message(subject=subject, recipients=[contact_message.email], body=body, html=html)
    return _send_or_log(msg)


# ──────────────────────────────────────────────────────────
# Inquiry Forward to Admin
# ──────────────────────────────────────────────────────────
def send_inquiry_to_admin(contact_message):
    """Forward inquiry to the admin email."""
    admin_email = current_app.config.get('ADMIN_EMAIL', 'admin@hotel.com')
    subject = f"[New Inquiry] {contact_message.subject} — from {contact_message.name}"

    body = f"""New inquiry received on The Vespera Collection website.

FROM: {contact_message.name} ({contact_message.email})
SUBJECT: {contact_message.subject}
DATE: {contact_message.created_at.strftime('%d %B %Y at %H:%M')}

MESSAGE:
{contact_message.message}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Reply directly to this email to respond to the guest,
or manage all inquiries from the Admin Dashboard.
"""

    html = f"""
    <div style="max-width:600px;margin:0 auto;font-family:'Georgia',serif;background:#0D0D1A;color:#F3F4F6;padding:0;">
      <div style="background:linear-gradient(135deg,#1A1A2E,#0D0D1A);padding:30px;text-align:center;border-bottom:2px solid #D4AF37;">
        <h1 style="font-size:22px;color:#D4AF37;margin:0;">⚡ New Guest Inquiry</h1>
      </div>
      <div style="padding:30px;">
        <table style="width:100%;border-collapse:collapse;margin:0 0 20px;">
          <tr><td style="padding:8px 12px;color:#9CA3AF;font-size:13px;">From</td><td style="padding:8px 12px;color:#E5E7EB;font-size:13px;font-weight:bold;">{contact_message.name}</td></tr>
          <tr><td style="padding:8px 12px;color:#9CA3AF;font-size:13px;">Email</td><td style="padding:8px 12px;color:#D4AF37;font-size:13px;">{contact_message.email}</td></tr>
          <tr><td style="padding:8px 12px;color:#9CA3AF;font-size:13px;">Subject</td><td style="padding:8px 12px;color:#E5E7EB;font-size:13px;">{contact_message.subject}</td></tr>
        </table>
        <div style="background:#1A1A2E;padding:20px;border-radius:8px;border-left:3px solid #D4AF37;">
          <p style="color:#E5E7EB;font-size:14px;line-height:1.7;margin:0;">{contact_message.message}</p>
        </div>
      </div>
    </div>
    """

    msg = Message(subject=subject, recipients=[admin_email], body=body, html=html,
                  reply_to=contact_message.email)
    return _send_or_log(msg)


# ──────────────────────────────────────────────────────────
# Password Reset Email
# ──────────────────────────────────────────────────────────
def send_password_reset_email(user, reset_url):
    """Send password reset link to user."""
    subject = "Password Reset — The Vespera Collection"

    body = f"""Dear {user.username},

We received a request to reset your password for your Vespera Collection account.

Click the link below to reset your password (valid for 30 minutes):
{reset_url}

If you did not request this, please ignore this email.

The Vespera Collection
"""

    html = f"""
    <div style="max-width:600px;margin:0 auto;font-family:'Georgia',serif;background:#0D0D1A;color:#F3F4F6;padding:0;">
      <div style="background:linear-gradient(135deg,#1A1A2E,#0D0D1A);padding:40px 30px;text-align:center;border-bottom:2px solid #D4AF37;">
        <h1 style="font-size:28px;color:#D4AF37;margin:0;letter-spacing:3px;">VESPERA ✦</h1>
        <p style="color:#9CA3AF;font-size:12px;letter-spacing:2px;margin:8px 0 0;">THE COLLECTION</p>
      </div>
      <div style="padding:30px;">
        <h2 style="color:#D4AF37;font-size:20px;margin:0 0 20px;">Password Reset</h2>
        <p style="color:#E5E7EB;line-height:1.7;">Dear <strong>{user.username}</strong>,</p>
        <p style="color:#E5E7EB;line-height:1.7;">We received a request to reset your password. Click the button below to create a new password:</p>
        <div style="text-align:center;margin:30px 0;">
          <a href="{reset_url}" style="display:inline-block;background:linear-gradient(135deg,#D4AF37,#B8960C);color:#0D0D1A;padding:14px 40px;text-decoration:none;border-radius:6px;font-weight:bold;font-size:14px;">Reset Password</a>
        </div>
        <p style="color:#9CA3AF;font-size:12px;line-height:1.6;">This link is valid for <strong>30 minutes</strong>. If you didn't request this, you can safely ignore this email.</p>
        <p style="color:#6B7280;font-size:11px;margin-top:20px;">Or copy this URL: {reset_url}</p>
      </div>
      <div style="background:#1A1A2E;padding:25px 30px;text-align:center;border-top:1px solid #2A2A3E;">
        <p style="color:#6B7280;font-size:11px;margin:0;">The Vespera Collection | reservations@vesperacollection.com</p>
      </div>
    </div>
    """

    msg = Message(subject=subject, recipients=[user.email], body=body, html=html)
    return _send_or_log(msg)


# ──────────────────────────────────────────────────────────
# Welcome Email
# ──────────────────────────────────────────────────────────
def send_welcome_email(user):
    """Send welcome email after registration."""
    subject = "Welcome to The Vespera Collection"

    body = f"""Dear {user.username},

Welcome to The Vespera Collection — the world's finest curated hotel experience.

Your account has been created successfully. You can now:
  • Browse our 6 luxury destinations
  • Book premium rooms and suites
  • Access exclusive member offers
  • Track your reservations and invoices

Start exploring: https://vesperacollection.com

Warm regards,
The Vespera Collection
"""

    html = f"""
    <div style="max-width:600px;margin:0 auto;font-family:'Georgia',serif;background:#0D0D1A;color:#F3F4F6;padding:0;">
      <div style="background:linear-gradient(135deg,#1A1A2E,#0D0D1A);padding:40px 30px;text-align:center;border-bottom:2px solid #D4AF37;">
        <h1 style="font-size:28px;color:#D4AF37;margin:0;letter-spacing:3px;">VESPERA ✦</h1>
        <p style="color:#9CA3AF;font-size:12px;letter-spacing:2px;margin:8px 0 0;">THE COLLECTION</p>
      </div>
      <div style="padding:30px;">
        <h2 style="color:#D4AF37;font-size:22px;margin:0 0 20px;">Welcome, {user.username}!</h2>
        <p style="color:#E5E7EB;line-height:1.7;">Thank you for joining The Vespera Collection — the world's finest curated hotel experience.</p>
        <p style="color:#E5E7EB;line-height:1.7;">Your account is now active. Here's what you can explore:</p>
        <ul style="color:#E5E7EB;line-height:2;padding-left:20px;font-size:14px;">
          <li>Browse <strong style="color:#D4AF37;">6 luxury destinations</strong> worldwide</li>
          <li>Book premium rooms and presidential suites</li>
          <li>Access <strong style="color:#D4AF37;">exclusive member offers</strong></li>
          <li>Track reservations and download invoices</li>
        </ul>
      </div>
      <div style="background:#1A1A2E;padding:25px 30px;text-align:center;border-top:1px solid #2A2A3E;">
        <p style="color:#D4AF37;font-size:13px;margin:0 0 5px;">We look forward to hosting you</p>
        <p style="color:#6B7280;font-size:11px;margin:0;">The Vespera Collection | reservations@vesperacollection.com</p>
      </div>
    </div>
    """

    msg = Message(subject=subject, recipients=[user.email], body=body, html=html)
    return _send_or_log(msg)


# ──────────────────────────────────────────────────────────
# Booking Status Change Notification Email
# ──────────────────────────────────────────────────────────
def send_booking_status_email(reservation, user, hotel, new_status):
    """Send email notification when admin changes booking status."""
    status_text = 'approved and confirmed' if new_status == 'Confirmed' else 'cancelled'
    subject = f"Booking #{reservation.id:06d} {status_text.title()} — The Vespera Collection"

    body = f"""Dear {user.username},

Your booking #{reservation.id:06d} at {hotel.name} has been {status_text} by our team.

Reservation Details:
  Hotel: {hotel.name}
  Check-in: {reservation.check_in_date.strftime('%d %B %Y')}
  Check-out: {reservation.check_out_date.strftime('%d %B %Y')}
  Status: {new_status}

{'If you have any questions about this cancellation, please contact our support team.' if new_status == 'Cancelled' else 'We look forward to welcoming you!'}

The Vespera Collection
"""

    msg = Message(subject=subject, recipients=[user.email], body=body)
    return _send_or_log(msg)


# ──────────────────────────────────────────────────────────
# Email Verification Email
# ──────────────────────────────────────────────────────────
def send_verification_email(user, verify_url):
    """Send email verification link to user."""
    subject = "Verify Your Email — The Vespera Collection"

    body = f"""Dear {user.username},

Thank you for registering at The Vespera Collection.

Please click the link below to verify your email address and activate your account features:
{verify_url}

If you did not create this account, please ignore this email.

The Vespera Collection
"""

    html = f"""
    <div style="max-width:600px;margin:0 auto;font-family:'Georgia',serif;background:#0D0D1A;color:#F3F4F6;padding:0;">
      <div style="background:linear-gradient(135deg,#1A1A2E,#0D0D1A);padding:40px 30px;text-align:center;border-bottom:2px solid #D4AF37;">
        <h1 style="font-size:28px;color:#D4AF37;margin:0;letter-spacing:3px;">VESPERA ✦</h1>
        <p style="color:#9CA3AF;font-size:12px;letter-spacing:2px;margin:8px 0 0;">THE COLLECTION</p>
      </div>
      <div style="padding:30px;">
        <h2 style="color:#D4AF37;font-size:20px;margin:0 0 20px;">Email Verification</h2>
        <p style="color:#E5E7EB;line-height:1.7;">Dear <strong>{user.username}</strong>,</p>
        <p style="color:#E5E7EB;line-height:1.7;">Thank you for registering. Please click the button below to verify your email address:</p>
        <div style="text-align:center;margin:30px 0;">
          <a href="{verify_url}" style="display:inline-block;background:linear-gradient(135deg,#D4AF37,#B8960C);color:#0D0D1A;padding:14px 40px;text-decoration:none;border-radius:6px;font-weight:bold;font-size:14px;">Verify Email</a>
        </div>
        <p style="color:#9CA3AF;font-size:12px;line-height:1.6;">If you didn't create this account, you can safely ignore this email.</p>
        <p style="color:#6B7280;font-size:11px;margin-top:20px;">Or copy this URL: {verify_url}</p>
      </div>
      <div style="background:#1A1A2E;padding:25px 30px;text-align:center;border-top:1px solid #2A2A3E;">
        <p style="color:#6B7280;font-size:11px;margin:0;">The Vespera Collection | reservations@vesperacollection.com</p>
      </div>
    </div>
    """

    msg = Message(subject=subject, recipients=[user.email], body=body, html=html)
    return _send_or_log(msg)


# ──────────────────────────────────────────────────────────
# Contact Reply Email (Admin → Guest)
# ──────────────────────────────────────────────────────────
def send_contact_reply_email(contact_message, reply_text):
    """Send admin reply to a guest contact message."""
    subject = f"Re: {contact_message.subject} — The Vespera Collection"

    body = f"""Dear {contact_message.name},

Thank you for contacting The Vespera Collection. Our concierge team has reviewed your inquiry and we are pleased to respond below.

─────────────────────────────────────────
YOUR ORIGINAL MESSAGE:
Subject: {contact_message.subject}
{contact_message.message}
─────────────────────────────────────────

OUR REPLY:
{reply_text}
─────────────────────────────────────────

For further assistance, please do not hesitate to contact us:
📧 reservations@vesperacollection.com
📞 +1 (800) 555-HOTEL

Warm regards,
The Vespera Concierge Team
The Vespera Collection — Luxury Redefined
"""

    html = f"""
    <div style="max-width:600px;margin:0 auto;font-family:'Georgia',serif;background:#0D0D1A;color:#F3F4F6;padding:0;">
      <div style="background:linear-gradient(135deg,#1A1A2E,#0D0D1A);padding:30px;text-align:center;border-bottom:2px solid #D4AF37;">
        <h1 style="font-size:22px;color:#D4AF37;margin:0;letter-spacing:2px;">THE VESPERA COLLECTION</h1>
        <p style="color:#9CA3AF;font-size:12px;margin:6px 0 0;">Concierge Team Response</p>
      </div>
      <div style="padding:30px;">
        <p style="color:#E5E7EB;">Dear <strong>{contact_message.name}</strong>,</p>
        <p style="color:#9CA3AF;font-size:14px;line-height:1.7;">Thank you for contacting The Vespera Collection. Our concierge team has reviewed your inquiry and we are pleased to respond below.</p>

        <div style="background:#1A1A2E;border-left:3px solid #6B7280;padding:16px 20px;margin:20px 0;border-radius:4px;">
          <p style="color:#6B7280;font-size:12px;margin:0 0 8px;">YOUR ORIGINAL MESSAGE:</p>
          <p style="color:#9CA3AF;font-size:13px;margin:0 0 4px;font-weight:bold;">{contact_message.subject}</p>
          <p style="color:#9CA3AF;font-size:13px;margin:0;line-height:1.6;">{contact_message.message}</p>
        </div>

        <div style="background:#1A1A2E;border-left:3px solid #D4AF37;padding:16px 20px;margin:20px 0;border-radius:4px;">
          <p style="color:#D4AF37;font-size:12px;margin:0 0 8px;font-weight:bold;">OUR REPLY:</p>
          <p style="color:#E5E7EB;font-size:14px;margin:0;line-height:1.8;">{reply_text}</p>
        </div>

        <div style="border-top:1px solid #2A2A3E;padding-top:20px;margin-top:20px;">
          <p style="color:#9CA3AF;font-size:13px;">For further assistance, please contact us:</p>
          <p style="color:#D4AF37;font-size:13px;margin:4px 0;">📧 reservations@vesperacollection.com</p>
          <p style="color:#D4AF37;font-size:13px;margin:4px 0;">📞 +1 (800) 555-HOTEL</p>
        </div>
      </div>
      <div style="background:#1A1A2E;padding:20px 30px;text-align:center;border-top:1px solid #2A2A3E;">
        <p style="color:#6B7280;font-size:11px;margin:0;">The Vespera Collection — Luxury Redefined | reservations@vesperacollection.com</p>
      </div>
    </div>
    """

    msg = Message(subject=subject, recipients=[contact_message.email], body=body, html=html)
    return _send_or_log(msg)
