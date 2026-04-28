from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime

from app import db
from app.models import (
    AdoptionApplication, ApplicationStatus, Pet, User, Notification
)

adoption_bp = Blueprint('adoption', __name__)

def create_notification(user_id, title, content, notification_type, related_type=None, related_id=None):
    notification = Notification(
        user_id=user_id,
        title=title,
        content=content,
        notification_type=notification_type,
        related_type=related_type,
        related_id=related_id
    )
    db.session.add(notification)
    db.session.commit()
    return notification

@adoption_bp.route('/apply', methods=['POST'])
@jwt_required()
def submit_application():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    if not user.profile or not user.profile.id_verified:
        return jsonify({'error': 'Identity verification required before applying'}), 403
    
    data = request.get_json()
    
    pet_id = data.get('pet_id')
    if not pet_id:
        return jsonify({'error': 'Pet ID is required'}), 400
    
    pet = Pet.query.get(pet_id)
    if not pet:
        return jsonify({'error': 'Pet not found'}), 404
    
    if pet.status != 'available':
        return jsonify({'error': 'This pet is not available for adoption'}), 400
    
    existing_application = AdoptionApplication.query.filter_by(
        user_id=user_id,
        pet_id=pet_id
    ).filter(AdoptionApplication.status.notin_(['rejected', 'cancelled'])).first()
    
    if existing_application:
        return jsonify({'error': 'You already have an active application for this pet'}), 400
    
    required_fields = ['reason', 'living_situation']
    for field in required_fields:
        if not data.get(field):
            return jsonify({'error': f'{field} is required'}), 400
    
    application = AdoptionApplication(
        user_id=user_id,
        pet_id=pet_id,
        reason=data.get('reason'),
        living_situation=data.get('living_situation'),
        has_pet_experience=data.get('has_pet_experience', False),
        pet_experience_details=data.get('pet_experience_details'),
        monthly_budget=data.get('monthly_budget'),
        has_fenced_yard=data.get('has_fenced_yard', False),
        work_schedule=data.get('work_schedule'),
        emergency_contact=data.get('emergency_contact'),
        emergency_phone=data.get('emergency_phone'),
        proof_documents=data.get('proof_documents'),
        reference_name=data.get('reference_name'),
        reference_phone=data.get('reference_phone'),
        status='pending'
    )
    
    try:
        db.session.add(application)
        db.session.flush()
        
        status_record = ApplicationStatus(
            application_id=application.id,
            status='pending',
            comment='Application submitted successfully'
        )
        db.session.add(status_record)
        
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to submit application, please try again'}), 500
    
    try:
        create_notification(
            user_id=user_id,
            title='领养申请已提交',
            content=f'您对宠物 "{pet.name}" 的领养申请已成功提交，等待审核中。',
            notification_type='adoption',
            related_type='application',
            related_id=application.id
        )
        
        admins = User.query.filter_by(is_admin=True).all()
        for admin in admins:
            create_notification(
                user_id=admin.id,
                title='新的领养申请',
                content=f'用户 "{user.username}" 提交了对宠物 "{pet.name}" 的领养申请，请及时审核。',
                notification_type='adoption',
                related_type='application',
                related_id=application.id
            )
    except Exception as e:
        print(f'Warning: Failed to create notification: {str(e)}')
    
    return jsonify({
        'message': 'Application submitted successfully',
        'application': application.to_dict()
    }), 201

@adoption_bp.route('/my-applications', methods=['GET'])
@jwt_required()
def get_my_applications():
    user_id = get_jwt_identity()
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    status = request.args.get('status')
    
    query = AdoptionApplication.query.filter_by(user_id=user_id)
    
    if status:
        query = query.filter_by(status=status)
    
    pagination = query.order_by(AdoptionApplication.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    applications = []
    for app in pagination.items:
        app_dict = app.to_dict()
        status_history = ApplicationStatus.query.filter_by(
            application_id=app.id
        ).order_by(ApplicationStatus.created_at).all()
        app_dict['status_history'] = [s.to_dict() for s in status_history]
        applications.append(app_dict)
    
    return jsonify({
        'applications': applications,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    }), 200

@adoption_bp.route('/<int:application_id>', methods=['GET'])
@jwt_required()
def get_application_detail(application_id):
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    application = AdoptionApplication.query.get(application_id)
    
    if not application:
        return jsonify({'error': 'Application not found'}), 404
    
    if application.user_id != user_id and not user.is_admin:
        return jsonify({'error': 'Access denied'}), 403
    
    app_dict = application.to_dict()
    
    status_history = ApplicationStatus.query.filter_by(
        application_id=application.id
    ).order_by(ApplicationStatus.created_at).all()
    app_dict['status_history'] = [s.to_dict() for s in status_history]
    
    return jsonify({
        'application': app_dict
    }), 200

@adoption_bp.route('/<int:application_id>/cancel', methods=['POST'])
@jwt_required()
def cancel_application(application_id):
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    application = AdoptionApplication.query.get(application_id)
    
    if not application:
        return jsonify({'error': 'Application not found'}), 404
    
    if application.user_id != user_id:
        return jsonify({'error': 'Access denied'}), 403
    
    if application.status not in ['pending', 'under_review']:
        return jsonify({'error': 'Cannot cancel this application'}), 400
    
    old_status = application.status
    application.status = 'cancelled'
    application.updated_at = datetime.utcnow()
    
    status_record = ApplicationStatus(
        application_id=application.id,
        status='cancelled',
        comment='Application cancelled by user'
    )
    db.session.add(status_record)
    
    db.session.commit()
    
    create_notification(
        user_id=user_id,
        title='领养申请已取消',
        content=f'您对宠物 "{application.pet.name}" 的领养申请已取消。',
        notification_type='adoption',
        related_type='application',
        related_id=application.id
    )
    
    return jsonify({
        'message': 'Application cancelled successfully',
        'application': application.to_dict()
    }), 200

@adoption_bp.route('/<int:application_id>/update', methods=['PUT'])
@jwt_required()
def update_application(application_id):
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    application = AdoptionApplication.query.get(application_id)
    
    if not application:
        return jsonify({'error': 'Application not found'}), 404
    
    if application.user_id != user_id:
        return jsonify({'error': 'Access denied'}), 403
    
    if application.status != 'pending':
        return jsonify({'error': 'Cannot update this application'}), 400
    
    data = request.get_json()
    
    allowed_fields = [
        'reason', 'living_situation', 'has_pet_experience',
        'pet_experience_details', 'monthly_budget', 'has_fenced_yard',
        'work_schedule', 'emergency_contact', 'emergency_phone',
        'proof_documents', 'reference_name', 'reference_phone'
    ]
    
    for field in allowed_fields:
        if field in data:
            setattr(application, field, data[field])
    
    application.updated_at = datetime.utcnow()
    db.session.commit()
    
    return jsonify({
        'message': 'Application updated successfully',
        'application': application.to_dict()
    }), 200

@adoption_bp.route('/<int:application_id>/progress', methods=['GET'])
@jwt_required()
def get_application_progress(application_id):
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    application = AdoptionApplication.query.get(application_id)
    
    if not application:
        return jsonify({'error': 'Application not found'}), 404
    
    if application.user_id != user_id and not user.is_admin:
        return jsonify({'error': 'Access denied'}), 403
    
    status_history = ApplicationStatus.query.filter_by(
        application_id=application.id
    ).order_by(ApplicationStatus.created_at).all()
    
    progress_steps = [
        {'status': 'pending', 'name': '提交申请', 'description': '申请已提交，等待处理'},
        {'status': 'under_review', 'name': '材料审核', 'description': '审核申请材料中'},
        {'status': 'interview_scheduled', 'name': '预约家访', 'description': '安排家访面试'},
        {'status': 'interview_completed', 'name': '家访完成', 'description': '家访面试已完成'},
        {'status': 'approved', 'name': '申请通过', 'description': '领养申请已批准'},
        {'status': 'contract_signed', 'name': '签订协议', 'description': '领养协议已签署'},
        {'status': 'completed', 'name': '完成领养', 'description': '宠物已交接完成'},
    ]
    
    current_status = application.status
    reached = False
    
    for step in progress_steps:
        if step['status'] == current_status:
            step['current'] = True
            reached = True
        elif not reached:
            step['completed'] = True
        else:
            step['completed'] = False
    
    return jsonify({
        'application_id': application.id,
        'current_status': current_status,
        'progress_steps': progress_steps,
        'status_history': [s.to_dict() for s in status_history]
    }), 200
