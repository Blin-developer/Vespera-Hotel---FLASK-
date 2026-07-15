from app.extensions import db
from datetime import datetime

class Service(db.Model):
    __tablename__ = 'services'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)
    icon = db.Column(db.String(100), nullable=True, default='bi-stars')  # Bootstrap icon class
    image_url = db.Column(db.String(500), nullable=True)
    price = db.Column(db.Float, nullable=True)  # None = complimentary
    category = db.Column(db.String(50), default='general')  # general, spa, dining, transport, concierge
    is_active = db.Column(db.Boolean, default=True)
    sort_order = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Service {self.name}>"
