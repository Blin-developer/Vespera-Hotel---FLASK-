import os
import uuid
from functools import wraps
from flask import Blueprint, render_template, redirect, url_for, flash, request, abort, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from app.extensions import db
from app.models.user import User, Role
from app.models.hotel import Hotel
from app.models.room import RoomType, Room
from app.models.reservation import Reservation
from app.models.payment import Payment
from app.models.review import Review
from app.models.contact import ContactMessage
from app.models.notification import Notification
from app.models.gallery import GalleryImage
from app.models.service import Service
from app.models.offer import Offer
from app.models.amenity import Amenity
from app.models.blog import BlogPost
from app.models.newsletter import NewsletterSubscriber
from app.forms.admin import (HotelForm, RoomTypeForm, RoomForm, UserAdminForm,
                             BookingEditForm, GalleryImageForm, ServiceForm,
                             OfferForm, AmenityForm, ReviewAdminForm, ContactReplyForm,
                             BlogPostForm)
from app.services.email_service import send_booking_status_email, send_contact_reply_email
from datetime import datetime

admin_bp = Blueprint('admin', __name__)

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            abort(403)
        return f(*args, **kwargs)
    return decorated_function

def save_image(file_storage, subfolder, app):
    ext = file_storage.filename.rsplit('.', 1)[1].lower()
    filename = f"{subfolder}_{uuid.uuid4().hex}.{ext}"
    upload_path = os.path.join(app.config['UPLOAD_FOLDER'], subfolder)
    os.makedirs(upload_path, exist_ok=True)
    file_storage.save(os.path.join(upload_path, filename))
    return filename

# ============================================================
# Dashboard
# ============================================================
@admin_bp.route('/')
@login_required
@admin_required
def dashboard():
    total_rooms = Room.query.count()
    occupied_rooms = Room.query.filter_by(status='Occupied').count()
    occupancy_rate = round((occupied_rooms / total_rooms) * 100, 1) if total_rooms > 0 else 0

    stats = {
        'users': User.query.count(),
        'hotels': Hotel.query.count(),
        'rooms': total_rooms,
        'reservations': Reservation.query.count(),
        'confirmed': Reservation.query.filter_by(status='Confirmed').count(),
        'pending': Reservation.query.filter_by(status='Pending').count(),
        'cancelled': Reservation.query.filter_by(status='Cancelled').count(),
        'revenue': db.session.query(db.func.sum(Payment.amount)).filter_by(payment_status='Completed').scalar() or 0,
        'messages': ContactMessage.query.filter_by(status='Unread').count(),
        'reviews': Review.query.count(),
        'occupancy_rate': occupancy_rate,
    }
    recent_reservations = Reservation.query.order_by(Reservation.created_at.desc()).limit(10).all()
    recent_users = User.query.order_by(User.created_at.desc()).limit(5).all()
    recent_messages = ContactMessage.query.order_by(ContactMessage.created_at.desc()).limit(5).all()
    recent_payments = Payment.query.order_by(Payment.created_at.desc()).limit(5).all()
    return render_template('admin/dashboard.html', stats=stats,
                           recent_reservations=recent_reservations, recent_users=recent_users,
                           recent_messages=recent_messages, recent_payments=recent_payments)

# ============================================================
# User Management
# ============================================================
@admin_bp.route('/users')
@login_required
@admin_required
def users():
    page = request.args.get('page', 1, type=int)
    users = User.query.paginate(page=page, per_page=20)
    return render_template('admin/users.html', users=users)

@admin_bp.route('/users/<int:user_id>/toggle')
@login_required
@admin_required
def toggle_user(user_id):
    user = User.query.get_or_404(user_id)
    if user.id == current_user.id:
        flash('You cannot deactivate your own account.', 'warning')
        return redirect(url_for('admin.users'))
    user.is_active = not user.is_active
    db.session.commit()
    action = 'activated' if user.is_active else 'deactivated'
    flash(f'User {user.username} has been {action}.', 'success')
    return redirect(url_for('admin.users'))

@admin_bp.route('/users/<int:user_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    if user.id == current_user.id:
        flash('You cannot delete your own account.', 'warning')
        return redirect(url_for('admin.users'))
    db.session.delete(user)
    db.session.commit()
    flash(f'User {user.username} deleted.', 'success')
    return redirect(url_for('admin.users'))

# ============================================================
# Hotel Management
# ============================================================
@admin_bp.route('/hotels')
@login_required
@admin_required
def hotels():
    hotels = Hotel.query.all()
    return render_template('admin/hotels.html', hotels=hotels)

@admin_bp.route('/hotels/new', methods=['GET', 'POST'])
@login_required
@admin_required
def add_hotel():
    form = HotelForm()
    if form.validate_on_submit():
        image_name = 'hotel_default.jpg'
        if form.image.data and form.image.data.filename:
            image_name = save_image(form.image.data, 'hotels', current_app)
        hotel = Hotel(
            name=form.name.data, description=form.description.data,
            address=form.address.data, city=form.city.data, country=form.country.data,
            phone=form.phone.data, email=form.email.data, rating=form.rating.data,
            image_url=image_name
        )
        db.session.add(hotel)
        db.session.commit()
        flash('Hotel added successfully!', 'success')
        return redirect(url_for('admin.hotels'))
    return render_template('admin/hotel_form.html', form=form, title='Add Hotel')

@admin_bp.route('/hotels/<int:hotel_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_hotel(hotel_id):
    hotel = Hotel.query.get_or_404(hotel_id)
    form = HotelForm(obj=hotel)
    if form.validate_on_submit():
        hotel.name = form.name.data
        hotel.description = form.description.data
        hotel.address = form.address.data
        hotel.city = form.city.data
        hotel.country = form.country.data
        hotel.phone = form.phone.data
        hotel.email = form.email.data
        hotel.rating = form.rating.data
        if form.image.data and form.image.data.filename:
            hotel.image_url = save_image(form.image.data, 'hotels', current_app)
        db.session.commit()
        flash('Hotel updated successfully!', 'success')
        return redirect(url_for('admin.hotels'))
    return render_template('admin/hotel_form.html', form=form, title='Edit Hotel', hotel=hotel)

@admin_bp.route('/hotels/<int:hotel_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_hotel(hotel_id):
    hotel = Hotel.query.get_or_404(hotel_id)
    db.session.delete(hotel)
    db.session.commit()
    flash('Hotel deleted.', 'success')
    return redirect(url_for('admin.hotels'))

# ============================================================
# Room Type Management
# ============================================================
@admin_bp.route('/room-types')
@login_required
@admin_required
def room_types():
    room_types = RoomType.query.all()
    return render_template('admin/room_types.html', room_types=room_types)

@admin_bp.route('/room-types/new', methods=['GET', 'POST'])
@login_required
@admin_required
def add_room_type():
    form = RoomTypeForm()
    form.hotel_id.choices = [(h.id, h.name) for h in Hotel.query.all()]
    if form.validate_on_submit():
        image_name = 'room_default.jpg'
        if form.image.data and form.image.data.filename:
            image_name = save_image(form.image.data, 'rooms', current_app)
        rt = RoomType(
            hotel_id=form.hotel_id.data, name=form.name.data,
            description=form.description.data, capacity=form.capacity.data,
            price_per_night=form.price_per_night.data, tax_rate=form.tax_rate.data,
            service_fee=form.service_fee.data, amenities=form.amenities.data,
            image_url=image_name
        )
        db.session.add(rt)
        db.session.commit()
        flash('Room type added!', 'success')
        return redirect(url_for('admin.room_types'))
    return render_template('admin/room_type_form.html', form=form, title='Add Room Type')

@admin_bp.route('/room-types/<int:rt_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_room_type(rt_id):
    rt = RoomType.query.get_or_404(rt_id)
    form = RoomTypeForm(obj=rt)
    form.hotel_id.choices = [(h.id, h.name) for h in Hotel.query.all()]
    if form.validate_on_submit():
        rt.hotel_id = form.hotel_id.data
        rt.name = form.name.data
        rt.description = form.description.data
        rt.capacity = form.capacity.data
        rt.price_per_night = form.price_per_night.data
        rt.tax_rate = form.tax_rate.data
        rt.service_fee = form.service_fee.data
        rt.amenities = form.amenities.data
        if form.image.data and form.image.data.filename:
            rt.image_url = save_image(form.image.data, 'rooms', current_app)
        db.session.commit()
        flash('Room type updated!', 'success')
        return redirect(url_for('admin.room_types'))
    return render_template('admin/room_type_form.html', form=form, title='Edit Room Type', rt=rt)

@admin_bp.route('/room-types/<int:rt_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_room_type(rt_id):
    rt = RoomType.query.get_or_404(rt_id)
    db.session.delete(rt)
    db.session.commit()
    flash('Room type deleted.', 'success')
    return redirect(url_for('admin.room_types'))

# ============================================================
# Rooms Management
# ============================================================
@admin_bp.route('/rooms')
@login_required
@admin_required
def rooms():
    rooms = Room.query.all()
    return render_template('admin/rooms.html', rooms=rooms)

@admin_bp.route('/rooms/new', methods=['GET', 'POST'])
@login_required
@admin_required
def add_room():
    form = RoomForm()
    form.room_type_id.choices = [(rt.id, f'{rt.hotel.name} - {rt.name}') for rt in RoomType.query.all()]
    if form.validate_on_submit():
        room = Room(room_type_id=form.room_type_id.data,
                    room_number=form.room_number.data,
                    status=form.status.data)
        db.session.add(room)
        db.session.commit()
        flash('Room added!', 'success')
        return redirect(url_for('admin.rooms'))
    return render_template('admin/room_form.html', form=form, title='Add Room')

@admin_bp.route('/rooms/<int:room_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_room(room_id):
    room = Room.query.get_or_404(room_id)
    form = RoomForm(obj=room)
    form.room_type_id.choices = [(rt.id, f'{rt.hotel.name} - {rt.name}') for rt in RoomType.query.all()]
    if form.validate_on_submit():
        room.room_type_id = form.room_type_id.data
        room.room_number = form.room_number.data
        room.status = form.status.data
        db.session.commit()
        flash('Room updated!', 'success')
        return redirect(url_for('admin.rooms'))
    return render_template('admin/room_form.html', form=form, title='Edit Room', room=room)

@admin_bp.route('/rooms/<int:room_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_room(room_id):
    room = Room.query.get_or_404(room_id)
    db.session.delete(room)
    db.session.commit()
    flash('Room deleted.', 'success')
    return redirect(url_for('admin.rooms'))

# ============================================================
# Reservations & Payments
# ============================================================
@admin_bp.route('/reservations')
@login_required
@admin_required
def reservations():
    page = request.args.get('page', 1, type=int)
    status = request.args.get('status', '')
    query = Reservation.query
    if status:
        query = query.filter_by(status=status)
    reservations = query.order_by(Reservation.created_at.desc()).paginate(page=page, per_page=20)
    return render_template('admin/reservations.html', reservations=reservations, status=status)

@admin_bp.route('/reservations/<int:res_id>/confirm', methods=['POST'])
@login_required
@admin_required
def confirm_reservation(res_id):
    res = Reservation.query.get_or_404(res_id)
    res.status = 'Confirmed'
    db.session.commit()

    # User Notification
    notif = Notification(
        user_id=res.user_id,
        message=f"Your reservation #{res.id:06d} has been confirmed by the administration."
    )
    db.session.add(notif)
    db.session.commit()

    # Send Status Email
    try:
        hotel = Hotel.query.get(res.room.room_type.hotel_id)
        send_booking_status_email(res, res.user, hotel, 'Confirmed')
    except Exception as e:
        print(f"Error sending booking confirmation email: {e}")

    flash('Reservation confirmed.', 'success')
    return redirect(url_for('admin.reservations'))

@admin_bp.route('/reservations/<int:res_id>/cancel', methods=['POST'])
@login_required
@admin_required
def cancel_reservation(res_id):
    res = Reservation.query.get_or_404(res_id)
    res.status = 'Cancelled'
    if res.payment:
        res.payment.payment_status = 'Refunded'
    room = Room.query.get(res.room_id)
    if room:
        room.status = 'Available'
    db.session.commit()

    # User Notification
    notif = Notification(
        user_id=res.user_id,
        message=f"Your reservation #{res.id:06d} has been cancelled by the administration."
    )
    db.session.add(notif)
    db.session.commit()

    # Send Status Email
    try:
        hotel = Hotel.query.get(res.room.room_type.hotel_id)
        send_booking_status_email(res, res.user, hotel, 'Cancelled')
    except Exception as e:
        print(f"Error sending booking cancellation email: {e}")

    flash('Reservation cancelled.', 'info')
    return redirect(url_for('admin.reservations'))

@admin_bp.route('/payments')
@login_required
@admin_required
def payments():
    page = request.args.get('page', 1, type=int)
    payments = Payment.query.order_by(Payment.created_at.desc()).paginate(page=page, per_page=20)
    return render_template('admin/payments.html', payments=payments)

# ============================================================
# Reviews & Messages
# ============================================================
@admin_bp.route('/reviews')
@login_required
@admin_required
def reviews():
    reviews = Review.query.order_by(Review.created_at.desc()).all()
    return render_template('admin/reviews.html', reviews=reviews)

@admin_bp.route('/reviews/<int:review_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_review(review_id):
    review = Review.query.get_or_404(review_id)
    db.session.delete(review)
    db.session.commit()
    flash('Review deleted.', 'success')
    return redirect(url_for('admin.reviews'))

@admin_bp.route('/messages')
@login_required
@admin_required
def messages():
    msgs = ContactMessage.query.order_by(ContactMessage.created_at.desc()).all()
    for m in msgs:
        m.status = 'Read'
    db.session.commit()
    return render_template('admin/messages.html', messages=msgs)

@admin_bp.route('/messages/<int:msg_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_message(msg_id):
    msg = ContactMessage.query.get_or_404(msg_id)
    db.session.delete(msg)
    db.session.commit()
    flash('Message deleted.', 'success')
    return redirect(url_for('admin.messages'))


# ============================================================
# Gallery Management
# ============================================================
@admin_bp.route('/gallery')
@login_required
@admin_required
def gallery():
    images = GalleryImage.query.order_by(GalleryImage.sort_order.asc(), GalleryImage.created_at.desc()).all()
    return render_template('admin/gallery.html', images=images)

@admin_bp.route('/gallery/new', methods=['GET', 'POST'])
@login_required
@admin_required
def add_gallery():
    form = GalleryImageForm()
    if form.validate_on_submit():
        image_name = 'default_gallery.jpg'
        if form.image.data and form.image.data.filename:
            image_name = save_image(form.image.data, 'gallery', current_app)
        img = GalleryImage(
            title=form.title.data,
            image_url=image_name,
            category=form.category.data,
            description=form.description.data,
            is_featured=form.is_featured.data,
            sort_order=form.sort_order.data
        )
        db.session.add(img)
        db.session.commit()
        flash('Gallery image added successfully!', 'success')
        return redirect(url_for('admin.gallery'))
    return render_template('admin/gallery_form.html', form=form, title='Add Gallery Image')

@admin_bp.route('/gallery/<int:img_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_gallery(img_id):
    img = GalleryImage.query.get_or_404(img_id)
    form = GalleryImageForm(obj=img)
    if form.validate_on_submit():
        img.title = form.title.data
        img.category = form.category.data
        img.description = form.description.data
        img.is_featured = form.is_featured.data
        img.sort_order = form.sort_order.data
        if form.image.data and form.image.data.filename:
            img.image_url = save_image(form.image.data, 'gallery', current_app)
        db.session.commit()
        flash('Gallery image updated successfully!', 'success')
        return redirect(url_for('admin.gallery'))
    return render_template('admin/gallery_form.html', form=form, title='Edit Gallery Image', img=img)

@admin_bp.route('/gallery/<int:img_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_gallery(img_id):
    img = GalleryImage.query.get_or_404(img_id)
    db.session.delete(img)
    db.session.commit()
    flash('Gallery image deleted.', 'success')
    return redirect(url_for('admin.gallery'))


# ============================================================
# Services Management
# ============================================================
@admin_bp.route('/services')
@login_required
@admin_required
def services():
    services = Service.query.order_by(Service.sort_order.asc(), Service.created_at.desc()).all()
    return render_template('admin/services.html', services=services)

@admin_bp.route('/services/new', methods=['GET', 'POST'])
@login_required
@admin_required
def add_service():
    form = ServiceForm()
    if form.validate_on_submit():
        image_name = 'default_service.jpg'
        if form.image.data and form.image.data.filename:
            image_name = save_image(form.image.data, 'services', current_app)
        srv = Service(
            name=form.name.data,
            description=form.description.data,
            icon=form.icon.data,
            image_url=image_name,
            price=form.price.data,
            category=form.category.data,
            is_active=form.is_active.data,
            sort_order=form.sort_order.data
        )
        db.session.add(srv)
        db.session.commit()
        flash('Service added successfully!', 'success')
        return redirect(url_for('admin.services'))
    return render_template('admin/service_form.html', form=form, title='Add Service')

@admin_bp.route('/services/<int:service_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_service(service_id):
    srv = Service.query.get_or_404(service_id)
    form = ServiceForm(obj=srv)
    if form.validate_on_submit():
        srv.name = form.name.data
        srv.description = form.description.data
        srv.icon = form.icon.data
        srv.price = form.price.data
        srv.category = form.category.data
        srv.is_active = form.is_active.data
        srv.sort_order = form.sort_order.data
        if form.image.data and form.image.data.filename:
            srv.image_url = save_image(form.image.data, 'services', current_app)
        db.session.commit()
        flash('Service updated successfully!', 'success')
        return redirect(url_for('admin.services'))
    return render_template('admin/service_form.html', form=form, title='Edit Service', srv=srv)

@admin_bp.route('/services/<int:service_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_service(service_id):
    srv = Service.query.get_or_404(service_id)
    db.session.delete(srv)
    db.session.commit()
    flash('Service deleted.', 'success')
    return redirect(url_for('admin.services'))


# ============================================================
# Offers Management
# ============================================================
@admin_bp.route('/offers')
@login_required
@admin_required
def offers():
    offers = Offer.query.order_by(Offer.created_at.desc()).all()
    return render_template('admin/offers.html', offers=offers)

@admin_bp.route('/offers/new', methods=['GET', 'POST'])
@login_required
@admin_required
def add_offer():
    form = OfferForm()
    if form.validate_on_submit():
        image_name = 'default_offer.jpg'
        if form.image.data and form.image.data.filename:
            image_name = save_image(form.image.data, 'offers', current_app)
        off = Offer(
            title=form.title.data,
            description=form.description.data,
            image_url=image_name,
            discount_percent=form.discount_percent.data,
            valid_from=form.valid_from.data,
            valid_until=form.valid_until.data,
            promo_code=form.promo_code.data,
            is_active=form.is_active.data
        )
        db.session.add(off)
        db.session.commit()
        flash('Offer added successfully!', 'success')
        return redirect(url_for('admin.offers'))
    return render_template('admin/offer_form.html', form=form, title='Add Offer')

@admin_bp.route('/offers/<int:offer_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_offer(offer_id):
    off = Offer.query.get_or_404(offer_id)
    form = OfferForm(obj=off)
    if form.validate_on_submit():
        off.title = form.title.data
        off.description = form.description.data
        off.discount_percent = form.discount_percent.data
        off.valid_from = form.valid_from.data
        off.valid_until = form.valid_until.data
        off.promo_code = form.promo_code.data
        off.is_active = form.is_active.data
        if form.image.data and form.image.data.filename:
            off.image_url = save_image(form.image.data, 'offers', current_app)
        db.session.commit()
        flash('Offer updated successfully!', 'success')
        return redirect(url_for('admin.offers'))
    return render_template('admin/offer_form.html', form=form, title='Edit Offer', off=off)

@admin_bp.route('/offers/<int:offer_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_offer(offer_id):
    off = Offer.query.get_or_404(offer_id)
    db.session.delete(off)
    db.session.commit()
    flash('Offer deleted.', 'success')
    return redirect(url_for('admin.offers'))


# ============================================================
# Amenities Management
# ============================================================
@admin_bp.route('/amenities')
@login_required
@admin_required
def amenities():
    amenities = Amenity.query.order_by(Amenity.category.asc(), Amenity.name.asc()).all()
    return render_template('admin/amenities.html', amenities=amenities)

@admin_bp.route('/amenities/new', methods=['GET', 'POST'])
@login_required
@admin_required
def add_amenity():
    form = AmenityForm()
    if form.validate_on_submit():
        amn = Amenity(
            name=form.name.data,
            description=form.description.data,
            icon=form.icon.data,
            category=form.category.data,
            is_active=form.is_active.data
        )
        db.session.add(amn)
        db.session.commit()
        flash('Amenity added successfully!', 'success')
        return redirect(url_for('admin.amenities'))
    return render_template('admin/amenity_form.html', form=form, title='Add Amenity')

@admin_bp.route('/amenities/<int:amenity_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_amenity(amenity_id):
    amn = Amenity.query.get_or_404(amenity_id)
    form = AmenityForm(obj=amn)
    if form.validate_on_submit():
        amn.name = form.name.data
        amn.description = form.description.data
        amn.icon = form.icon.data
        amn.category = form.category.data
        amn.is_active = form.is_active.data
        db.session.commit()
        flash('Amenity updated successfully!', 'success')
        return redirect(url_for('admin.amenities'))
    return render_template('admin/amenity_form.html', form=form, title='Edit Amenity', amn=amn)

@admin_bp.route('/amenities/<int:amenity_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_amenity(amenity_id):
    amn = Amenity.query.get_or_404(amenity_id)
    db.session.delete(amn)
    db.session.commit()
    flash('Amenity deleted.', 'success')
    return redirect(url_for('admin.amenities'))


# ============================================================
# User Edit / Create
# ============================================================
@admin_bp.route('/users/new', methods=['GET', 'POST'])
@login_required
@admin_required
def add_user():
    form = UserAdminForm()
    form.role_id.choices = [(r.id, r.name) for r in Role.query.all()]
    if form.validate_on_submit():
        if User.query.filter_by(email=form.email.data).first():
            flash('A user with that email already exists.', 'danger')
        elif User.query.filter_by(username=form.username.data).first():
            flash('A user with that username already exists.', 'danger')
        else:
            user = User(
                username=form.username.data,
                email=form.email.data,
                role_id=form.role_id.data,
                is_active=form.is_active.data,
                email_verified=form.email_verified.data
            )
            if form.new_password.data:
                user.set_password(form.new_password.data)
            else:
                user.set_password('ChangeMe123!')
            db.session.add(user)
            db.session.commit()
            flash(f'User {user.username} created successfully!', 'success')
            return redirect(url_for('admin.users'))
    return render_template('admin/user_form.html', form=form, title='Add User')

@admin_bp.route('/users/<int:user_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_user(user_id):
    user = User.query.get_or_404(user_id)
    form = UserAdminForm(obj=user)
    form.role_id.choices = [(r.id, r.name) for r in Role.query.all()]
    if form.validate_on_submit():
        # Check email conflict (excluding current user)
        existing = User.query.filter(User.email == form.email.data, User.id != user.id).first()
        if existing:
            flash('That email is already in use by another account.', 'danger')
        else:
            user.username = form.username.data
            user.email = form.email.data
            user.role_id = form.role_id.data
            user.is_active = form.is_active.data
            user.email_verified = form.email_verified.data
            if form.new_password.data:
                user.set_password(form.new_password.data)
            db.session.commit()
            flash(f'User {user.username} updated successfully!', 'success')
            return redirect(url_for('admin.users'))
    return render_template('admin/user_form.html', form=form, title='Edit User', user=user)


# ============================================================
# Booking Edit / Create / Delete
# ============================================================
@admin_bp.route('/reservations/<int:res_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_reservation(res_id):
    res = Reservation.query.get_or_404(res_id)
    form = BookingEditForm(obj=res)
    if form.validate_on_submit():
        old_status = res.status
        res.check_in_date = form.check_in_date.data
        res.check_out_date = form.check_out_date.data
        # Recalculate nights
        delta = (form.check_out_date.data - form.check_in_date.data).days
        if delta < 1:
            flash('Check-out must be after check-in.', 'danger')
            return render_template('admin/reservation_form.html', form=form, res=res, title='Edit Booking')
        res.total_nights = delta
        res.number_of_guests = form.number_of_guests.data
        new_status = form.status.data
        res.status = new_status
        # Recalculate price
        room_type = res.room.room_type
        room_price = room_type.price_per_night * delta
        tax_amount = room_price * room_type.tax_rate
        service_fee = room_type.service_fee
        res.room_price = room_price
        res.tax_amount = tax_amount
        res.service_fee = service_fee
        res.total_price = room_price + tax_amount + service_fee
        # Update room status
        if new_status == 'Cancelled' and old_status != 'Cancelled':
            res.room.status = 'Available'
            if res.payment:
                res.payment.payment_status = 'Refunded'
        elif new_status in ['Confirmed', 'Pending'] and old_status == 'Cancelled':
            res.room.status = 'Occupied'
        db.session.commit()
        # Notify guest of status change
        if new_status != old_status:
            try:
                hotel = res.room.room_type.hotel
                send_booking_status_email(res, res.user, hotel, new_status)
            except Exception as e:
                print(f'Error sending status email: {e}')
        flash(f'Booking #{res.id:06d} updated successfully!', 'success')
        return redirect(url_for('admin.reservations'))
    return render_template('admin/reservation_form.html', form=form, res=res, title='Edit Booking')

@admin_bp.route('/reservations/<int:res_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_reservation(res_id):
    res = Reservation.query.get_or_404(res_id)
    # Free up the room
    if res.room:
        res.room.status = 'Available'
    db.session.delete(res)
    db.session.commit()
    flash(f'Booking #{res_id:06d} permanently deleted.', 'success')
    return redirect(url_for('admin.reservations'))


# ============================================================
# Reviews / Testimonials — Create & Edit
# ============================================================
@admin_bp.route('/reviews/new', methods=['GET', 'POST'])
@login_required
@admin_required
def add_review():
    form = ReviewAdminForm()
    form.hotel_id.choices = [(h.id, h.name) for h in Hotel.query.all()]
    form.user_id.choices = [(u.id, f'{u.username} ({u.email})') for u in User.query.order_by(User.username).all()]
    if form.validate_on_submit():
        review = Review(
            hotel_id=form.hotel_id.data,
            user_id=form.user_id.data,
            rating=int(form.rating.data),
            comment=form.comment.data
        )
        db.session.add(review)
        db.session.commit()
        flash('Review added successfully!', 'success')
        return redirect(url_for('admin.reviews'))
    return render_template('admin/review_form.html', form=form, title='Add Review')

@admin_bp.route('/reviews/<int:review_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_review(review_id):
    review = Review.query.get_or_404(review_id)
    form = ReviewAdminForm(obj=review)
    form.hotel_id.choices = [(h.id, h.name) for h in Hotel.query.all()]
    form.user_id.choices = [(u.id, f'{u.username} ({u.email})') for u in User.query.order_by(User.username).all()]
    if request.method == 'GET':
        form.rating.data = str(review.rating)
    if form.validate_on_submit():
        review.hotel_id = form.hotel_id.data
        review.user_id = form.user_id.data
        review.rating = int(form.rating.data)
        review.comment = form.comment.data
        db.session.commit()
        flash('Review updated successfully!', 'success')
        return redirect(url_for('admin.reviews'))
    return render_template('admin/review_form.html', form=form, title='Edit Review', review=review)


# ============================================================
# Contact Messages — Reply & View
# ============================================================
@admin_bp.route('/messages/<int:msg_id>/reply', methods=['GET', 'POST'])
@login_required
@admin_required
def reply_message(msg_id):
    msg = ContactMessage.query.get_or_404(msg_id)
    msg.status = 'Read'
    db.session.commit()
    form = ContactReplyForm()
    if form.validate_on_submit():
        try:
            send_contact_reply_email(msg, form.reply_message.data)
            flash(f'Reply sent to {msg.email} successfully!', 'success')
        except Exception as e:
            print(f'Error sending reply email: {e}')
            flash('Reply could not be sent via email. Check SMTP settings.', 'warning')
        return redirect(url_for('admin.messages'))
    return render_template('admin/message_reply.html', form=form, msg=msg, title='Reply to Message')


# ============================================================
# Blog Posts Management
# ============================================================
@admin_bp.route('/blog')
@login_required
@admin_required
def blog_posts():
    posts = BlogPost.query.order_by(BlogPost.created_at.desc()).all()
    return render_template('admin/blog_posts.html', posts=posts)

@admin_bp.route('/blog/new', methods=['GET', 'POST'])
@login_required
@admin_required
def add_blog_post():
    form = BlogPostForm()
    if form.validate_on_submit():
        slug = form.slug.data.strip() if form.slug.data else ''
        if not slug:
            import re
            slug = re.sub(r'[^a-z0-9]+', '-', form.title.data.lower()).strip('-')
        # Ensure unique slug
        base_slug = slug
        counter = 1
        while BlogPost.query.filter_by(slug=slug).first():
            slug = f'{base_slug}-{counter}'
            counter += 1
        image_name = None
        if form.image.data and form.image.data.filename:
            image_name = save_image(form.image.data, 'blog', current_app)
        elif form.image_url.data:
            image_name = form.image_url.data
        post = BlogPost(
            title=form.title.data,
            slug=slug,
            excerpt=form.excerpt.data,
            content=form.content.data,
            image_url=image_name,
            category=form.category.data,
            author=form.author.data,
            is_featured=form.is_featured.data,
            is_published=form.is_published.data
        )
        db.session.add(post)
        db.session.commit()
        flash('Blog post created!', 'success')
        return redirect(url_for('admin.blog_posts'))
    return render_template('admin/blog_form.html', form=form, title='Add Blog Post')

@admin_bp.route('/blog/<int:post_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_blog_post(post_id):
    post = BlogPost.query.get_or_404(post_id)
    form = BlogPostForm(obj=post)
    if request.method == 'GET':
        form.image_url.data = post.image_url if post.image_url and post.image_url.startswith('http') else ''
    if form.validate_on_submit():
        post.title = form.title.data
        if form.slug.data and form.slug.data != post.slug:
            post.slug = form.slug.data
        post.excerpt = form.excerpt.data
        post.content = form.content.data
        post.category = form.category.data
        post.author = form.author.data
        post.is_featured = form.is_featured.data
        post.is_published = form.is_published.data
        if form.image.data and form.image.data.filename:
            post.image_url = save_image(form.image.data, 'blog', current_app)
        elif form.image_url.data:
            post.image_url = form.image_url.data
        db.session.commit()
        flash('Blog post updated!', 'success')
        return redirect(url_for('admin.blog_posts'))
    return render_template('admin/blog_form.html', form=form, title='Edit Blog Post', post=post)

@admin_bp.route('/blog/<int:post_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_blog_post(post_id):
    post = BlogPost.query.get_or_404(post_id)
    db.session.delete(post)
    db.session.commit()
    flash('Blog post deleted.', 'success')
    return redirect(url_for('admin.blog_posts'))


# ============================================================
# Newsletter Subscribers Management
# ============================================================
@admin_bp.route('/newsletter')
@login_required
@admin_required
def newsletter():
    subscribers = NewsletterSubscriber.query.order_by(NewsletterSubscriber.subscribed_at.desc()).all()
    return render_template('admin/newsletter.html', subscribers=subscribers)

@admin_bp.route('/newsletter/<int:sub_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_subscriber(sub_id):
    sub = NewsletterSubscriber.query.get_or_404(sub_id)
    db.session.delete(sub)
    db.session.commit()
    flash('Subscriber removed.', 'success')
    return redirect(url_for('admin.newsletter'))
