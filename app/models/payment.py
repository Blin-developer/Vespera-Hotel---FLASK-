from app.extensions import db
from datetime import datetime

class Payment(db.Model):
    __tablename__ = 'payments'
    id = db.Column(db.Integer, primary_key=True)
    reservation_id = db.Column(db.Integer, db.ForeignKey('reservations.id'), nullable=False)
    payment_method = db.Column(db.String(50), nullable=False) # Credit Card, PayPal, Cash Payment
    amount = db.Column(db.Float, nullable=False)
    payment_status = db.Column(db.String(50), default='Pending') # Pending, Completed, Refunded
    transaction_id = db.Column(db.String(100), unique=True, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Payment {self.id} for Reservation ID {self.reservation_id} - Status: {self.payment_status}>"
