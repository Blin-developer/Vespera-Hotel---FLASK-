from flask import Blueprint, render_template, request, flash, redirect, url_for, jsonify, Response, make_response
from app.models import (Hotel, RoomType, Room, Review, ContactMessage, Reservation,
                        User, Role, Notification, GalleryImage, Service, Offer,
                        NewsletterSubscriber, BlogPost)
from app.extensions import db
from app.forms.booking import RoomSearchForm, ContactForm, ReviewForm
from flask_login import login_required, current_user
from app.services.email_service import send_inquiry_to_admin, send_inquiry_confirmation_email
from datetime import datetime

main_bp = Blueprint('main', __name__)

# ============================================================
# Static / Informational Pages
# ============================================================

@main_bp.route('/')
@main_bp.route('/home')
def home():
    hotels = Hotel.query.order_by(Hotel.rating.desc()).limit(6).all()
    room_types = RoomType.query.limit(6).all()
    reviews = Review.query.order_by(Review.created_at.desc()).limit(6).all()
    search_form = RoomSearchForm()
    stats = {
        'hotels': Hotel.query.count(),
        'reservations': Reservation.query.filter_by(status='Confirmed').count(),
        'guests': 12000,
        'countries': 32
    }
    return render_template('index.html', hotels=hotels, room_types=room_types,
                           reviews=reviews, search_form=search_form, stats=stats)

@main_bp.route('/hotels')
def hotels():
    page = request.args.get('page', 1, type=int)
    query = request.args.get('q', '')
    city = request.args.get('city', '')
    hotels_query = Hotel.query
    if query:
        hotels_query = hotels_query.filter(Hotel.name.ilike(f'%{query}%'))
    if city:
        hotels_query = hotels_query.filter(Hotel.city.ilike(f'%{city}%'))
    hotels = hotels_query.paginate(page=page, per_page=9)
    cities = db.session.query(Hotel.city).distinct().all()
    return render_template('hotels/list.html', hotels=hotels, cities=cities, query=query, city=city)

@main_bp.route('/hotels/<int:hotel_id>')
def hotel_detail(hotel_id):
    hotel = Hotel.query.get_or_404(hotel_id)
    reviews = Review.query.filter_by(hotel_id=hotel_id).order_by(Review.created_at.desc()).limit(10).all()
    room_types = RoomType.query.filter_by(hotel_id=hotel_id).all()
    review_form = ReviewForm()
    return render_template('hotels/detail.html', hotel=hotel, reviews=reviews,
                           room_types=room_types, review_form=review_form)

@main_bp.route('/hotels/<int:hotel_id>/review', methods=['POST'])
@login_required
def add_review(hotel_id):
    hotel = Hotel.query.get_or_404(hotel_id)
    form = ReviewForm()
    if form.validate_on_submit():
        existing = Review.query.filter_by(user_id=current_user.id, hotel_id=hotel_id).first()
        if existing:
            flash('You have already reviewed this hotel.', 'warning')
        else:
            review = Review(
                user_id=current_user.id,
                hotel_id=hotel_id,
                rating=int(form.rating.data),
                comment=form.comment.data
            )
            db.session.add(review)
            # Update hotel average rating
            all_reviews = Review.query.filter_by(hotel_id=hotel_id).all()
            avg = (sum(r.rating for r in all_reviews) + int(form.rating.data)) / (len(all_reviews) + 1)
            hotel.rating = round(avg, 1)
            db.session.commit()
            flash('Your review has been posted!', 'success')
    return redirect(url_for('main.hotel_detail', hotel_id=hotel_id))

@main_bp.route('/rooms')
def rooms():
    page = request.args.get('page', 1, type=int)
    hotel_id = request.args.get('hotel_id', None, type=int)
    max_price = request.args.get('max_price', None, type=float)
    check_in = request.args.get('check_in', None)
    check_out = request.args.get('check_out', None)
    query = RoomType.query
    if hotel_id:
        query = query.filter_by(hotel_id=hotel_id)
    if max_price:
        query = query.filter(RoomType.price_per_night <= max_price)
    # Filter by date availability
    if check_in and check_out:
        try:
            ci = datetime.strptime(check_in, '%Y-%m-%d').date()
            co = datetime.strptime(check_out, '%Y-%m-%d').date()
            # Find room_type IDs that have at least one available room for those dates
            booked_room_ids = db.session.query(Reservation.room_id).filter(
                Reservation.status.in_(['Pending', 'Confirmed']),
                Reservation.check_in_date < co,
                Reservation.check_out_date > ci
            ).subquery()
            available_rt_ids = db.session.query(Room.room_type_id).filter(
                Room.status == 'Available',
                ~Room.id.in_(booked_room_ids)
            ).distinct().subquery()
            query = query.filter(RoomType.id.in_(available_rt_ids))
        except ValueError:
            pass
    room_types = query.paginate(page=page, per_page=9)
    hotels = Hotel.query.all()
    return render_template('rooms/list.html', room_types=room_types, hotels=hotels,
                           hotel_id=hotel_id, max_price=max_price,
                           check_in=check_in, check_out=check_out)

@main_bp.route('/suites')
def suites():
    page = request.args.get('page', 1, type=int)
    hotel_id = request.args.get('hotel_id', None, type=int)
    max_price = request.args.get('max_price', None, type=float)
    query = RoomType.query.filter(RoomType.name.ilike('%Suite%'))
    if hotel_id:
        query = query.filter_by(hotel_id=hotel_id)
    if max_price:
        query = query.filter(RoomType.price_per_night <= max_price)
    room_types = query.paginate(page=page, per_page=9)
    hotels = Hotel.query.all()
    return render_template('pages/suites.html', room_types=room_types, hotels=hotels,
                           hotel_id=hotel_id, max_price=max_price)

@main_bp.route('/spa')
def spa():
    return render_template('pages/spa.html')

@main_bp.route('/pool')
def pool():
    return render_template('pages/pool.html')

@main_bp.route('/offers')
def offers():
    offers = Offer.query.filter_by(is_active=True).all()
    return render_template('pages/offers.html', offers=offers)

@main_bp.route('/rooms/<int:room_type_id>')
def room_detail(room_type_id):
    room_type = RoomType.query.get_or_404(room_type_id)
    hotel = Hotel.query.get(room_type.hotel_id)
    available_rooms = Room.query.filter_by(room_type_id=room_type_id, status='Available').all()
    return render_template('rooms/detail.html', room_type=room_type,
                           hotel=hotel, available_rooms=available_rooms)

@main_bp.route('/about')
def about():
    return render_template('pages/about.html')

@main_bp.route('/services')
def services():
    services = Service.query.filter_by(is_active=True).order_by(Service.sort_order.asc()).all()
    return render_template('pages/services.html', services=services)

@main_bp.route('/gallery')
def gallery():
    images = GalleryImage.query.order_by(GalleryImage.sort_order.asc()).all()
    return render_template('pages/gallery.html', images=images)

@main_bp.route('/restaurant')
def restaurant():
    return render_template('pages/restaurant.html')

@main_bp.route('/privacy')
def privacy():
    return render_template('pages/privacy.html')

@main_bp.route('/terms')
def terms():
    return render_template('pages/terms.html')

@main_bp.route('/faq')
def faq():
    return render_template('pages/faq.html')

@main_bp.route('/blog')
def blog():
    page = request.args.get('page', 1, type=int)
    posts = BlogPost.query.filter_by(is_published=True).order_by(BlogPost.created_at.desc()).paginate(page=page, per_page=9)
    featured = BlogPost.query.filter_by(is_published=True, is_featured=True).order_by(BlogPost.created_at.desc()).first()
    return render_template('pages/blog.html', posts=posts, featured=featured)

@main_bp.route('/blog/<slug>')
def blog_detail(slug):
    post = BlogPost.query.filter_by(slug=slug, is_published=True).first_or_404()
    recent_posts = BlogPost.query.filter(BlogPost.id != post.id, BlogPost.is_published == True).order_by(BlogPost.created_at.desc()).limit(3).all()
    return render_template('pages/blog_detail.html', post=post, recent_posts=recent_posts)

@main_bp.route('/contact', methods=['GET', 'POST'])
def contact():
    form = ContactForm()
    if form.validate_on_submit():
        msg = ContactMessage(
            name=form.name.data,
            email=form.email.data,
            subject=form.subject.data,
            message=form.message.data
        )
        db.session.add(msg)
        db.session.commit()

        # Admin Notification
        try:
            admin_role = Role.query.filter_by(name='Admin').first()
            if admin_role:
                admin_user = User.query.filter_by(role_id=admin_role.id).first()
                if admin_user:
                    notif = Notification(
                        user_id=admin_user.id,
                        message=f"New inquiry from {msg.name}: '{msg.subject[:50]}...'"
                    )
                    db.session.add(notif)
                    db.session.commit()
        except Exception as e:
            print(f"Error creating admin notification for inquiry: {e}")

        # Send Emails
        try:
            send_inquiry_confirmation_email(msg)
            send_inquiry_to_admin(msg)
        except Exception as e:
            print(f"Error sending inquiry emails: {e}")

        flash('Your message has been sent! We will reply within 24 hours.', 'success')
        return redirect(url_for('main.contact'))
    return render_template('pages/contact.html', form=form)

# ============================================================
# Newsletter Subscription
# ============================================================
@main_bp.route('/newsletter/subscribe', methods=['POST'])
def newsletter_subscribe():
    email = request.form.get('email', '').strip()
    if not email or '@' not in email:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return jsonify({'success': False, 'message': 'Please enter a valid email address.'}), 400
        flash('Please enter a valid email address.', 'warning')
        return redirect(request.referrer or url_for('main.home'))
    existing = NewsletterSubscriber.query.filter_by(email=email).first()
    if existing:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return jsonify({'success': True, 'message': 'You are already subscribed!'})
        flash('You are already subscribed!', 'info')
        return redirect(request.referrer or url_for('main.home'))
    subscriber = NewsletterSubscriber(email=email)
    db.session.add(subscriber)
    db.session.commit()
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return jsonify({'success': True, 'message': 'Successfully subscribed!'})
    flash('Successfully subscribed to our newsletter!', 'success')
    return redirect(request.referrer or url_for('main.home'))

# ============================================================
# SEO: robots.txt & sitemap.xml
# ============================================================
@main_bp.route('/robots.txt')
def robots_txt():
    content = """User-agent: *\nAllow: /\nDisallow: /admin/\nDisallow: /auth/\nDisallow: /booking/\n\nSitemap: {}""".format(url_for('main.sitemap_xml', _external=True))
    return Response(content, mimetype='text/plain')

@main_bp.route('/sitemap.xml')
def sitemap_xml():
    pages = []
    # Static pages
    static_routes = ['main.home', 'main.hotels', 'main.rooms', 'main.suites',
                     'main.spa', 'main.pool', 'main.restaurant', 'main.services',
                     'main.gallery', 'main.offers', 'main.about', 'main.contact',
                     'main.blog', 'main.faq', 'main.privacy', 'main.terms']
    for route in static_routes:
        pages.append(url_for(route, _external=True))
    # Dynamic hotel pages
    for hotel in Hotel.query.all():
        pages.append(url_for('main.hotel_detail', hotel_id=hotel.id, _external=True))
    # Dynamic room pages
    for rt in RoomType.query.all():
        pages.append(url_for('main.room_detail', room_type_id=rt.id, _external=True))
    # Dynamic blog pages
    for post in BlogPost.query.filter_by(is_published=True).all():
        pages.append(url_for('main.blog_detail', slug=post.slug, _external=True))

    xml = '<?xml version="1.0" encoding="UTF-8"?>\n'
    xml += '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    for url in pages:
        xml += f'  <url><loc>{url}</loc></url>\n'
    xml += '</urlset>'
    return Response(xml, mimetype='application/xml')
