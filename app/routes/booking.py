import uuid
from datetime import datetime, date
from flask import Blueprint, render_template, redirect, url_for, flash, request, abort, send_file
from flask_login import login_required, current_user
from io import BytesIO
from app.extensions import db
from app.models.room import Room, RoomType
from app.models.hotel import Hotel
from app.models.reservation import Reservation
from app.models.payment import Payment
from app.models.notification import Notification
from app.forms.booking import BookingForm, PaymentForm
from app.services.pdf_service import generate_invoice_pdf
from app.services.email_service import send_booking_confirmation_email, send_new_booking_admin_email

booking_bp = Blueprint('booking', __name__)

@booking_bp.route('/reserve/<int:room_type_id>', methods=['GET', 'POST'])
@login_required
def reserve(room_type_id):
    room_type = RoomType.query.get_or_404(room_type_id)
    hotel = Hotel.query.get_or_404(room_type.hotel_id)
    form = BookingForm()

    # Pre-fill dates from query params (e.g. from search)
    if request.method == 'GET':
        check_in_str = request.args.get('check_in')
        check_out_str = request.args.get('check_out')
        guests_str = request.args.get('guests', '1')
        if check_in_str:
            try:
                form.check_in.data = datetime.strptime(check_in_str, '%Y-%m-%d').date()
            except ValueError:
                pass
        if check_out_str:
            try:
                form.check_out.data = datetime.strptime(check_out_str, '%Y-%m-%d').date()
            except ValueError:
                pass
        form.guests.data = int(guests_str)

    if form.validate_on_submit():
        check_in = form.check_in.data
        check_out = form.check_out.data

        if check_in >= check_out:
            flash('Check-out date must be after check-in date.', 'danger')
            return render_template('booking/reserve.html', form=form, room_type=room_type, hotel=hotel)

        if check_in < date.today():
            flash('Check-in date cannot be in the past.', 'danger')
            return render_template('booking/reserve.html', form=form, room_type=room_type, hotel=hotel)

        # Find an available room of this type
        # Exclude rooms with overlapping confirmed/pending reservations
        booked_room_ids = db.session.query(Reservation.room_id).filter(
            Reservation.status.in_(['Pending', 'Confirmed']),
            Reservation.check_in_date < check_out,
            Reservation.check_out_date > check_in
        ).subquery()
        available_room = Room.query.filter(
            Room.room_type_id == room_type_id,
            Room.status == 'Available',
            ~Room.id.in_(booked_room_ids)
        ).first()

        if not available_room:
            flash('No available rooms for your selected dates. Please try different dates.', 'warning')
            return render_template('booking/reserve.html', form=form, room_type=room_type, hotel=hotel)

        # Calculate prices
        total_nights = (check_out - check_in).days
        room_subtotal = room_type.price_per_night * total_nights
        tax_amount = round(room_subtotal * room_type.tax_rate, 2)
        service_fee = room_type.service_fee
        total_price = round(room_subtotal + tax_amount + service_fee, 2)

        # Create reservation
        reservation = Reservation(
            user_id=current_user.id,
            room_id=available_room.id,
            check_in_date=check_in,
            check_out_date=check_out,
            number_of_guests=form.guests.data,
            total_nights=total_nights,
            room_price=room_type.price_per_night,
            tax_amount=tax_amount,
            service_fee=service_fee,
            total_price=total_price,
            status='Pending'
        )
        db.session.add(reservation)
        db.session.commit()
        return redirect(url_for('booking.payment', reservation_id=reservation.id))

    return render_template('booking/reserve.html', form=form, room_type=room_type, hotel=hotel)

@booking_bp.route('/payment/<int:reservation_id>', methods=['GET', 'POST'])
@login_required
def payment(reservation_id):
    reservation = Reservation.query.get_or_404(reservation_id)
    if reservation.user_id != current_user.id:
        abort(403)
    if reservation.status != 'Pending':
        flash('This reservation has already been processed.', 'warning')
        return redirect(url_for('auth.profile'))

    room = Room.query.get(reservation.room_id)
    room_type = RoomType.query.get(room.room_type_id)
    hotel = Hotel.query.get(room_type.hotel_id)
    form = PaymentForm()

    if form.validate_on_submit():
        transaction_id = f'TXN-{uuid.uuid4().hex[:12].upper()}'
        payment = Payment(
            reservation_id=reservation.id,
            payment_method=form.payment_method.data,
            amount=reservation.total_price,
            payment_status='Completed',
            transaction_id=transaction_id
        )
        reservation.status = 'Confirmed'
        room.status = 'Occupied'
        db.session.add(payment)
        db.session.commit()

        # Notification
        notif = Notification(
            user_id=current_user.id,
            message=f'Your reservation #{reservation.id:06d} at {hotel.name} is confirmed! Check-in: {reservation.check_in_date.strftime("%d %b %Y")}.'
        )
        db.session.add(notif)
        db.session.commit()

        # Generate Invoice PDF and Send Confirmation Email
        try:
            pdf_bytes = generate_invoice_pdf(reservation, current_user, room, room_type, hotel, payment)
            send_booking_confirmation_email(reservation, current_user, room, room_type, hotel, payment, pdf_bytes)
            send_new_booking_admin_email(reservation, current_user, room, room_type, hotel, payment)
        except Exception as e:
            # log or print error but don't crash the user checkout flow
            print(f"Error sending booking emails: {e}")

        flash('Payment successful! Your reservation is confirmed.', 'success')
        return redirect(url_for('booking.confirmation', reservation_id=reservation.id))

    return render_template('booking/payment.html', form=form, reservation=reservation,
                           room=room, room_type=room_type, hotel=hotel)

@booking_bp.route('/confirmation/<int:reservation_id>')
@login_required
def confirmation(reservation_id):
    reservation = Reservation.query.get_or_404(reservation_id)
    if reservation.user_id != current_user.id:
        abort(403)
    room = Room.query.get(reservation.room_id)
    room_type = RoomType.query.get(room.room_type_id)
    hotel = Hotel.query.get(room_type.hotel_id)
    payment = Payment.query.filter_by(reservation_id=reservation_id).first()
    return render_template('booking/confirmation.html', reservation=reservation,
                           room=room, room_type=room_type, hotel=hotel, payment=payment)

@booking_bp.route('/cancel/<int:reservation_id>', methods=['POST'])
@login_required
def cancel(reservation_id):
    reservation = Reservation.query.get_or_404(reservation_id)
    if reservation.user_id != current_user.id:
        abort(403)
    if reservation.status == 'Cancelled':
        flash('Reservation is already cancelled.', 'warning')
        return redirect(url_for('auth.profile'))
    # Free the room
    room = Room.query.get(reservation.room_id)
    if room and reservation.status == 'Confirmed':
        room.status = 'Available'
    reservation.status = 'Cancelled'
    if reservation.payment:
        reservation.payment.payment_status = 'Refunded'
    db.session.commit()
    notif = Notification(user_id=current_user.id,
                         message=f'Reservation #{reservation.id:06d} has been cancelled.')
    db.session.add(notif)
    db.session.commit()
    flash('Reservation cancelled successfully.', 'info')
    return redirect(url_for('auth.profile'))

@booking_bp.route('/invoice/<int:reservation_id>')
@login_required
def download_invoice(reservation_id):
    reservation = Reservation.query.get_or_404(reservation_id)
    if reservation.user_id != current_user.id and not current_user.is_admin:
        abort(403)
    room = Room.query.get(reservation.room_id)
    room_type = RoomType.query.get(room.room_type_id)
    hotel = Hotel.query.get(room_type.hotel_id)
    payment = Payment.query.filter_by(reservation_id=reservation_id).first()
    if not payment:
        flash('No payment found for this reservation.', 'warning')
        return redirect(url_for('auth.profile'))
    pdf_bytes = generate_invoice_pdf(reservation, current_user, room, room_type, hotel, payment)
    return send_file(
        BytesIO(pdf_bytes),
        mimetype='application/pdf',
        as_attachment=True,
        download_name=f'invoice_{reservation.id:06d}.pdf'
    )
