from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime

from app import db
from app.models import Notification, User

notification_bp = Blueprint('notification', __name__)

@notification_bp.route('', methods=['GET'])
@jwt_required()
def get_notifications():
    user_id = get_jwt_identity()
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    is_read = request.args.get('is_read', type=bool)
    notification_type = request.args.get('type')
    
    query = Notification.query.filter_by(user_id=user_id)
    
    if is_read is not None:
        query = query.filter_by(is_read=is_read)
    
    if notification_type:
        query = query.filter_by(notification_type=notification_type)
    
    pagination = query.order_by(Notification.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    notifications = [n.to_dict() for n in pagination.items]
    
    unread_count = Notification.query.filter_by(
        user_id=user_id,
        is_read=False
    ).count()
    
    return jsonify({
        'notifications': notifications,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page,
        'unread_count': unread_count
    }), 200

@notification_bp.route('/<int:notification_id>', methods=['GET'])
@jwt_required()
def get_notification_detail(notification_id):
    user_id = get_jwt_identity()
    
    notification = Notification.query.filter_by(
        id=notification_id,
        user_id=user_id
    ).first()
    
    if not notification:
        return jsonify({'error': 'Notification not found'}), 404
    
    if not notification.is_read:
        notification.is_read = True
        notification.read_at = datetime.utcnow()
        db.session.commit()
    
    return jsonify({
        'notification': notification.to_dict()
    }), 200

@notification_bp.route('/<int:notification_id>/read', methods=['POST'])
@jwt_required()
def mark_as_read(notification_id):
    user_id = get_jwt_identity()
    
    notification = Notification.query.filter_by(
        id=notification_id,
        user_id=user_id
    ).first()
    
    if not notification:
        return jsonify({'error': 'Notification not found'}), 404
    
    notification.is_read = True
    notification.read_at = datetime.utcnow()
    db.session.commit()
    
    return jsonify({
        'message': 'Notification marked as read',
        'notification': notification.to_dict()
    }), 200

@notification_bp.route('/read-all', methods=['POST'])
@jwt_required()
def mark_all_as_read():
    user_id = get_jwt_identity()
    
    notifications = Notification.query.filter_by(
        user_id=user_id,
        is_read=False
    ).all()
    
    count = 0
    for notification in notifications:
        notification.is_read = True
        notification.read_at = datetime.utcnow()
        count += 1
    
    db.session.commit()
    
    return jsonify({
        'message': f'{count} notifications marked as read',
        'marked_count': count
    }), 200

@notification_bp.route('/<int:notification_id>', methods=['DELETE'])
@jwt_required()
def delete_notification(notification_id):
    user_id = get_jwt_identity()
    
    notification = Notification.query.filter_by(
        id=notification_id,
        user_id=user_id
    ).first()
    
    if not notification:
        return jsonify({'error': 'Notification not found'}), 404
    
    db.session.delete(notification)
    db.session.commit()
    
    return jsonify({
        'message': 'Notification deleted successfully'
    }), 200

@notification_bp.route('/unread-count', methods=['GET'])
@jwt_required()
def get_unread_count():
    user_id = get_jwt_identity()
    
    count = Notification.query.filter_by(
        user_id=user_id,
        is_read=False
    ).count()
    
    by_type = db.session.query(
        Notification.notification_type,
        db.func.count(Notification.id).label('count')
    ).filter_by(
        user_id=user_id,
        is_read=False
    ).group_by(
        Notification.notification_type
    ).all()
    
    return jsonify({
        'total_unread': count,
        'by_type': [{'type': t.notification_type, 'count': t.count} for t in by_type]
    }), 200

@notification_bp.route('/types', methods=['GET'])
@jwt_required()
def get_notification_types():
    types = [
        {'type': 'adoption', 'name': '领养通知', 'name_en': 'Adoption Notification'},
        {'type': 'system', 'name': '系统通知', 'name_en': 'System Notification'},
        {'type': 'community', 'name': '社区通知', 'name_en': 'Community Notification'},
        {'type': 'donation', 'name': '捐赠通知', 'name_en': 'Donation Notification'},
        {'type': 'activity', 'name': '活动通知', 'name_en': 'Activity Notification'},
        {'type': 'verification', 'name': '认证通知', 'name_en': 'Verification Notification'}
    ]
    
    lang = request.args.get('lang', 'zh')
    
    for t in types:
        if lang == 'en' and 'name_en' in t:
            t['name'] = t['name_en']
        if 'name_en' in t:
            del t['name_en']
        if 'name_ja' in t:
            del t['name_ja']
    
    return jsonify({
        'types': types
    }), 200
