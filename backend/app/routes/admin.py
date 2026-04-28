from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime, timedelta
from sqlalchemy import func, desc

from app import db
from app.models import (
    User, UserProfile, Pet, PetCategory, PetImage, PetVideo, HealthRecord,
    AdoptionApplication, ApplicationStatus, CommunityPost, Comment,
    Donation, Activity, AdminLog, Notification
)

admin_bp = Blueprint('admin', __name__)

def create_admin_log(admin_id, action, target_type=None, target_id=None, details=None, ip_address=None, user_agent=None):
    log = AdminLog(
        admin_id=admin_id,
        action=action,
        target_type=target_type,
        target_id=target_id,
        details=details,
        ip_address=ip_address,
        user_agent=user_agent
    )
    db.session.add(log)
    db.session.commit()
    return log

def require_admin(f):
    from functools import wraps
    @wraps(f)
    @jwt_required()
    def decorated_function(*args, **kwargs):
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        if not user or not user.is_admin:
            return jsonify({'error': 'Admin access required'}), 403
        return f(*args, **kwargs)
    return decorated_function

@admin_bp.route('/dashboard', methods=['GET'])
@require_admin
def get_dashboard():
    admin_id = get_jwt_identity()
    
    total_users = User.query.count()
    active_users = User.query.filter_by(is_active=True).count()
    verified_users = User.query.filter_by(is_verified=True).count()
    
    total_pets = Pet.query.count()
    available_pets = Pet.query.filter_by(status='available').count()
    adopted_pets = Pet.query.filter_by(status='adopted').count()
    
    total_applications = AdoptionApplication.query.count()
    pending_applications = AdoptionApplication.query.filter_by(status='pending').count()
    approved_applications = AdoptionApplication.query.filter_by(status='approved').count()
    
    total_donations = db.session.query(func.sum(Donation.amount)).filter(
        Donation.status == 'completed'
    ).scalar() or 0
    total_donors = db.session.query(func.count(func.distinct(Donation.user_id))).filter(
        Donation.status == 'completed'
    ).scalar() or 0
    
    recent_users = User.query.order_by(User.created_at.desc()).limit(10).all()
    recent_applications = AdoptionApplication.query.order_by(
        AdoptionApplication.created_at.desc()
    ).limit(10).all()
    
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    daily_applications = db.session.query(
        func.date(AdoptionApplication.created_at).label('date'),
        func.count(AdoptionApplication.id).label('count')
    ).filter(
        AdoptionApplication.created_at >= thirty_days_ago
    ).group_by(
        func.date(AdoptionApplication.created_at)
    ).order_by('date').all()
    
    daily_donations = db.session.query(
        func.date(Donation.created_at).label('date'),
        func.sum(Donation.amount).label('total')
    ).filter(
        Donation.created_at >= thirty_days_ago,
        Donation.status == 'completed'
    ).group_by(
        func.date(Donation.created_at)
    ).order_by('date').all()
    
    category_stats = db.session.query(
        PetCategory.name,
        func.count(Pet.id).label('count')
    ).join(
        Pet, Pet.category_id == PetCategory.id
    ).filter(
        Pet.status == 'available'
    ).group_by(
        PetCategory.name
    ).all()
    
    return jsonify({
        'statistics': {
            'total_users': total_users,
            'active_users': active_users,
            'verified_users': verified_users,
            'total_pets': total_pets,
            'available_pets': available_pets,
            'adopted_pets': adopted_pets,
            'total_applications': total_applications,
            'pending_applications': pending_applications,
            'approved_applications': approved_applications,
            'total_donations': float(total_donations),
            'total_donors': total_donors
        },
        'recent_users': [u.to_dict() for u in recent_users],
        'recent_applications': [a.to_dict() for a in recent_applications],
        'charts': {
            'daily_applications': [{'date': str(d.date), 'count': d.count} for d in daily_applications],
            'daily_donations': [{'date': str(d.date), 'total': float(d.total or 0)} for d in daily_donations],
            'category_stats': [{'name': c.name, 'count': c.count} for c in category_stats]
        }
    }), 200

@admin_bp.route('/users', methods=['GET'])
@require_admin
def get_users():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    search = request.args.get('search')
    is_verified = request.args.get('is_verified', type=bool)
    is_admin = request.args.get('is_admin', type=bool)
    
    query = User.query
    
    if search:
        query = query.filter(
            db.or_(
                User.username.contains(search),
                User.email.contains(search),
                User.phone.contains(search)
            )
        )
    
    if is_verified is not None:
        query = query.filter_by(is_verified=is_verified)
    
    if is_admin is not None:
        query = query.filter_by(is_admin=is_admin)
    
    pagination = query.order_by(User.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    users = []
    for user in pagination.items:
        user_dict = user.to_dict()
        if user.profile:
            user_dict['profile'] = user.profile.to_dict()
        users.append(user_dict)
    
    return jsonify({
        'users': users,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    }), 200

@admin_bp.route('/users/<int:user_id>', methods=['GET'])
@require_admin
def get_user_detail(user_id):
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    user_dict = user.to_dict()
    if user.profile:
        user_dict['profile'] = user.profile.to_dict()
    
    applications = AdoptionApplication.query.filter_by(user_id=user_id).order_by(
        AdoptionApplication.created_at.desc()
    ).limit(10).all()
    
    posts = CommunityPost.query.filter_by(user_id=user_id).order_by(
        CommunityPost.created_at.desc()
    ).limit(10).all()
    
    donations = Donation.query.filter_by(user_id=user_id, status='completed').order_by(
        Donation.created_at.desc()
    ).limit(10).all()
    
    return jsonify({
        'user': user_dict,
        'applications': [a.to_dict() for a in applications],
        'posts': [p.to_dict() for p in posts],
        'donations': [d.to_dict() for d in donations]
    }), 200

@admin_bp.route('/users/<int:user_id>/toggle-status', methods=['POST'])
@require_admin
def toggle_user_status(user_id):
    admin_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    if user.is_admin:
        return jsonify({'error': 'Cannot modify admin status'}), 400
    
    user.is_active = not user.is_active
    db.session.commit()
    
    create_admin_log(
        admin_id=admin_id,
        action='toggle_user_status',
        target_type='user',
        target_id=user_id,
        details=f"User {'activated' if user.is_active else 'deactivated'}"
    )
    
    return jsonify({
        'message': f"User {'activated' if user.is_active else 'deactivated'} successfully",
        'is_active': user.is_active
    }), 200

@admin_bp.route('/verifications', methods=['GET'])
@require_admin
def get_verifications():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    status = request.args.get('status', 'pending')
    
    query = UserProfile.query
    
    if status:
        query = query.filter_by(verification_status=status)
    
    pagination = query.order_by(UserProfile.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    verifications = []
    for profile in pagination.items:
        profile_dict = profile.to_dict()
        profile_dict['user'] = profile.user.to_dict() if profile.user else None
        verifications.append(profile_dict)
    
    return jsonify({
        'verifications': verifications,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    }), 200

@admin_bp.route('/verifications/<int:profile_id>/review', methods=['POST'])
@require_admin
def review_verification(profile_id):
    admin_id = get_jwt_identity()
    profile = UserProfile.query.get(profile_id)
    
    if not profile:
        return jsonify({'error': 'Verification not found'}), 404
    
    data = request.get_json()
    action = data.get('action')
    remark = data.get('remark', '')
    
    if action not in ['approve', 'reject']:
        return jsonify({'error': 'Invalid action'}), 400
    
    if action == 'approve':
        profile.verification_status = 'approved'
        profile.id_verified = True
        profile.verification_remark = remark
        profile.user.is_verified = True
    else:
        profile.verification_status = 'rejected'
        profile.id_verified = False
        profile.verification_remark = remark
    
    db.session.commit()
    
    create_admin_log(
        admin_id=admin_id,
        action=f'verification_{action}',
        target_type='user_profile',
        target_id=profile_id,
        details=f"Verification {'approved' if action == 'approve' else 'rejected'}: {remark}"
    )
    
    notification = Notification(
        user_id=profile.user_id,
        title='实名认证审核结果',
        content=f'您的实名认证申请已{"通过" if action == "approve" else "被拒绝"}。{remark}',
        notification_type='system'
    )
    db.session.add(notification)
    db.session.commit()
    
    return jsonify({
        'message': f"Verification {'approved' if action == 'approve' else 'rejected'} successfully",
        'verification_status': profile.verification_status
    }), 200

@admin_bp.route('/pets', methods=['GET'])
@require_admin
def get_admin_pets():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    category_id = request.args.get('category_id', type=int)
    status = request.args.get('status')
    search = request.args.get('search')
    
    query = Pet.query
    
    if category_id:
        query = query.filter_by(category_id=category_id)
    
    if status:
        query = query.filter_by(status=status)
    
    if search:
        query = query.filter(
            db.or_(
                Pet.name.contains(search),
                Pet.breed.contains(search)
            )
        )
    
    pagination = query.order_by(Pet.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    pets = []
    for pet in pagination.items:
        pet_dict = pet.to_dict()
        primary_image = PetImage.query.filter_by(pet_id=pet.id, is_primary=True).first()
        if primary_image:
            pet_dict['primary_image'] = primary_image.to_dict()
        pets.append(pet_dict)
    
    return jsonify({
        'pets': pets,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    }), 200

@admin_bp.route('/pets', methods=['POST'])
@require_admin
def create_pet():
    admin_id = get_jwt_identity()
    data = request.get_json()
    
    required_fields = ['name', 'category_id']
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'{field} is required'}), 400
    
    category = PetCategory.query.get(data['category_id'])
    if not category:
        return jsonify({'error': 'Invalid category'}), 400
    
    pet = Pet(
        name=data['name'],
        category_id=data['category_id'],
        breed=data.get('breed'),
        age=data.get('age'),
        age_months=data.get('age_months'),
        gender=data.get('gender'),
        weight=data.get('weight'),
        color=data.get('color'),
        description=data.get('description'),
        status=data.get('status', 'available'),
        address=data.get('address'),
        latitude=data.get('latitude'),
        longitude=data.get('longitude'),
        adoption_requirements=data.get('adoption_requirements'),
        is_featured=data.get('is_featured', False),
        created_by=admin_id
    )
    
    db.session.add(pet)
    db.session.commit()
    
    create_admin_log(
        admin_id=admin_id,
        action='create_pet',
        target_type='pet',
        target_id=pet.id,
        details=f"Created pet: {pet.name}"
    )
    
    return jsonify({
        'message': 'Pet created successfully',
        'pet': pet.to_dict()
    }), 201

@admin_bp.route('/pets/<int:pet_id>', methods=['PUT'])
@require_admin
def update_pet(pet_id):
    admin_id = get_jwt_identity()
    pet = Pet.query.get(pet_id)
    
    if not pet:
        return jsonify({'error': 'Pet not found'}), 404
    
    data = request.get_json()
    
    allowed_fields = [
        'name', 'category_id', 'breed', 'age', 'age_months',
        'gender', 'weight', 'color', 'description', 'status',
        'address', 'latitude', 'longitude', 'adoption_requirements',
        'is_featured'
    ]
    
    for field in allowed_fields:
        if field in data:
            setattr(pet, field, data[field])
    
    db.session.commit()
    
    create_admin_log(
        admin_id=admin_id,
        action='update_pet',
        target_type='pet',
        target_id=pet_id,
        details=f"Updated pet: {pet.name}"
    )
    
    return jsonify({
        'message': 'Pet updated successfully',
        'pet': pet.to_dict()
    }), 200

@admin_bp.route('/pets/<int:pet_id>/images', methods=['POST'])
@require_admin
def add_pet_image(pet_id):
    admin_id = get_jwt_identity()
    pet = Pet.query.get(pet_id)
    
    if not pet:
        return jsonify({'error': 'Pet not found'}), 404
    
    data = request.get_json()
    
    image = PetImage(
        pet_id=pet_id,
        image_url=data['image_url'],
        thumbnail_url=data.get('thumbnail_url'),
        is_primary=data.get('is_primary', False),
        sort_order=data.get('sort_order', 0),
        caption=data.get('caption')
    )
    
    if image.is_primary:
        PetImage.query.filter_by(pet_id=pet_id, is_primary=True).update({'is_primary': False})
    
    db.session.add(image)
    db.session.commit()
    
    create_admin_log(
        admin_id=admin_id,
        action='add_pet_image',
        target_type='pet',
        target_id=pet_id,
        details=f"Added image to pet: {pet.name}"
    )
    
    return jsonify({
        'message': 'Image added successfully',
        'image': image.to_dict()
    }), 201

@admin_bp.route('/applications', methods=['GET'])
@require_admin
def get_admin_applications():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    status = request.args.get('status')
    search = request.args.get('search')
    
    query = AdoptionApplication.query
    
    if status:
        query = query.filter_by(status=status)
    
    if search:
        query = query.join(User).filter(
            db.or_(
                User.username.contains(search),
                User.email.contains(search)
            )
        )
    
    pagination = query.order_by(AdoptionApplication.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    applications = [a.to_dict() for a in pagination.items]
    
    return jsonify({
        'applications': applications,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    }), 200

@admin_bp.route('/applications/<int:application_id>/review', methods=['POST'])
@require_admin
def review_application(application_id):
    admin_id = get_jwt_identity()
    application = AdoptionApplication.query.get(application_id)
    
    if not application:
        return jsonify({'error': 'Application not found'}), 404
    
    data = request.get_json()
    new_status = data.get('status')
    comment = data.get('comment', '')
    
    valid_statuses = ['under_review', 'interview_scheduled', 'interview_completed', 
                      'approved', 'rejected', 'contract_signed', 'completed']
    
    if new_status not in valid_statuses:
        return jsonify({'error': 'Invalid status'}), 400
    
    old_status = application.status
    application.status = new_status
    application.admin_comment = comment
    application.processed_by = admin_id
    application.processed_at = datetime.utcnow()
    
    status_record = ApplicationStatus(
        application_id=application.id,
        status=new_status,
        comment=comment,
        changed_by=admin_id
    )
    db.session.add(status_record)
    
    if new_status == 'approved':
        application.pet.status = 'reserved'
    elif new_status == 'completed':
        application.pet.status = 'adopted'
    elif new_status == 'rejected':
        application.pet.status = 'available'
    
    db.session.commit()
    
    create_admin_log(
        admin_id=admin_id,
        action=f'application_status_change',
        target_type='application',
        target_id=application_id,
        details=f"Application status changed from {old_status} to {new_status}: {comment}"
    )
    
    notification = Notification(
        user_id=application.user_id,
        title='领养申请状态更新',
        content=f'您对宠物 "{application.pet.name}" 的领养申请状态已更新为: {new_status}。{comment}',
        notification_type='adoption',
        related_type='application',
        related_id=application.id
    )
    db.session.add(notification)
    db.session.commit()
    
    return jsonify({
        'message': 'Application reviewed successfully',
        'application': application.to_dict()
    }), 200

@admin_bp.route('/categories', methods=['POST'])
@require_admin
def create_category():
    admin_id = get_jwt_identity()
    data = request.get_json()
    
    if not data.get('name'):
        return jsonify({'error': 'Category name is required'}), 400
    
    existing = PetCategory.query.filter_by(name=data['name']).first()
    if existing:
        return jsonify({'error': 'Category already exists'}), 400
    
    category = PetCategory(
        name=data['name'],
        name_en=data.get('name_en'),
        name_ja=data.get('name_ja'),
        description=data.get('description'),
        icon=data.get('icon'),
        sort_order=data.get('sort_order', 0)
    )
    
    db.session.add(category)
    db.session.commit()
    
    create_admin_log(
        admin_id=admin_id,
        action='create_category',
        target_type='category',
        target_id=category.id,
        details=f"Created category: {category.name}"
    )
    
    return jsonify({
        'message': 'Category created successfully',
        'category': category.to_dict()
    }), 201

@admin_bp.route('/logs', methods=['GET'])
@require_admin
def get_admin_logs():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    admin_id = request.args.get('admin_id', type=int)
    action = request.args.get('action')
    
    query = AdminLog.query
    
    if admin_id:
        query = query.filter_by(admin_id=admin_id)
    
    if action:
        query = query.filter_by(action=action)
    
    pagination = query.order_by(AdminLog.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return jsonify({
        'logs': [log.to_dict() for log in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    }), 200

@admin_bp.route('/reports/adoptions', methods=['GET'])
@require_admin
def get_adoption_report():
    period = request.args.get('period', 'month')
    year = request.args.get('year', datetime.utcnow().year, type=int)
    month = request.args.get('month', datetime.utcnow().month, type=int)
    
    if period == 'day':
        start_date = datetime(year, month, 1)
        end_date = start_date.replace(day=28) + timedelta(days=4)
        end_date = end_date.replace(day=1) - timedelta(days=1)
        
        daily_stats = db.session.query(
            func.date(AdoptionApplication.created_at).label('date'),
            func.count(AdoptionApplication.id).label('total'),
            func.sum(
                db.case(
                    (AdoptionApplication.status == 'approved', 1),
                    else_=0
                )
            ).label('approved'),
            func.sum(
                db.case(
                    (AdoptionApplication.status == 'rejected', 1),
                    else_=0
                )
            ).label('rejected')
        ).filter(
            AdoptionApplication.created_at >= start_date,
            AdoptionApplication.created_at <= end_date
        ).group_by(
            func.date(AdoptionApplication.created_at)
        ).order_by('date').all()
        
        return jsonify({
            'period': period,
            'year': year,
            'month': month,
            'stats': [
                {
                    'date': str(s.date),
                    'total': s.total,
                    'approved': s.approved or 0,
                    'rejected': s.rejected or 0
                } for s in daily_stats
            ]
        }), 200
    
    elif period == 'month':
        start_date = datetime(year, 1, 1)
        end_date = datetime(year, 12, 31)
        
        monthly_stats = db.session.query(
            func.strftime('%m', AdoptionApplication.created_at).label('month'),
            func.count(AdoptionApplication.id).label('total'),
            func.sum(
                db.case(
                    (AdoptionApplication.status == 'approved', 1),
                    else_=0
                )
            ).label('approved'),
            func.sum(
                db.case(
                    (AdoptionApplication.status == 'rejected', 1),
                    else_=0
                )
            ).label('rejected')
        ).filter(
            AdoptionApplication.created_at >= start_date,
            AdoptionApplication.created_at <= end_date
        ).group_by(
            func.strftime('%m', AdoptionApplication.created_at)
        ).order_by('month').all()
        
        return jsonify({
            'period': period,
            'year': year,
            'stats': [
                {
                    'month': int(s.month),
                    'total': s.total,
                    'approved': s.approved or 0,
                    'rejected': s.rejected or 0
                } for s in monthly_stats
            ]
        }), 200

@admin_bp.route('/reports/donations', methods=['GET'])
@require_admin
def get_donation_report():
    year = request.args.get('year', datetime.utcnow().year, type=int)
    
    start_date = datetime(year, 1, 1)
    end_date = datetime(year, 12, 31)
    
    monthly_stats = db.session.query(
        func.strftime('%m', Donation.created_at).label('month'),
        func.count(Donation.id).label('count'),
        func.sum(Donation.amount).label('total_amount'),
        func.count(func.distinct(Donation.user_id)).label('donor_count')
    ).filter(
        Donation.created_at >= start_date,
        Donation.created_at <= end_date,
        Donation.status == 'completed'
    ).group_by(
        func.strftime('%m', Donation.created_at)
    ).order_by('month').all()
    
    total_stats = db.session.query(
        func.count(Donation.id).label('total_count'),
        func.sum(Donation.amount).label('total_amount'),
        func.count(func.distinct(Donation.user_id)).label('total_donors')
    ).filter(
        Donation.created_at >= start_date,
        Donation.created_at <= end_date,
        Donation.status == 'completed'
    ).first()
    
    return jsonify({
        'year': year,
        'monthly_stats': [
            {
                'month': int(s.month),
                'count': s.count,
                'total_amount': float(s.total_amount or 0),
                'donor_count': s.donor_count
            } for s in monthly_stats
        ],
        'summary': {
            'total_count': total_stats.total_count or 0,
            'total_amount': float(total_stats.total_amount or 0),
            'total_donors': total_stats.total_donors or 0
        }
    }), 200
