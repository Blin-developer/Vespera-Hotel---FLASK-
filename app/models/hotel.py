from app.extensions import db

class Hotel(db.Model):
    __tablename__ = 'hotels'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)
    address = db.Column(db.String(255), nullable=False)
    city = db.Column(db.String(100), nullable=False)
    country = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(50), nullable=True)
    email = db.Column(db.String(100), nullable=True)
    rating = db.Column(db.Float, default=5.0)
    image_url = db.Column(db.String(255), nullable=True, default='hotel_default.jpg')

    # Relationships
    room_types = db.relationship('RoomType', backref='hotel', lazy=True, cascade='all, delete-orphan')
    reviews = db.relationship('Review', backref='hotel', lazy=True, cascade='all, delete-orphan')

    def __repr__(self):
        return f"<Hotel {self.name}>"
