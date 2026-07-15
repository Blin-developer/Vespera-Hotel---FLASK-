from app.extensions import db

class RoomType(db.Model):
    __tablename__ = 'room_types'
    id = db.Column(db.Integer, primary_key=True)
    hotel_id = db.Column(db.Integer, db.ForeignKey('hotels.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    capacity = db.Column(db.Integer, default=2)
    price_per_night = db.Column(db.Float, nullable=False)
    tax_rate = db.Column(db.Float, default=0.15)       # default 15% tax
    service_fee = db.Column(db.Float, default=20.0)    # flat 20.00 service fee
    amenities = db.Column(db.String(512), nullable=True) # comma separated values
    image_url = db.Column(db.String(255), nullable=True, default='room_default.jpg')

    # Relationships
    rooms = db.relationship('Room', backref='room_type', lazy=True, cascade='all, delete-orphan')

    def __repr__(self):
        return f"<RoomType {self.name} under Hotel ID {self.hotel_id}>"

class Room(db.Model):
    __tablename__ = 'rooms'
    id = db.Column(db.Integer, primary_key=True)
    room_type_id = db.Column(db.Integer, db.ForeignKey('room_types.id'), nullable=False)
    room_number = db.Column(db.String(50), nullable=False)
    status = db.Column(db.String(50), default='Available') # Available, Occupied, Maintenance

    # Relationships
    reservations = db.relationship('Reservation', backref='room', lazy=True)

    def __repr__(self):
        return f"<Room {self.room_number} - Status: {self.status}>"
