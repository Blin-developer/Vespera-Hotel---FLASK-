from app.extensions import db
from datetime import datetime

class Amenity(db.Model):
    __tablename__ = 'amenities'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=True)
    icon = db.Column(db.String(100), nullable=True, default='bi-check-circle')  # Bootstrap icon class
    category = db.Column(db.String(50), default='general')  # general, room, wellness, dining, tech
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Amenity {self.name}>"
