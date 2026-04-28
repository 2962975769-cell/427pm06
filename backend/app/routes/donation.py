from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime

from app import db
from app.models import Donation, User, Notification

donation_bp = Blueprint('donation', __name__)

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

@donation_bp.route('', methods=['POST'])
@jwt_required(optional=True)
def create_donation():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    donation_type = data.get('donation_type', 'money')
    
    if donation_type == 'money':
        amount = data.get('amount')
        if not amount or amount <= 0:
            return jsonify({'error': 'Valid amount is required for monetary donation'}), 400
    
    if donation_type == 'item':
        item_description = data.get('item_description')
        if not item_description:
            return jsonify({'error': 'Item description is required for item donation'}), 400
    
    is_anonymous = data.get('is_anonymous', False)
    
    donor_name = data.get('donor_name')
    donor_email = data.get('donor_email')
    donor_phone = data.get('donor_phone')
    
    if user_id:
        user = User.query.get(user_id)
        if user:
            if not is_anonymous and not donor_name:
                donor_name = user.username
            if not donor_email:
                donor_email = user.email
    
    donation = Donation(
        user_id=user_id,
        donation_type=donation_type,
        amount=data.get('amount') if donation_type == 'money' else None,
        item_description=data.get('item_description'),
        item_value=data.get('item_value'),
        donor_name=donor_name,
        donor_email=donor_email,
        donor_phone=donor_phone,
        message=data.get('message'),
        is_anonymous=is_anonymous,
        payment_method=data.get('payment_method'),
        status='pending'
    )
    
    db.session.add(donation)
    db.session.flush()
    
    donation.payment_id = f'PAY_{datetime.utcnow().strftime("%Y%m%d%H%M%S")}_{donation.id}'
    
    db.session.commit()
    
    return jsonify({
        'message': 'Donation created successfully',
        'donation': donation.to_dict(),
        'payment_id': donation.payment_id
    }), 201

@donation_bp.route('/<int:donation_id>/pay', methods=['POST'])
@jwt_required(optional=True)
def process_payment(donation_id):
    donation = Donation.query.get(donation_id)
    
    if not donation:
        return jsonify({'error': 'Donation not found'}), 404
    
    if donation.status != 'pending':
        return jsonify({'error': 'This donation has already been processed'}), 400
    
    data = request.get_json()
    payment_method = data.get('payment_method', 'demo')
    
    donation.payment_method = payment_method
    donation.status = 'completed'
    
    db.session.commit()
    
    if donation.user_id:
        create_notification(
            user_id=donation.user_id,
            title='捐赠成功',
            content=f'感谢您的爱心捐赠！金额：¥{donation.amount}。',
            notification_type='donation',
            related_type='donation',
            related_id=donation.id
        )
    
    return jsonify({
        'message': 'Payment processed successfully',
        'donation': donation.to_dict()
    }), 200

@donation_bp.route('/my-donations', methods=['GET'])
@jwt_required()
def get_my_donations():
    user_id = get_jwt_identity()
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    pagination = Donation.query.filter_by(user_id=user_id).order_by(
        Donation.created_at.desc()
    ).paginate(page=page, per_page=per_page, error_out=False)
    
    donations = [d.to_dict() for d in pagination.items]
    
    return jsonify({
        'donations': donations,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    }), 200

@donation_bp.route('/public', methods=['GET'])
def get_public_donations():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    pagination = Donation.query.filter_by(
        status='completed',
        is_anonymous=False
    ).order_by(
        Donation.created_at.desc()
    ).paginate(page=page, per_page=per_page, error_out=False)
    
    donations = []
    for d in pagination.items:
        donations.append({
            'id': d.id,
            'donor_name': d.donor_name,
            'amount': d.amount,
            'item_description': d.item_description,
            'message': d.message,
            'created_at': d.created_at.isoformat()
        })
    
    total_amount = db.session.query(db.func.sum(Donation.amount)).filter(
        Donation.status == 'completed'
    ).scalar() or 0
    
    total_count = Donation.query.filter_by(status='completed').count()
    
    return jsonify({
        'donations': donations,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page,
        'summary': {
            'total_amount': float(total_amount),
            'total_count': total_count
        }
    }), 200

@donation_bp.route('/campaigns', methods=['GET'])
def get_donation_campaigns():
    campaigns = [
        {
            'id': 1,
            'title': '新年宠物温暖计划',
            'title_en': 'New Year Pet Warmth Program',
            'description': '为流浪动物提供温暖的住所和食物，让它们度过一个温暖的新年。',
            'target_amount': 50000,
            'raised_amount': 35680,
            'start_date': '2024-01-01',
            'end_date': '2024-02-29',
            'is_active': True,
            'image_url': 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=warm%20animal%20shelter%20with%20dogs%20and%20cats%20in%20cozy%20blankets&image_size=square_hd'
        },
        {
            'id': 2,
            'title': '医疗救助基金',
            'title_en': 'Medical Rescue Fund',
            'description': '帮助受伤和生病的流浪动物获得必要的医疗治疗。',
            'target_amount': 30000,
            'raised_amount': 18920,
            'start_date': '2024-01-15',
            'end_date': '2024-03-15',
            'is_active': True,
            'image_url': 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=veterinarian%20treating%20injured%20stray%20dog%20compassionate%20care&image_size=square_hd'
        },
        {
            'id': 3,
            'title': '猫粮狗粮储备计划',
            'title_en': 'Pet Food Reserve Program',
            'description': '为流浪动物救助站储备充足的猫粮和狗粮。',
            'target_amount': 20000,
            'raised_amount': 12450,
            'start_date': '2024-02-01',
            'end_date': '2024-04-01',
            'is_active': True,
            'image_url': 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=bags%20of%20dog%20and%20cat%20food%20stacked%20in%20shelter%20storage&image_size=square_hd'
        }
    ]
    
    lang = request.args.get('lang', 'zh')
    
    for campaign in campaigns:
        if lang == 'en' and 'title_en' in campaign:
            campaign['title'] = campaign['title_en']
        if 'title_en' in campaign:
            del campaign['title_en']
        if 'title_ja' in campaign:
            del campaign['title_ja']
        if 'description_en' in campaign:
            del campaign['description_en']
        if 'description_ja' in campaign:
            del campaign['description_ja']
        
        campaign['progress_percentage'] = min(100, round((campaign['raised_amount'] / campaign['target_amount']) * 100, 1))
    
    return jsonify({
        'campaigns': campaigns
    }), 200

@donation_bp.route('/stats', methods=['GET'])
def get_donation_stats():
    total_amount = db.session.query(db.func.sum(Donation.amount)).filter(
        Donation.status == 'completed'
    ).scalar() or 0
    
    total_count = Donation.query.filter_by(status='completed').count()
    
    total_donors = db.session.query(db.func.count(db.func.distinct(Donation.user_id))).filter(
        Donation.status == 'completed',
        Donation.user_id.isnot(None)
    ).scalar() or 0
    
    monthly_stats = db.session.query(
        db.func.strftime('%Y-%m', Donation.created_at).label('month'),
        db.func.sum(Donation.amount).label('total_amount'),
        db.func.count(Donation.id).label('count')
    ).filter(
        Donation.status == 'completed'
    ).group_by(
        db.func.strftime('%Y-%m', Donation.created_at)
    ).order_by('month').limit(12).all()
    
    return jsonify({
        'total_amount': float(total_amount),
        'total_count': total_count,
        'total_donors': total_donors,
        'monthly_stats': [
            {
                'month': s.month,
                'total_amount': float(s.total_amount or 0),
                'count': s.count
            } for s in monthly_stats
        ]
    }), 200
