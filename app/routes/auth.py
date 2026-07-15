import os
import uuid
from datetime import date
from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.utils import secure_filename
from app.extensions import db
from app.models.user import User, Role
from app.models.notification import Notification
from app.forms.auth import LoginForm, RegistrationForm, ForgotPasswordForm, ResetPasswordForm, EditProfileForm, ChangePasswordForm
from app.utils.security import generate_token, confirm_token
from app.services.email_service import send_verification_email, send_password_reset_email, send_welcome_email

auth_bp = Blueprint('auth', __name__)

def allowed_file(filename, app):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

def save_profile_picture(file_storage, app):
    ext = file_storage.filename.rsplit('.', 1)[1].lower()
    filename = f"profile_{uuid.uuid4().hex}.{ext}"
    upload_path = os.path.join(app.config['UPLOAD_FOLDER'], 'profiles')
    os.makedirs(upload_path, exist_ok=True)
    file_storage.save(os.path.join(upload_path, filename))
    return filename

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.home'))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and user.check_password(form.password.data):
            if not user.is_active:
                flash('Your account has been deactivated. Please contact support.', 'danger')
                return redirect(url_for('auth.login'))
            login_user(user, remember=form.remember_me.data)
            
            # Show a reminder warning if their email is not verified yet
            if not user.email_verified:
                flash('Welcome! Please note that your email is not verified yet. Check your inbox to verify.', 'warning')
            else:
                flash(f'Welcome back, {user.username}!', 'success')
                
            next_page = request.args.get('next')
            return redirect(next_page or url_for('main.home'))
        flash('Invalid email or password.', 'danger')
    return render_template('auth/login.html', form=form)

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.home'))
    form = RegistrationForm()
    if form.validate_on_submit():
        user_role = Role.query.filter_by(name='User').first()
        token = generate_token(form.email.data, salt='email-verify')
        user = User(
            username=form.username.data,
            email=form.email.data,
            role_id=user_role.id,
            verification_token=token,
            email_verified=False
        )
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        
        # Welcome notification
        notif = Notification(user_id=user.id, message=f'Welcome to Luxury Hotels, {user.username}! Please verify your email to unlock all features.')
        db.session.add(notif)
        db.session.commit()
        
        # Send verification and welcome emails
        verify_url = url_for('auth.verify_email', token=token, _external=True)
        send_verification_email(user, verify_url)
        send_welcome_email(user)
        
        flash('Account created successfully! A verification link has been sent to your email.', 'success')
        return redirect(url_for('auth.login'))
    return render_template('auth/register.html', form=form)

@auth_bp.route('/verify-email/<token>')
def verify_email(token):
    email = confirm_token(token, salt='email-verify', expiration=3600)
    if not email:
        flash('The verification link is invalid or has expired.', 'danger')
        return redirect(url_for('auth.login'))
    
    user = User.query.filter_by(email=email).first()
    if not user:
        flash('User not found.', 'danger')
        return redirect(url_for('auth.login'))
        
    if user.email_verified:
        flash('Your email is already verified.', 'info')
    else:
        user.email_verified = True
        user.verification_token = None
        
        # Notification
        notif = Notification(user_id=user.id, message='Your email has been successfully verified.')
        db.session.add(notif)
        db.session.commit()
        
        flash('Your email address has been verified successfully!', 'success')
        
    if current_user.is_authenticated:
        return redirect(url_for('auth.profile'))
    return redirect(url_for('auth.login'))

@auth_bp.route('/resend-verification')
@login_required
def resend_verification():
    if current_user.email_verified:
        flash('Your email is already verified.', 'info')
        return redirect(url_for('auth.profile'))
    
    token = generate_token(current_user.email, salt='email-verify')
    current_user.verification_token = token
    db.session.commit()
    
    verify_url = url_for('auth.verify_email', token=token, _external=True)
    send_verification_email(current_user, verify_url)
    
    flash('A new verification email has been sent.', 'success')
    return redirect(url_for('auth.profile'))

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('main.home'))

@auth_bp.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    form = ForgotPasswordForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user:
            token = generate_token(user.email, salt='password-reset')
            user.reset_token = token
            db.session.commit()
            
            reset_url = url_for('auth.reset_password', token=token, _external=True)
            send_password_reset_email(user, reset_url)
            
            flash('If that email exists, a password reset link has been sent.', 'info')
        else:
            flash('If that email exists, a password reset link has been sent.', 'info')
    return render_template('auth/forgot_password.html', form=form)

@auth_bp.route('/reset-password/<token>', methods=['GET', 'POST'])
def reset_password(token):
    email = confirm_token(token, salt='password-reset', expiration=1800)
    if not email:
        flash('Invalid or expired reset link.', 'danger')
        return redirect(url_for('auth.forgot_password'))
        
    user = User.query.filter_by(email=email).first()
    if not user:
        flash('User not found.', 'danger')
        return redirect(url_for('auth.forgot_password'))
        
    form = ResetPasswordForm()
    if form.validate_on_submit():
        user.set_password(form.password.data)
        user.reset_token = None
        db.session.commit()
        flash('Your password has been reset. Please log in.', 'success')
        return redirect(url_for('auth.login'))
    return render_template('auth/reset_password.html', form=form, token=token)

@auth_bp.route('/profile')
@login_required
def profile():
    reservations = current_user.reservations
    
    # Calculate statistics
    total_bookings = len(reservations)
    total_spent = sum(res.total_price for res in reservations if res.status == 'Confirmed')
    upcoming_stays = sum(1 for res in reservations if res.status == 'Confirmed' and res.check_in_date >= date.today())
    
    stats = {
        'total_bookings': total_bookings,
        'total_spent': total_spent,
        'upcoming_stays': upcoming_stays
    }
    
    # Get payments for this user's reservations
    payments = [res.payment for res in reservations if res.payment]
    # Sort payments by payment date descending
    payments.sort(key=lambda p: p.created_at or date.min, reverse=True)
    
    return render_template('auth/profile.html', reservations=reservations, stats=stats, payments=payments)

@auth_bp.route('/edit-profile', methods=['GET', 'POST'])
@login_required
def edit_profile():
    form = EditProfileForm(obj=current_user)
    if form.validate_on_submit():
        # Check uniqueness if changed
        if form.username.data != current_user.username:
            existing = User.query.filter_by(username=form.username.data).first()
            if existing:
                flash('Username already taken.', 'danger')
                return render_template('auth/edit_profile.html', form=form)
        if form.email.data != current_user.email:
            existing = User.query.filter_by(email=form.email.data).first()
            if existing:
                flash('Email already registered.', 'danger')
                return render_template('auth/edit_profile.html', form=form)
        current_user.username = form.username.data
        current_user.email = form.email.data
        if form.profile_picture.data and hasattr(form.profile_picture.data, 'filename') and form.profile_picture.data.filename:
            if allowed_file(form.profile_picture.data.filename, current_app):
                filename = save_profile_picture(form.profile_picture.data, current_app)
                current_user.profile_picture = filename
        db.session.commit()
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('auth.profile'))
    return render_template('auth/edit_profile.html', form=form)

@auth_bp.route('/change-password', methods=['GET', 'POST'])
@login_required
def change_password():
    form = ChangePasswordForm()
    if form.validate_on_submit():
        if not current_user.check_password(form.current_password.data):
            flash('Current password is incorrect.', 'danger')
            return render_template('auth/change_password.html', form=form)
        current_user.set_password(form.new_password.data)
        db.session.commit()
        flash('Password changed successfully!', 'success')
        return redirect(url_for('auth.profile'))
    return render_template('auth/change_password.html', form=form)

@auth_bp.route('/notifications')
@login_required
def notifications():
    notifs = Notification.query.filter_by(user_id=current_user.id).order_by(Notification.created_at.desc()).all()
    # Mark all as read
    for n in notifs:
        n.is_read = True
    db.session.commit()
    return render_template('auth/notifications.html', notifications=notifs)
