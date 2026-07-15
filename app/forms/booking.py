from flask_wtf import FlaskForm
from wtforms import StringField, IntegerField, DateField, SelectField, TextAreaField, SubmitField, FloatField
from wtforms.validators import DataRequired, NumberRange, Optional

class RoomSearchForm(FlaskForm):
    query = StringField('Hotel or City', validators=[Optional()])
    check_in = DateField('Check-In Date', validators=[DataRequired()])
    check_out = DateField('Check-Out Date', validators=[DataRequired()])
    guests = IntegerField('Guests', default=1, validators=[DataRequired(), NumberRange(min=1, max=20)])
    submit = SubmitField('Search')

class BookingForm(FlaskForm):
    check_in = DateField('Check-In Date', validators=[DataRequired()])
    check_out = DateField('Check-Out Date', validators=[DataRequired()])
    guests = IntegerField('Number of Guests', default=1, validators=[DataRequired(), NumberRange(min=1)])
    submit = SubmitField('Reserve Now')

class PaymentForm(FlaskForm):
    payment_method = SelectField('Payment Method',
        choices=[('Credit Card', 'Credit Card'), ('PayPal', 'PayPal'), ('Cash Payment', 'Cash Payment')],
        validators=[DataRequired()])
    # Credit card fields (optional depending on payment_method)
    card_number = StringField('Card Number', validators=[Optional()])
    card_name = StringField('Cardholder Name', validators=[Optional()])
    card_expiry = StringField('Expiry (MM/YY)', validators=[Optional()])
    card_cvv = StringField('CVV', validators=[Optional()])
    # PayPal
    paypal_email = StringField('PayPal Email', validators=[Optional()])
    submit = SubmitField('Confirm & Pay')

class ReviewForm(FlaskForm):
    rating = SelectField('Rating', choices=[('5','★★★★★'),('4','★★★★'),('3','★★★'),('2','★★'),('1','★')], validators=[DataRequired()])
    comment = TextAreaField('Your Review', validators=[DataRequired()])
    submit = SubmitField('Submit Review')

class ContactForm(FlaskForm):
    name = StringField('Full Name', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired()])
    subject = StringField('Subject', validators=[DataRequired()])
    message = TextAreaField('Message', validators=[DataRequired()])
    submit = SubmitField('Send Message')
