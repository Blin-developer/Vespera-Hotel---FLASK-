from app.extensions import db
from datetime import datetime

class Reservation(db.Model):
    __tablename__ = 'reservations'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    room_id = db.Column(db.Integer, db.ForeignKey('rooms.id'), nullable=False)
    check_in_date = db.Column(db.Date, nullable=False)
    check_out_date = db.Column(db.Date, nullable=False)
    number_of_guests = db.Column(db.Integer, default=1)
    total_nights = db.Column(db.Integer, nullable=False)
    room_price = db.Column(db.Float, nullable=False) # price per night at time of booking
    tax_amount = db.Column(db.Float, nullable=False) # total tax amount
    service_fee = db.Column(db.Float, nullable=False) # service fee
    total_price = db.Column(db.Float, nullable=False) # total reservation cost
    status = db.Column(db.String(50), default='Pending') # Pending, Confirmed, Cancelled
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    payment = db.relationship('Payment', backref='reservation', uselist=False, lazy=True, cascade='all, delete-orphan')

    def __repr__(self):
        return f"<Reservation {self.id} for User ID {self.user_id} in Room ID {self.room_id}>"
