from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import (
    create_access_token,
    create_refresh_token,
    jwt_required,
    get_jwt_identity,
    get_jwt
)
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import re
import phonenumbers
from email_validator import validate_email, EmailNotValidError

from app import db
from app.models import User, UserProfile, ThirdPartyLogin

auth_bp = Blueprint('auth', __name__)

def validate_phone(phone):
    try:
        parsed = phonenumbers.parse(phone, 'CN')
        return phonenumbers.is_valid_number(parsed)
    except phonenumbers.NumberParseException:
        return False
    except Exception:
        return False

def validate_password(password):
    if len(password) < 8:
        return False
    if not re.search(r'[A-Z]', password):
        return False
    if not re.search(r'[a-z]', password):
        return False
    if not re.search(r'[0-9]', password):
        return False
    return True

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    
    email = data.get('email')
    phone = data.get('phone')
    password = data.get('password')
    username = data.get('username')
    
    if not username:
        return jsonify({'error': 'Username is required'}), 400
    
    if not password:
        return jsonify({'error': 'Password is required'}), 400
    
    if not email and not phone:
        return jsonify({'error': 'Email or phone is required'}), 400
    
    if not validate_password(password):
        return jsonify({'error': 'Password must be at least 8 characters with uppercase, lowercase, and number'}), 400
    
    existing_user = User.query.filter_by(username=username).first()
    if existing_user:
        return jsonify({'error': 'Username already exists'}), 400
    
    if email:
        try:
            valid = validate_email(email)
            email = valid.email
        except EmailNotValidError:
            return jsonify({'error': 'Invalid email format'}), 400
        
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            return jsonify({'error': 'Email already registered'}), 400
    
    if phone:
        if not validate_phone(phone):
            return jsonify({'error': 'Invalid phone number'}), 400
        
        existing_user = User.query.filter_by(phone=phone).first()
        if existing_user:
            return jsonify({'error': 'Phone number already registered'}), 400
    
    user = User(
        email=email,
        phone=phone,
        username=username
    )
    user.set_password(password)
    
    try:
        db.session.add(user)
        db.session.flush()
        
        profile = UserProfile(user_id=user.id)
        db.session.add(profile)
        
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Registration failed, please try again'}), 500
    
    access_token = create_access_token(identity=user.id)
    refresh_token = create_refresh_token(identity=user.id)
    
    return jsonify({
        'message': 'Registration successful',
        'user': user.to_dict(),
        'access_token': access_token,
        'refresh_token': refresh_token
    }), 201

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    
    identifier = data.get('identifier')
    password = data.get('password')
    
    if not identifier or not password:
        return jsonify({'error': 'Identifier and password are required'}), 400
    
    user = None
    
    if '@' in identifier:
        try:
            valid = validate_email(identifier)
            user = User.query.filter_by(email=valid.email).first()
        except EmailNotValidError:
            pass
    else:
        user = User.query.filter_by(phone=identifier).first()
    
    if not user:
        user = User.query.filter_by(username=identifier).first()
    
    if not user or not user.check_password(password):
        return jsonify({'error': 'Invalid credentials'}), 401
    
    if not user.is_active:
        return jsonify({'error': 'Account is deactivated'}), 403
    
    access_token = create_access_token(identity=user.id)
    refresh_token = create_refresh_token(identity=user.id)
    
    return jsonify({
        'message': 'Login successful',
        'user': user.to_dict(),
        'profile': user.profile.to_dict() if user.profile else None,
        'access_token': access_token,
        'refresh_token': refresh_token
    }), 200

@auth_bp.route('/refresh', methods=['POST'])
@jwt_required(refresh=True)
def refresh():
    identity = get_jwt_identity()
    access_token = create_access_token(identity=identity)
    return jsonify({'access_token': access_token}), 200

@auth_bp.route('/logout', methods=['POST'])
@jwt_required()
def logout():
    return jsonify({'message': 'Logout successful'}), 200

@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def get_current_user():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    return jsonify({
        'user': user.to_dict(),
        'profile': user.profile.to_dict() if user.profile else None
    }), 200

@auth_bp.route('/me', methods=['PUT'])
@jwt_required()
def update_current_user():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    data = request.get_json()
    
    if 'username' in data:
        existing = User.query.filter(User.username == data['username'], User.id != user_id).first()
        if existing:
            return jsonify({'error': 'Username already exists'}), 400
        user.username = data['username']
    
    if 'email' in data:
        try:
            valid = validate_email(data['email'])
            existing = User.query.filter(User.email == valid.email, User.id != user_id).first()
            if existing:
                return jsonify({'error': 'Email already registered'}), 400
            user.email = valid.email
        except EmailNotValidError:
            return jsonify({'error': 'Invalid email format'}), 400
    
    if 'phone' in data:
        if not validate_phone(data['phone']):
            return jsonify({'error': 'Invalid phone number'}), 400
        existing = User.query.filter(User.phone == data['phone'], User.id != user_id).first()
        if existing:
            return jsonify({'error': 'Phone number already registered'}), 400
        user.phone = data['phone']
    
    db.session.commit()
    
    return jsonify({
        'message': 'User updated successfully',
        'user': user.to_dict()
    }), 200

@auth_bp.route('/change-password', methods=['POST'])
@jwt_required()
def change_password():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    data = request.get_json()
    old_password = data.get('old_password')
    new_password = data.get('new_password')
    
    if not old_password or not new_password:
        return jsonify({'error': 'Old password and new password are required'}), 400
    
    if not user.check_password(old_password):
        return jsonify({'error': 'Old password is incorrect'}), 401
    
    if not validate_password(new_password):
        return jsonify({'error': 'New password must be at least 8 characters with uppercase, lowercase, and number'}), 400
    
    user.set_password(new_password)
    db.session.commit()
    
    return jsonify({'message': 'Password changed successfully'}), 200

@auth_bp.route('/verification', methods=['POST'])
@jwt_required()
def submit_verification():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    data = request.get_json()
    
    if not user.profile:
        user.profile = UserProfile(user_id=user.id)
    
    profile = user.profile
    
    if 'real_name' in data:
        profile.real_name = data['real_name']
    
    if 'id_card_number' in data:
        existing = UserProfile.query.filter(
            UserProfile.id_card_number == data['id_card_number'],
            UserProfile.user_id != user_id
        ).first()
        if existing:
            return jsonify({'error': 'ID card number already verified'}), 400
        profile.id_card_number = data['id_card_number']
    
    if 'id_card_front' in data:
        profile.id_card_front = data['id_card_front']
    
    if 'id_card_back' in data:
        profile.id_card_back = data['id_card_back']
    
    if 'address' in data:
        profile.address = data['address']
    
    if 'latitude' in data:
        profile.latitude = data['latitude']
    
    if 'longitude' in data:
        profile.longitude = data['longitude']
    
    if 'bio' in data:
        profile.bio = data['bio']
    
    profile.verification_status = 'pending'
    profile.id_verified = False
    
    db.session.commit()
    
    return jsonify({
        'message': 'Verification submitted successfully',
        'profile': profile.to_dict()
    }), 200

@auth_bp.route('/verification', methods=['GET'])
@jwt_required()
def get_verification_status():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user or not user.profile:
        return jsonify({'error': 'User or profile not found'}), 404
    
    return jsonify({
        'verification_status': user.profile.verification_status,
        'id_verified': user.profile.id_verified,
        'verification_remark': user.profile.verification_remark
    }), 200

@auth_bp.route('/third-party-login', methods=['POST'])
def third_party_login():
    data = request.get_json()
    
    provider = data.get('provider')
    provider_user_id = data.get('provider_user_id')
    access_token = data.get('access_token')
    user_info = data.get('user_info', {})
    
    if not provider or not provider_user_id:
        return jsonify({'error': 'Provider and provider user ID are required'}), 400
    
    third_party = ThirdPartyLogin.query.filter_by(
        provider=provider,
        provider_user_id=provider_user_id
    ).first()
    
    if third_party:
        user = third_party.user
        
        if access_token:
            third_party.access_token = access_token
            db.session.commit()
        
        access_token_jwt = create_access_token(identity=user.id)
        refresh_token_jwt = create_refresh_token(identity=user.id)
        
        return jsonify({
            'message': 'Login successful',
            'user': user.to_dict(),
            'profile': user.profile.to_dict() if user.profile else None,
            'access_token': access_token_jwt,
            'refresh_token': refresh_token_jwt
        }), 200
    
    username = user_info.get('name', user_info.get('email', f'{provider}_{provider_user_id[:10]}'))
    email = user_info.get('email')
    
    if email:
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            third_party = ThirdPartyLogin(
                user_id=existing_user.id,
                provider=provider,
                provider_user_id=provider_user_id,
                access_token=access_token
            )
            db.session.add(third_party)
            db.session.commit()
            
            access_token_jwt = create_access_token(identity=existing_user.id)
            refresh_token_jwt = create_refresh_token(identity=existing_user.id)
            
            return jsonify({
                'message': 'Account linked successfully',
                'user': existing_user.to_dict(),
                'access_token': access_token_jwt,
                'refresh_token': refresh_token_jwt
            }), 200
    
    base_username = username
    counter = 1
    while User.query.filter_by(username=username).first():
        username = f'{base_username}_{counter}'
        counter += 1
    
    temp_password = generate_password_hash(f'temp_{provider}_{provider_user_id}')
    
    user = User(
        email=email,
        username=username,
        password_hash=temp_password
    )
    db.session.add(user)
    db.session.flush()
    
    third_party = ThirdPartyLogin(
        user_id=user.id,
        provider=provider,
        provider_user_id=provider_user_id,
        access_token=access_token
    )
    db.session.add(third_party)
    
    profile = UserProfile(user_id=user.id)
    if user_info.get('avatar') or user_info.get('picture'):
        profile.avatar = user_info.get('avatar') or user_info.get('picture')
    db.session.add(profile)
    
    db.session.commit()
    
    access_token_jwt = create_access_token(identity=user.id)
    refresh_token_jwt = create_refresh_token(identity=user.id)
    
    return jsonify({
        'message': 'Account created and linked successfully',
        'user': user.to_dict(),
        'profile': profile.to_dict(),
        'access_token': access_token_jwt,
        'refresh_token': refresh_token_jwt,
        'is_new_user': True
    }), 201

@auth_bp.route('/forgot-password', methods=['POST'])
def forgot_password():
    data = request.get_json()
    identifier = data.get('identifier')
    
    if not identifier:
        return jsonify({'error': 'Email or phone is required'}), 400
    
    user = None
    
    if '@' in identifier:
        try:
            valid = validate_email(identifier)
            user = User.query.filter_by(email=valid.email).first()
        except EmailNotValidError:
            pass
    else:
        user = User.query.filter_by(phone=identifier).first()
    
    if not user:
        return jsonify({'message': 'If the account exists, a reset code has been sent'}), 200
    
    reset_token = create_access_token(
        identity=user.id,
        expires_delta=timedelta(hours=1)
    )
    
    return jsonify({
        'message': 'Reset token generated (for demo)',
        'reset_token': reset_token
    }), 200

@auth_bp.route('/reset-password', methods=['POST'])
def reset_password():
    data = request.get_json()
    token = data.get('token')
    new_password = data.get('new_password')
    
    if not token or not new_password:
        return jsonify({'error': 'Token and new password are required'}), 400
    
    if not validate_password(new_password):
        return jsonify({'error': 'Password must be at least 8 characters with uppercase, lowercase, and number'}), 400
    
    from flask_jwt_extended import decode_token
    try:
        decoded = decode_token(token)
        user_id = decoded.get('sub')
    except:
        return jsonify({'error': 'Invalid or expired token'}), 400
    
    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    user.set_password(new_password)
    db.session.commit()
    
    return jsonify({'message': 'Password reset successfully'}), 200
