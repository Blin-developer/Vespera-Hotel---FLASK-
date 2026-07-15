from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import (StringField, TextAreaField, FloatField, IntegerField,
                     SelectField, SubmitField, BooleanField, DateField, PasswordField)
from wtforms.validators import DataRequired, Optional, NumberRange, Email, Length

class HotelForm(FlaskForm):
    name = StringField('Hotel Name', validators=[DataRequired()])
    description = TextAreaField('Description', validators=[DataRequired()])
    address = StringField('Address', validators=[DataRequired()])
    city = StringField('City', validators=[DataRequired()])
    country = StringField('Country', validators=[DataRequired()])
    phone = StringField('Phone', validators=[Optional()])
    email = StringField('Email', validators=[Optional()])
    rating = FloatField('Rating', default=5.0, validators=[NumberRange(min=1, max=5)])
    image = FileField('Hotel Image', validators=[FileAllowed(['jpg','jpeg','png','gif','webp'])])
    submit = SubmitField('Save Hotel')

class RoomTypeForm(FlaskForm):
    hotel_id = SelectField('Hotel', coerce=int, validators=[DataRequired()])
    name = StringField('Room Type Name', validators=[DataRequired()])
    description = TextAreaField('Description', validators=[DataRequired()])
    capacity = IntegerField('Capacity (guests)', default=2, validators=[NumberRange(min=1)])
    price_per_night = FloatField('Price per Night ($)', validators=[DataRequired(), NumberRange(min=0)])
    tax_rate = FloatField('Tax Rate (e.g. 0.15 for 15%)', default=0.15)
    service_fee = FloatField('Service Fee ($)', default=20.0)
    amenities = StringField('Amenities (comma-separated)', validators=[Optional()])
    image = FileField('Room Image', validators=[FileAllowed(['jpg','jpeg','png','gif','webp'])])
    submit = SubmitField('Save Room Type')

class RoomForm(FlaskForm):
    room_type_id = SelectField('Room Type', coerce=int, validators=[DataRequired()])
    room_number = StringField('Room Number', validators=[DataRequired()])
    status = SelectField('Status', choices=[
        ('Available','Available'), ('Occupied','Occupied'), ('Maintenance','Maintenance')
    ])
    submit = SubmitField('Save Room')

class UserAdminForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=3, max=100)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    role_id = SelectField('Role', coerce=int, validators=[DataRequired()])
    is_active = BooleanField('Active')
    email_verified = BooleanField('Email Verified')
    new_password = PasswordField('New Password (leave blank to keep current)', validators=[Optional(), Length(min=6)])
    submit = SubmitField('Save User')

class BookingEditForm(FlaskForm):
    check_in_date = DateField('Check-in Date', format='%Y-%m-%d', validators=[DataRequired()])
    check_out_date = DateField('Check-out Date', format='%Y-%m-%d', validators=[DataRequired()])
    number_of_guests = IntegerField('Number of Guests', default=1, validators=[DataRequired(), NumberRange(min=1)])
    status = SelectField('Booking Status', choices=[
        ('Pending', 'Pending'), ('Confirmed', 'Confirmed'), ('Cancelled', 'Cancelled')
    ], validators=[DataRequired()])
    notes = TextAreaField('Admin Notes', validators=[Optional()])
    submit = SubmitField('Save Changes')

class GalleryImageForm(FlaskForm):
    title = StringField('Title', validators=[DataRequired()])
    image = FileField('Gallery Image', validators=[FileAllowed(['jpg','jpeg','png','gif','webp'])])
    category = SelectField('Category', choices=[
        ('hotels', 'Hotels'), ('suites', 'Suites'), ('spa', 'Spa & Wellness'),
        ('dining', 'Fine Dining'), ('pools', 'Infinity Pools')
    ], validators=[DataRequired()])
    description = TextAreaField('Description', validators=[Optional()])
    is_featured = BooleanField('Featured (Show on Home)')
    sort_order = IntegerField('Sort Order', default=0)
    submit = SubmitField('Save Image')

class ServiceForm(FlaskForm):
    name = StringField('Service Name', validators=[DataRequired()])
    description = TextAreaField('Description', validators=[DataRequired()])
    icon = StringField('Bootstrap Icon (e.g. bi-cup-hot)', default='bi-stars', validators=[Optional()])
    image = FileField('Service Image', validators=[FileAllowed(['jpg','jpeg','png','gif','webp'])])
    price = FloatField('Price ($) (Leave blank if complimentary)', validators=[Optional(), NumberRange(min=0)])
    category = SelectField('Category', choices=[
        ('general', 'General'), ('spa', 'Spa'), ('dining', 'Dining'),
        ('transport', 'Transport'), ('concierge', 'Concierge')
    ], validators=[DataRequired()])
    is_active = BooleanField('Active', default=True)
    sort_order = IntegerField('Sort Order', default=0)
    submit = SubmitField('Save Service')

class OfferForm(FlaskForm):
    title = StringField('Offer Title', validators=[DataRequired()])
    description = TextAreaField('Description', validators=[DataRequired()])
    image = FileField('Offer Image', validators=[FileAllowed(['jpg','jpeg','png','gif','webp'])])
    discount_percent = FloatField('Discount (%)', validators=[Optional(), NumberRange(min=0, max=100)])
    valid_from = DateField('Valid From', format='%Y-%m-%d', validators=[Optional()])
    valid_until = DateField('Valid Until', format='%Y-%m-%d', validators=[Optional()])
    promo_code = StringField('Promo Code', validators=[Optional()])
    is_active = BooleanField('Active', default=True)
    submit = SubmitField('Save Offer')

class AmenityForm(FlaskForm):
    name = StringField('Amenity Name', validators=[DataRequired()])
    description = TextAreaField('Description', validators=[Optional()])
    icon = StringField('Bootstrap Icon (e.g. bi-wifi)', default='bi-check-circle', validators=[Optional()])
    category = SelectField('Category', choices=[
        ('general', 'General'), ('room', 'In-Room'), ('wellness', 'Wellness'),
        ('dining', 'Dining'), ('tech', 'Technology')
    ], validators=[DataRequired()])
    is_active = BooleanField('Active', default=True)
    submit = SubmitField('Save Amenity')

class ReviewAdminForm(FlaskForm):
    hotel_id = SelectField('Hotel', coerce=int, validators=[DataRequired()])
    user_id = SelectField('Guest (User)', coerce=int, validators=[DataRequired()])
    rating = SelectField('Rating', choices=[
        ('5', '★★★★★ (5)'), ('4', '★★★★ (4)'), ('3', '★★★ (3)'),
        ('2', '★★ (2)'), ('1', '★ (1)')
    ], validators=[DataRequired()])
    comment = TextAreaField('Review Comment', validators=[DataRequired()])
    submit = SubmitField('Save Review')

class BlogPostForm(FlaskForm):
    title = StringField('Post Title', validators=[DataRequired()])
    slug = StringField('URL Slug (auto-generated if blank)', validators=[Optional()])
    excerpt = TextAreaField('Excerpt (short summary)', validators=[DataRequired()])
    content = TextAreaField('Full Content (HTML allowed)', validators=[DataRequired()])
    image = FileField('Cover Image', validators=[FileAllowed(['jpg','jpeg','png','gif','webp'])])
    image_url = StringField('Or Image URL (external)', validators=[Optional()])
    category = SelectField('Category', choices=[
        ('Travel Philosophy', 'Travel Philosophy'), ('Destinations', 'Destinations'),
        ('Hotel Reviews', 'Hotel Reviews'), ('Travel Guides', 'Travel Guides'),
        ('Industry', 'Industry'), ('Dining', 'Dining'), ('Travel Tips', 'Travel Tips')
    ], validators=[DataRequired()])
    author = StringField('Author Name', default='Vespera Editorial', validators=[DataRequired()])
    is_featured = BooleanField('Featured Post')
    is_published = BooleanField('Published', default=True)
    submit = SubmitField('Save Post')

class ContactReplyForm(FlaskForm):
    reply_message = TextAreaField('Reply Message', validators=[DataRequired()])
    submit = SubmitField('Send Reply')
