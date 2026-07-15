import os
from flask import Flask, render_template, session, request, redirect, url_for
from app.config import Config
from app.extensions import db, login_manager, mail, csrf
from app.models.user import User
from app.models.notification import Notification

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    # Initialize Extensions
    db.init_app(app)
    login_manager.init_app(app)
    mail.init_app(app)
    csrf.init_app(app)
    
    # Create upload directory if it doesn't exist
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    # Context Processor for General Helpers
    @app.context_processor
    def utility_processor():
        def translate(key, **kwargs):
            # Pass-through for template keys
            return key
            
        def get_unread_notifications_count():
            from flask_login import current_user
            if current_user.is_authenticated:
                return Notification.query.filter_by(user_id=current_user.id, is_read=False).count()
            return 0
            
        return dict(
            t=translate,
            current_lang='en',
            unread_notifications_count=get_unread_notifications_count()
        )


    # Register Blueprints
    from app.routes.auth import auth_bp
    from app.routes.main import main_bp
    from app.routes.booking import booking_bp
    from app.routes.admin import admin_bp
    
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(main_bp, url_prefix='/')
    app.register_blueprint(booking_bp, url_prefix='/booking')
    app.register_blueprint(admin_bp, url_prefix='/admin')
    
    # Error Handlers
    @app.errorhandler(404)
    def page_not_found(e):
        return render_template('errors/404.html'), 404

    @app.errorhandler(500)
    def internal_server_error(e):
        db.session.rollback()
        return render_template('errors/500.html'), 500
        
    return app
