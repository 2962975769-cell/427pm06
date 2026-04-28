from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from flask_mail import Mail
from config import config

db = SQLAlchemy()
migrate = Migrate()
jwt = JWTManager()
cors = CORS()
mail = Mail()

def create_app(config_name='default'):
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    cors.init_app(app, supports_credentials=True)
    mail.init_app(app)
    
    from app.routes.auth import auth_bp
    from app.routes.pets import pets_bp
    from app.routes.adoption import adoption_bp
    from app.routes.admin import admin_bp
    from app.routes.community import community_bp
    from app.routes.donation import donation_bp
    from app.routes.notification import notification_bp
    
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(pets_bp, url_prefix='/api/pets')
    app.register_blueprint(adoption_bp, url_prefix='/api/adoption')
    app.register_blueprint(admin_bp, url_prefix='/api/admin')
    app.register_blueprint(community_bp, url_prefix='/api/community')
    app.register_blueprint(donation_bp, url_prefix='/api/donation')
    app.register_blueprint(notification_bp, url_prefix='/api/notification')
    
    @app.route('/')
    def index():
        return {'message': 'Pet Adoption API is running'}
    
    @app.errorhandler(404)
    def not_found_error(error):
        return {'error': 'Not found'}, 404
    
    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return {'error': 'Internal server error'}, 500
    
    return app

from app import models
