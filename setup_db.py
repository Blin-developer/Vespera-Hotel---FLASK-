"""
setup_db.py — One-time database setup and seeder.
Run: python setup_db.py
Creates all tables and seeds sample data including admin user.
"""
from datetime import datetime, date
from app import create_app
from app.extensions import db
from app.models.user import User, Role
from app.models.hotel import Hotel
from app.models.room import RoomType, Room
from app.models.notification import Notification
from app.models.gallery import GalleryImage
from app.models.service import Service
from app.models.offer import Offer
from app.models.amenity import Amenity
from app.models.review import Review
from app.models.blog import BlogPost
from app.models.newsletter import NewsletterSubscriber

app = create_app()

with app.app_context():
    print("Creating all database tables...")
    db.create_all()

    # ── Roles ─────────────────────────────────────────────
    if not Role.query.first():
        print("Seeding roles...")
        admin_role = Role(name='Admin')
        user_role  = Role(name='User')
        db.session.add_all([admin_role, user_role])
        db.session.commit()
    else:
        admin_role = Role.query.filter_by(name='Admin').first()
        user_role  = Role.query.filter_by(name='User').first()

    # ── Users ─────────────────────────────────────────────
    if not User.query.filter_by(email='admin@hotel.com').first():
        print("Seeding admin user...")
        admin = User(
            username='admin',
            email='admin@hotel.com',
            role_id=admin_role.id,
            email_verified=True,
            is_active=True
        )
        admin.set_password('admin123')
        db.session.add(admin)

    if not User.query.filter_by(email='user@hotel.com').first():
        print("Seeding demo user...")
        demo = User(
            username='demouser',
            email='user@hotel.com',
            role_id=user_role.id,
            email_verified=True,
            is_active=True
        )
        demo.set_password('user123')
        db.session.add(demo)
        db.session.commit()

        demo_user = User.query.filter_by(email='user@hotel.com').first()
        notif = Notification(
            user_id=demo_user.id,
            message='Welcome to Luxury Hotels! Explore our premium collection.'
        )
        db.session.add(notif)

    db.session.commit()

    # ── Hotels ─────────────────────────────────────────────
    if not Hotel.query.first():
        print("Seeding hotels...")
        hotels_data = [
            dict(name='Vespera Palazzo', city='Rome', country='Italy',
                 address='Via della Conciliazione 15, Rome', phone='+39 06 1234 5678',
                 email='palazzo@vesperacollection.com', rating=4.9,
                 image_url='https://images.unsplash.com/photo-1542314831-068cd1dbfeeb?auto=format&fit=crop&w=1200&h=800&q=80',
                 description='A magnificent 5-star palazzo retold with contemporary elegance in the heart of Rome, steps from the Vatican. Experience historical architecture combined with Michelin-starred dining, private butler service, and a breathtaking rooftop garden.'),
            dict(name='Vespera Azure', city='Santorini', country='Greece',
                 address='Oia Cliff Road, Santorini', phone='+30 2286 012345',
                 email='azure@vesperacollection.com', rating=4.8,
                 image_url='https://images.unsplash.com/photo-1506973035872-a4ec16b8e8d9?auto=format&fit=crop&w=1200&h=800&q=80',
                 description='Perched on the iconic Santorini caldera cliffside with panoramic vistas of the deep blue Aegean sea. Featuring private infinity plunge pools, authentic Mediterranean gastronomy, and sunset terrace suites.'),
            dict(name='Vespera Alpine', city='Zermatt', country='Switzerland',
                 address='Bahnhofstrasse 3, Zermatt', phone='+41 27 966 0000',
                 email='alpine@vesperacollection.com', rating=4.7,
                 image_url='https://images.unsplash.com/photo-1502784444187-359ac186c5bb?auto=format&fit=crop&w=1200&h=800&q=80',
                 description='A refined architectural haven nestled at the foot of the Matterhorn in Zermatt. Ski-in/ski-out lounge spaces, an expansive thermal spring spa, and wood-fired fine dining establish this alpine masterpiece.'),
            dict(name='Vespera Oasis', city='Dubai', country='UAE',
                 address='Jumeirah Beach Road, Dubai', phone='+971 4 301 7777',
                 email='oasis@vesperacollection.com', rating=4.9,
                 image_url='https://images.unsplash.com/photo-1582719508461-905c673771fd?auto=format&fit=crop&w=1200&h=800&q=80',
                 description='A secluded coastal sanctuary where desert grandeur meets sea breeze serenity. Surrounded by pristine private beaches, lush palms, and award-winning architecture in exclusive Dubai.'),
            dict(name='Vespera Ryokan', city='Kyoto', country='Japan',
                 address='Gion District, Kyoto', phone='+81 75 561 1234',
                 email='ryokan@vesperacollection.com', rating=4.8,
                 image_url='https://images.unsplash.com/photo-1493976040374-85c8e12f0c0e?auto=format&fit=crop&w=1200&h=800&q=80',
                 description='A tranquil traditional ryokan reimagined with ultra-luxurious modern amenities. Featuring private hot-spring onsens, stone zen gardens, and bespoke seasonal kaiseki dining in Kyoto\'s Gion district.'),
            dict(name='Vespera Tower', city='New York', country='USA',
                 address='5th Avenue & 57th Street, New York', phone='+1 212 555 0100',
                 email='tower@vesperacollection.com', rating=4.7,
                 image_url='https://images.unsplash.com/photo-1517840901100-8179e982acb7?auto=format&fit=crop&w=1200&h=800&q=80',
                 description='An iconic luxury high-rise overlooking Central Park in Manhattan. Grand residences with floor-to-ceiling skylines, a private member club lounge, and instant access to Fifth Avenue boutique shopping.'),
        ]
        for hd in hotels_data:
            h = Hotel(**hd)
            db.session.add(h)
        db.session.commit()

        # ── Room Types ──────────────────────────────────────
        print("Seeding room types...")
        all_hotels = Hotel.query.all()
        
        # Image grids to ensure every single room has a completely different luxury image
        room_images = {
            'Vespera Palazzo': {
                'Deluxe Room': 'https://images.unsplash.com/photo-1618773928121-c32242e63f39?auto=format&fit=crop&w=800&h=530&q=80',
                'Junior Suite': 'https://images.unsplash.com/photo-1631049307264-da0ec9d70304?auto=format&fit=crop&w=800&h=530&q=80',
                'Presidential Suite': 'https://images.unsplash.com/photo-1600210492486-724fe5c67fb0?auto=format&fit=crop&w=800&h=530&q=80'
            },
            'Vespera Azure': {
                'Deluxe Room': 'https://images.unsplash.com/photo-1590490360182-c33d57733427?auto=format&fit=crop&w=800&h=530&q=80',
                'Junior Suite': 'https://images.unsplash.com/photo-1578683010236-d716f9a3f461?auto=format&fit=crop&w=800&h=530&q=80',
                'Presidential Suite': 'https://images.unsplash.com/photo-1618219908412-a29a1bb7b86e?auto=format&fit=crop&w=800&h=530&q=80'
            },
            'Vespera Alpine': {
                'Deluxe Room': 'https://images.unsplash.com/photo-1582719478250-c89cae4dc85b?auto=format&fit=crop&w=800&h=530&q=80',
                'Junior Suite': 'https://images.unsplash.com/photo-1505691938895-1758d7feb511?auto=format&fit=crop&w=800&h=530&q=80',
                'Presidential Suite': 'https://images.unsplash.com/photo-1540518614846-7eded433c457?auto=format&fit=crop&w=800&h=530&q=80'
            },
            'Vespera Oasis': {
                'Deluxe Room': 'https://images.unsplash.com/photo-1566665797739-1674de7a421a?auto=format&fit=crop&w=800&h=530&q=80',
                'Junior Suite': 'https://images.unsplash.com/photo-1591088398332-8a7791972843?auto=format&fit=crop&w=800&h=530&q=80',
                'Presidential Suite': 'https://images.unsplash.com/photo-1598928506311-c55ded91a20c?auto=format&fit=crop&w=800&h=530&q=80'
            },
            'Vespera Ryokan': {
                'Deluxe Room': 'https://images.unsplash.com/photo-1595526114035-0d45ed16cfbf?auto=format&fit=crop&w=800&h=530&q=80',
                'Junior Suite': 'https://images.unsplash.com/photo-1608198399988-341f712c3711?auto=format&fit=crop&w=800&h=530&q=80',
                'Presidential Suite': 'https://images.unsplash.com/photo-1592229505726-ca121723b8ef?auto=format&fit=crop&w=800&h=530&q=80'
            },
            'Vespera Tower': {
                'Deluxe Room': 'https://images.unsplash.com/photo-1596394516093-501ba68a0ba6?auto=format&fit=crop&w=800&h=530&q=80',
                'Junior Suite': 'https://images.unsplash.com/photo-1600121848594-d8644e57abab?auto=format&fit=crop&w=800&h=530&q=80',
                'Presidential Suite': 'https://images.unsplash.com/photo-1571896349842-33c89424de2d?auto=format&fit=crop&w=800&h=530&q=80'
            }
        }

        room_configs = [
            dict(name='Deluxe Room', capacity=2, price_per_night=350, tax_rate=0.12, service_fee=45,
                 amenities='King Bed, Panoramic View, Free Highspeed WiFi, In-room Bar, Smart TV, Premium Climate Control, Italian Marble Bathroom, Luxury Bathrobes',
                 description='Elegantly curated deluxe room featuring a plush king-size bed, handcrafted designer furnishings, panoramic vista windows, and an exquisite Italian marble bathroom complete with walk-in rain shower.'),
            dict(name='Junior Suite', capacity=3, price_per_night=650, tax_rate=0.12, service_fee=75,
                 amenities='King Bed, Cozy Living Lounge, Deep Soak Tub, Private Balcony, Espresso Station, 24/7 Butler Service, Sound System, Wellness Pillow Menu',
                 description='Our spacious Junior Suites blend living and relaxation areas with custom-appointed details. Encompassing a panoramic balcony, deep soaking tub, and access to round-the-clock Vespera butler service.'),
            dict(name='Presidential Suite', capacity=4, price_per_night=1800, tax_rate=0.12, service_fee=200,
                 amenities='Grand Master Bedroom, Dining Hall, Private Terrace Pool, Private Fitness Gym, Rolls Royce Airport Transfer, In-Suite Sommelier Bar, Kitchenette',
                 description='The pinnacle of luxurious living. The Presidential Suite offers a grand layout with private infinity pool terraces, full spa amenities, dining salon, and private chauffeur transfers.'),
        ]
        
        room_counts = {'Deluxe Room': 8, 'Junior Suite': 5, 'Presidential Suite': 2}
        room_num = 101
        for hotel in all_hotels:
            for rc in room_configs:
                img_url = room_images.get(hotel.name, {}).get(rc['name'], 'room_default.jpg')
                rt = RoomType(
                    hotel_id=hotel.id,
                    name=rc['name'],
                    capacity=rc['capacity'],
                    price_per_night=rc['price_per_night'],
                    tax_rate=rc['tax_rate'],
                    service_fee=rc['service_fee'],
                    amenities=rc['amenities'],
                    description=rc['description'],
                    image_url=img_url
                )
                db.session.add(rt)
                db.session.flush()
                for i in range(room_counts[rc['name']]):
                    room = Room(room_type_id=rt.id, room_number=f'{room_num}', status='Available')
                    db.session.add(room)
                    room_num += 1
        db.session.commit()

    # ── Gallery Images ──────────────────────────────────────
    if not GalleryImage.query.first():
        print("Seeding gallery images...")
        gallery_data = [
            dict(title='Vespera Palazzo (Rome)', category='hotels', is_featured=True, sort_order=1,
                 image_url='https://images.unsplash.com/photo-1596436889106-be35e843f974?auto=format&fit=crop&w=600&h=800&q=80'),
            dict(title='Palazzo Junior Suite', category='suites', is_featured=False, sort_order=2,
                 image_url='https://images.unsplash.com/photo-1618219908412-a29a1bb7b86e?auto=format&fit=crop&w=600&h=500&q=80'),
            dict(title='Azure Infinity Pool', category='pools', is_featured=True, sort_order=3,
                 image_url='https://images.unsplash.com/photo-1576013551627-0cc20b96c2a7?auto=format&fit=crop&w=600&h=700&q=80'),
            dict(title='Vespera Fine Dining Cuisine', category='dining', is_featured=True, sort_order=4,
                 image_url='https://images.unsplash.com/photo-1504674900247-0877df9cc836?auto=format&fit=crop&w=600&h=500&q=80'),
            dict(title='Vespera Azure (Santorini)', category='hotels', is_featured=True, sort_order=5,
                 image_url='https://images.unsplash.com/photo-1533105079780-92b9be482077?auto=format&fit=crop&w=600&h=900&q=80'),
            dict(title='Caldera Cliffside Suite', category='suites', is_featured=False, sort_order=6,
                 image_url='https://images.unsplash.com/photo-1469854523086-cc02fe5d8800?auto=format&fit=crop&w=600&h=500&q=80'),
            dict(title='Ryokan Hot Spring Bath', category='spa', is_featured=True, sort_order=7,
                 image_url='https://images.unsplash.com/photo-1506929562872-bb421503ef21?auto=format&fit=crop&w=600&h=600&q=80'),
            dict(title='Oasis Beachfront cabana Pool', category='pools', is_featured=False, sort_order=8,
                 image_url='https://images.unsplash.com/photo-1507525428034-b723cf961d3e?auto=format&fit=crop&w=600&h=500&q=80'),
            dict(title='Vespera Oasis (Dubai)', category='hotels', is_featured=True, sort_order=9,
                 image_url='https://images.unsplash.com/photo-1540555700478-4be289fbecef?auto=format&fit=crop&w=600&h=800&q=80'),
            dict(title='Oasis Presidential Bedroom', category='suites', is_featured=True, sort_order=10,
                 image_url='https://images.unsplash.com/photo-1590490360182-c33d57733427?auto=format&fit=crop&w=600&h=500&q=80'),
            dict(title='Vespera Sommelier Cellar Lounge', category='dining', is_featured=False, sort_order=11,
                 image_url='https://images.unsplash.com/photo-1510812431401-41d2bd2722f3?auto=format&fit=crop&w=600&h=600&q=80'),
            dict(title='Alpine Hot Stone Spa Room', category='spa', is_featured=False, sort_order=12,
                 image_url='https://images.unsplash.com/photo-1600334089648-b0d9d3028eb2?auto=format&fit=crop&w=600&h=700&q=80'),
            dict(title='Vespera Alpine (Zermatt)', category='hotels', is_featured=True, sort_order=13,
                 image_url='https://images.unsplash.com/photo-1486916856992-e4db22c8df33?auto=format&fit=crop&w=600&h=500&q=80'),
            dict(title='Alpine Summit Suite Bed', category='suites', is_featured=False, sort_order=14,
                 image_url='https://images.unsplash.com/photo-1505691938895-1758d7feb511?auto=format&fit=crop&w=600&h=800&q=80'),
            dict(title='Sunset Deck Lounge Cocktail', category='pools', is_featured=False, sort_order=15,
                 image_url='https://images.unsplash.com/photo-1562790351-d273a961e0e9?auto=format&fit=crop&w=600&h=500&q=80')
        ]
        for gd in gallery_data:
            g = GalleryImage(**gd)
            db.session.add(g)
        db.session.commit()

    # ── Services ──────────────────────────────────────────
    if not Service.query.first():
        print("Seeding services...")
        services_data = [
            dict(name='Concierge & Butler', description='24/7 Personal service accommodating dining, apparel preparation, and local itineraries.', icon='bi-person-check', price=None, category='concierge', sort_order=1),
            dict(name='Thermal Spa Retreat', description='Access to mineral mud wraps, thermal chamber circuits, and volcanic stone massage therapy.', icon='bi-flower1', price=150.0, category='spa', sort_order=2),
            dict(name='Michelin Fine Dining', description='Private dining rooms or main hall access featuring seasonal multi-course tastings from award-winning master chefs.', icon='bi-cup-hot', price=200.0, category='dining', sort_order=3),
            dict(name='Private Chauffeur', description='Bespoke luxury sedan airport pick-ups and full-day regional charters in high-end luxury vehicles.', icon='bi-car-front', price=250.0, category='transport', sort_order=4),
            dict(name='Private Events & Galas', description='Historic dining rooms and outdoor cliffside terraces configured for premium weddings, corporate conferences, and celebrations.', icon='bi-stars', price=1500.0, category='general', sort_order=5),
            dict(name='Infinity Pools & Beach Cabana', description='Reserve oceanside cabana retreats complete with custom refreshments, chilled fruit, and dedicated butler attendance.', icon='bi-water', price=100.0, category='general', sort_order=6),
            dict(name='Fitness & Wellness Training', description='High-end gym equipment access, daily personal strength trainers, and morning sunrise yoga classes.', icon='bi-dumbbell', price=75.0, category='general', sort_order=7),
            dict(name='Business Workspace', description='Sound-insulated conference meeting areas, raw silk furnishings, and fiber connectivity for business travelers.', icon='bi-wifi', price=None, category='concierge', sort_order=8)
        ]
        for sd in services_data:
            s = Service(**sd)
            db.session.add(s)
        db.session.commit()

    # ── Offers ────────────────────────────────────────────
    if not Offer.query.first():
        print("Seeding offers...")
        offers_data = [
            dict(title='Grand Romance Ritual', description='Includes double junior suite nights, chilled champagne upon landing, private couples massage, and a candlelit terrace dinner.', discount_percent=15.0, valid_from=date(2026, 1, 1), valid_until=date(2026, 12, 31), promo_code='ROMANCE15', image_url='https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=800&h=600&q=80'),
            dict(title='The Sanctuary Escape', description='Recharge with daily private yoga, unlimited thermal suite therapy, customized dietary planning, and specialized facial hydration sessions.', discount_percent=20.0, valid_from=date(2026, 1, 1), valid_until=date(2026, 12, 31), promo_code='WELLNESS20', image_url='https://images.unsplash.com/photo-1506126613408-eca07ce68773?auto=format&fit=crop&w=800&h=600&q=80'),
            dict(title='Michelin Culinary Sojourn', description='Indulge in a 7-course tasting menu with select vineyard pairings, private sommelier instruction, and an exclusive kitchen tour with our Executive Chef.', discount_percent=10.0, valid_from=date(2026, 1, 1), valid_until=date(2026, 12, 31), promo_code='GOURMET10', image_url='https://images.unsplash.com/photo-1504674900247-0877df9cc836?auto=format&fit=crop&w=800&h=600&q=80'),
            dict(title='Skylines & Chauffeurs', description='Designed for luxury business stays. Includes Rolls Royce airport transfer, priority meeting room access, and private penthouse views.', discount_percent=25.0, valid_from=date(2026, 1, 1), valid_until=date(2026, 12, 31), promo_code='EXECUTIVE25', image_url='https://images.unsplash.com/photo-1540962351504-03099e0a754b?auto=format&fit=crop&w=800&h=600&q=80')
        ]
        for od in offers_data:
            o = Offer(**od)
            db.session.add(o)
        db.session.commit()

    # ── Amenities ─────────────────────────────────────────
    if not Amenity.query.first():
        print("Seeding amenities...")
        amenities_data = [
            dict(name='Super Fast WiFi', description='High-speed gigabit fiber internet access throughout the entire resort grounds.', icon='bi-wifi', category='tech'),
            dict(name='King Size Bed', description='Ultra-luxurious premium mattress with custom goose feather down pillows and Egyptian cotton sheets.', icon='bi-suit-heart', category='room'),
            dict(name='In-Room Mini Bar', description='Fully stocked with premium spirits, select vintage wines, champagne, and imported waters.', icon='bi-cup-straw', category='room'),
            dict(name='Rooftop Lounge Access', description='Exclusive access to penthouse levels, sunrise viewing decks, and sunset cocktail hours.', icon='bi-sunrise', category='general'),
            dict(name='Marble Bathroom', description='Exquisite Carrara marble finishes with walk-in rainforest shower, deep soaking tub, and heated floors.', icon='bi-water', category='room'),
            dict(name='24/7 Butler Service', description='Dedicated personal butler on call at any hour to fulfill any request.', icon='bi-person-check', category='concierge'),
            dict(name='Private Terrace Pool', description='Exclusive infinity plunge pool directly connected to your room terrace overlooking local landscapes.', icon='bi-water', category='wellness'),
            dict(name='Valet Parking', description='Complimentary white-glove valet parking and private luxury shuttle transit services.', icon='bi-car-front', category='general'),
            dict(name='Espresso Machine', description='Bespoke Italian espresso machine with a curated selection of single-origin pods replenished daily.', icon='bi-cup-hot', category='dining'),
            dict(name='Smart Climate Control', description='Individually regulated smart climate controls with advanced air purification filters.', icon='bi-thermometer-half', category='room'),
            dict(name='Premium Gymnasium', description='Unlimited access to high-end weights, cardio machinery, carbon saunas, and steam rooms.', icon='bi-dumbbell', category='wellness'),
            dict(name='Flat Screen Smart TV', description='65-inch ultra-high-definition television with integrated premium channels and casting features.', icon='bi-tv', category='tech')
        ]
        for ad in amenities_data:
            a = Amenity(**ad)
            db.session.add(a)
        db.session.commit()

    # ── Reviews ───────────────────────────────────────────
    if not Review.query.first():
        print("Seeding reviews...")
        demo_user = User.query.filter_by(email='user@hotel.com').first()
        all_hotels = Hotel.query.all()
        comments = [
            'An absolute masterpiece of luxury and hospitality! The staff went above and beyond.',
            'Unbeatable sunset views from our private infinity pool. Truly romantic.',
            'Stunning alpine atmosphere and fantastic ski-in/ski-out access. The spa was magical.',
            'The ultimate standard in modern desert grandeur. Impeccable chauffeur service.',
            'A serene sanctuary. The Gion district and kaiseki dining were outstanding.',
            'Elegant high-rise with breathtaking views of Central Park. Fantastic concierge team.'
        ]
        if demo_user and all_hotels:
            for idx, hotel in enumerate(all_hotels):
                r = Review(
                    user_id=demo_user.id,
                    hotel_id=hotel.id,
                    rating=5 if idx % 2 == 0 else 4,
                    comment=comments[idx % len(comments)]
                )
                db.session.add(r)
            db.session.commit()

    # ── Blog Posts ──────────────────────────────────────────
    if not BlogPost.query.first():
        print("Seeding blog posts...")
        posts_data = [
            dict(
                title='The Art of Slow Travel: Why Luxury Is About Time, Not Money',
                slug='the-art-of-slow-travel-why-luxury-is-about-time-not-money',
                excerpt='In a world that celebrates speed, the most discerning travellers are rediscovering the profound pleasure of lingering — of genuinely inhabiting a destination rather than merely passing through it.',
                content='<p>In a world that celebrates speed, the most discerning travellers are rediscovering the profound pleasure of lingering — of genuinely inhabiting a destination rather than merely passing through it. True luxury is not measured in thread counts or Michelin stars; it is measured in moments of unhurried presence.</p><p>When we rush through our journeys, ticking off sights like items on a checklist, we reduce travel to a series of transactions. Slow travel, by contrast, invites us to build a relationship with a place. It means spending mornings sitting at the same cafe until the staff recognizes you, wandering down side alleys with no destination in mind, and allowing the local rhythm to dictate your day.</p>',
                image_url='https://images.unsplash.com/photo-1488646953014-85cb44e25828?w=1200&h=600&fit=crop&q=85',
                category='Travel Philosophy',
                author='Alexandra Whitmore',
                is_featured=True,
                is_published=True
            ),
            dict(
                title='Santorini Secrets: Beyond the Instagram Postcard',
                slug='santorini-secrets-beyond-the-instagram-postcard',
                excerpt='The island of Santorini has been photographed a billion times, yet it still harbours hidden coves, wine cellars, and authentic villages known only to the initiated...',
                content='<p>The island of Santorini has been photographed a billion times, yet it still harbours hidden coves, wine cellars, and authentic villages known only to the initiated.</p><p>While tourists pack the narrow paths of Oia at sunset, those in the know head to the medieval village of Pyrgos, where quiet alleyways and panoramic island views offer a serene sanctuary. Santorini is also home to some of the oldest vineyards in Europe, with Assyrtiko grapes grown in unique basket-shaped vines close to the volcanic soil. Discovering these boutique estates is the true secret of the island.</p>',
                image_url='https://images.unsplash.com/photo-1570077188670-e3a8d69ac5ff?w=600&h=400&fit=crop&q=80',
                category='Destinations',
                author='Marcus Sterling',
                is_featured=False,
                is_published=True
            ),
            dict(
                title='Why Kyoto\'s Ryokans Are the Future of Luxury',
                slug='why-kyoto-ryokans-are-the-future-of-luxury',
                excerpt='The traditional Japanese inn has mastered something Western luxury hotels have long sought: the art of making guests feel they have arrived home.',
                content='<p>The traditional Japanese inn has mastered something Western luxury hotels have long sought: the art of making guests feel they have arrived home — even a thousand miles from it.</p><p>In a Kyoto ryokan, every element is designed to cultivate peace. From the sliding shoji screens and tatami flooring to the private hot-spring onsens and meticulously served kaiseki meals, a ryokan is more than lodging; it is a ritual of restoration and respect.</p>',
                image_url='https://images.unsplash.com/photo-1492571350019-22de08371fd3?w=600&h=400&fit=crop&q=80',
                category='Hotel Reviews',
                author='Aiko Tanaka',
                is_featured=False,
                is_published=True
            )
        ]
        for pd in posts_data:
            post = BlogPost(**pd)
            db.session.add(post)
        db.session.commit()

    print("\n" + "="*50)
    print("Database setup complete!")
    print("="*50)
    print("Admin login:   admin@hotel.com  / admin123")
    print("Demo user:     user@hotel.com   / user123")
    print("="*50)
