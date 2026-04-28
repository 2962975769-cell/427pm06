from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime
import math

from app import db
from app.models import (
    Pet, PetCategory, PetImage, PetVideo, HealthRecord, User
)

pets_bp = Blueprint('pets', __name__)

def get_language():
    return request.args.get('lang', 'zh')

def calculate_distance(lat1, lon1, lat2, lon2):
    R = 6371
    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    lon1_rad = math.radians(lon1)
    lon2_rad = math.radians(lon2)
    
    dlon = lon2_rad - lon1_rad
    dlat = lat2_rad - lat1_rad
    
    a = math.sin(dlat / 2) ** 2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    
    distance = R * c
    return distance

@pets_bp.route('/categories', methods=['GET'])
def get_categories():
    lang = get_language()
    categories = PetCategory.query.filter_by(is_active=True).order_by(PetCategory.sort_order).all()
    
    return jsonify({
        'categories': [cat.to_dict(lang) for cat in categories]
    }), 200

@pets_bp.route('', methods=['GET'])
def get_pets():
    lang = get_language()
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    category_id = request.args.get('category_id', type=int)
    keyword = request.args.get('keyword')
    status = request.args.get('status', 'available')
    gender = request.args.get('gender')
    age_range = request.args.get('age_range')
    is_featured = request.args.get('is_featured', type=bool)
    sort_by = request.args.get('sort_by', 'created_at')
    sort_order = request.args.get('sort_order', 'desc')
    
    lat = request.args.get('lat', type=float)
    lon = request.args.get('lon', type=float)
    radius = request.args.get('radius', 50, type=float)
    
    query = Pet.query
    
    if category_id:
        query = query.filter_by(category_id=category_id)
    
    if keyword:
        query = query.filter(
            db.or_(
                Pet.name.contains(keyword),
                Pet.breed.contains(keyword),
                Pet.description.contains(keyword)
            )
        )
    
    if status:
        query = query.filter_by(status=status)
    
    if gender:
        query = query.filter_by(gender=gender)
    
    if age_range:
        if age_range == 'puppy':
            query = query.filter(Pet.age_months < 12)
        elif age_range == 'adult':
            query = query.filter(Pet.age_months.between(12, 84))
        elif age_range == 'senior':
            query = query.filter(Pet.age_months > 84)
    
    if is_featured is not None:
        query = query.filter_by(is_featured=is_featured)
    
    if lat and lon:
        pass
    
    sort_column = getattr(Pet, sort_by, Pet.created_at)
    if sort_order == 'desc':
        sort_column = sort_column.desc()
    else:
        sort_column = sort_column.asc()
    
    query = query.order_by(sort_column)
    
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    
    pets_list = []
    for pet in pagination.items:
        pet_dict = pet.to_dict(lang)
        
        primary_image = PetImage.query.filter_by(pet_id=pet.id, is_primary=True).first()
        if primary_image:
            pet_dict['primary_image'] = primary_image.to_dict()
        else:
            first_image = PetImage.query.filter_by(pet_id=pet.id).order_by(PetImage.sort_order).first()
            if first_image:
                pet_dict['primary_image'] = first_image.to_dict()
        
        if lat and lon and pet.latitude and pet.longitude:
            pet_dict['distance'] = calculate_distance(lat, lon, pet.latitude, pet.longitude)
        
        pets_list.append(pet_dict)
    
    if lat and lon:
        pets_list = sorted(pets_list, key=lambda x: x.get('distance', float('inf')))
    
    return jsonify({
        'pets': pets_list,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page,
        'per_page': per_page
    }), 200

@pets_bp.route('/<int:pet_id>', methods=['GET'])
def get_pet_detail(pet_id):
    lang = get_language()
    pet = Pet.query.get(pet_id)
    
    if not pet:
        return jsonify({'error': 'Pet not found'}), 404
    
    pet.view_count += 1
    db.session.commit()
    
    pet_dict = pet.to_dict(lang)
    
    images = PetImage.query.filter_by(pet_id=pet.id).order_by(PetImage.sort_order).all()
    pet_dict['images'] = [img.to_dict() for img in images]
    
    videos = PetVideo.query.filter_by(pet_id=pet.id).all()
    pet_dict['videos'] = [v.to_dict() for v in videos]
    
    health_records = HealthRecord.query.filter_by(pet_id=pet.id).order_by(HealthRecord.record_date.desc()).all()
    pet_dict['health_records'] = [hr.to_dict() for hr in health_records]
    
    return jsonify({
        'pet': pet_dict
    }), 200

@pets_bp.route('/<int:pet_id>/like', methods=['POST'])
@jwt_required()
def like_pet(pet_id):
    pet = Pet.query.get(pet_id)
    
    if not pet:
        return jsonify({'error': 'Pet not found'}), 404
    
    pet.like_count += 1
    db.session.commit()
    
    return jsonify({
        'message': 'Like added successfully',
        'like_count': pet.like_count
    }), 200

@pets_bp.route('/nearby', methods=['GET'])
def get_nearby_pets():
    lang = get_language()
    lat = request.args.get('lat', type=float)
    lon = request.args.get('lon', type=float)
    radius = request.args.get('radius', 50, type=float)
    limit = request.args.get('limit', 20, type=int)
    
    if not lat or not lon:
        return jsonify({'error': 'Latitude and longitude are required'}), 400
    
    pets = Pet.query.filter(
        Pet.status == 'available',
        Pet.latitude.isnot(None),
        Pet.longitude.isnot(None)
    ).all()
    
    nearby_pets = []
    for pet in pets:
        distance = calculate_distance(lat, lon, pet.latitude, pet.longitude)
        if distance <= radius:
            pet_dict = pet.to_dict(lang)
            pet_dict['distance'] = distance
            
            primary_image = PetImage.query.filter_by(pet_id=pet.id, is_primary=True).first()
            if primary_image:
                pet_dict['primary_image'] = primary_image.to_dict()
            
            nearby_pets.append(pet_dict)
    
    nearby_pets.sort(key=lambda x: x['distance'])
    nearby_pets = nearby_pets[:limit]
    
    return jsonify({
        'pets': nearby_pets,
        'center_lat': lat,
        'center_lon': lon,
        'radius': radius
    }), 200

@pets_bp.route('/featured', methods=['GET'])
def get_featured_pets():
    lang = get_language()
    limit = request.args.get('limit', 10, type=int)
    
    pets = Pet.query.filter_by(
        status='available',
        is_featured=True
    ).order_by(Pet.created_at.desc()).limit(limit).all()
    
    pets_list = []
    for pet in pets:
        pet_dict = pet.to_dict(lang)
        
        primary_image = PetImage.query.filter_by(pet_id=pet.id, is_primary=True).first()
        if primary_image:
            pet_dict['primary_image'] = primary_image.to_dict()
        
        pets_list.append(pet_dict)
    
    return jsonify({
        'pets': pets_list
    }), 200

@pets_bp.route('/search', methods=['GET'])
def search_pets():
    lang = get_language()
    query = request.args.get('q', '')
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    if not query:
        return jsonify({'error': 'Search query is required'}), 400
    
    search_query = Pet.query.filter(
        db.or_(
            Pet.name.contains(query),
            Pet.breed.contains(query),
            Pet.description.contains(query),
            Pet.color.contains(query),
            Pet.age.contains(query)
        ),
        Pet.status == 'available'
    )
    
    pagination = search_query.paginate(page=page, per_page=per_page, error_out=False)
    
    pets_list = []
    for pet in pagination.items:
        pet_dict = pet.to_dict(lang)
        
        primary_image = PetImage.query.filter_by(pet_id=pet.id, is_primary=True).first()
        if primary_image:
            pet_dict['primary_image'] = primary_image.to_dict()
        
        pets_list.append(pet_dict)
    
    return jsonify({
        'pets': pets_list,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page,
        'query': query
    }), 200

@pets_bp.route('/breeds', methods=['GET'])
def get_breeds():
    category_id = request.args.get('category_id', type=int)
    
    query = db.session.query(Pet.breed).filter(Pet.breed.isnot(None)).distinct()
    
    if category_id:
        query = query.filter_by(category_id=category_id)
    
    breeds = [b[0] for b in query.order_by(Pet.breed).all()]
    
    return jsonify({
        'breeds': breeds
    }), 200
