from datetime import datetime
from app import db, bcrypt
from werkzeug.security import generate_password_hash, check_password_hash

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=True)
    phone = db.Column(db.String(20), unique=True, nullable=True)
    password_hash = db.Column(db.String(256), nullable=False)
    username = db.Column(db.String(80), unique=True, nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    is_verified = db.Column(db.Boolean, default=False)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    third_party_logins = db.relationship('ThirdPartyLogin', backref='user', lazy='dynamic')
    profile = db.relationship('UserProfile', backref='user', uselist=False, lazy=True)
    adoption_applications = db.relationship('AdoptionApplication', backref='user', lazy='dynamic')
    notifications = db.relationship('Notification', backref='user', lazy='dynamic')
    community_posts = db.relationship('CommunityPost', backref='author', lazy='dynamic')
    comments = db.relationship('Comment', backref='author', lazy='dynamic')
    donations = db.relationship('Donation', backref='user', lazy='dynamic')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        return {
            'id': self.id,
            'email': self.email,
            'phone': self.phone,
            'username': self.username,
            'is_active': self.is_active,
            'is_verified': self.is_verified,
            'is_admin': self.is_admin,
            'created_at': self.created_at.isoformat(),
        }

class ThirdPartyLogin(db.Model):
    __tablename__ = 'third_party_logins'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    provider = db.Column(db.String(50), nullable=False)
    provider_user_id = db.Column(db.String(255), nullable=False)
    access_token = db.Column(db.String(512), nullable=True)
    expires_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    __table_args__ = (
        db.UniqueConstraint('provider', 'provider_user_id', name='uq_third_party_provider_user'),
    )

class UserProfile(db.Model):
    __tablename__ = 'user_profiles'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), unique=True, nullable=False)
    real_name = db.Column(db.String(100), nullable=True)
    id_card_number = db.Column(db.String(18), unique=True, nullable=True)
    id_card_front = db.Column(db.String(255), nullable=True)
    id_card_back = db.Column(db.String(255), nullable=True)
    address = db.Column(db.String(500), nullable=True)
    latitude = db.Column(db.Float, nullable=True)
    longitude = db.Column(db.Float, nullable=True)
    avatar = db.Column(db.String(255), nullable=True)
    bio = db.Column(db.Text, nullable=True)
    id_verified = db.Column(db.Boolean, default=False)
    verification_status = db.Column(db.String(20), default='pending')
    verification_remark = db.Column(db.String(500), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'real_name': self.real_name if self.id_verified else None,
            'address': self.address,
            'latitude': self.latitude,
            'longitude': self.longitude,
            'avatar': self.avatar,
            'bio': self.bio,
            'id_verified': self.id_verified,
            'verification_status': self.verification_status,
        }

class PetCategory(db.Model):
    __tablename__ = 'pet_categories'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    name_en = db.Column(db.String(50), nullable=True)
    name_ja = db.Column(db.String(50), nullable=True)
    description = db.Column(db.Text, nullable=True)
    icon = db.Column(db.String(255), nullable=True)
    sort_order = db.Column(db.Integer, default=0)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    pets = db.relationship('Pet', backref='category', lazy='dynamic')
    
    def to_dict(self, lang='zh'):
        name = self.name
        if lang == 'en' and self.name_en:
            name = self.name_en
        elif lang == 'ja' and self.name_ja:
            name = self.name_ja
        
        return {
            'id': self.id,
            'name': name,
            'description': self.description,
            'icon': self.icon,
            'sort_order': self.sort_order,
        }

class Pet(db.Model):
    __tablename__ = 'pets'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('pet_categories.id'), nullable=False)
    breed = db.Column(db.String(100), nullable=True)
    age = db.Column(db.String(50), nullable=True)
    age_months = db.Column(db.Integer, nullable=True)
    gender = db.Column(db.String(10), nullable=True)
    weight = db.Column(db.Float, nullable=True)
    color = db.Column(db.String(50), nullable=True)
    description = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(20), default='available')
    address = db.Column(db.String(500), nullable=True)
    latitude = db.Column(db.Float, nullable=True)
    longitude = db.Column(db.Float, nullable=True)
    adoption_requirements = db.Column(db.Text, nullable=True)
    is_featured = db.Column(db.Boolean, default=False)
    view_count = db.Column(db.Integer, default=0)
    like_count = db.Column(db.Integer, default=0)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    images = db.relationship('PetImage', backref='pet', lazy='dynamic', order_by='PetImage.sort_order')
    videos = db.relationship('PetVideo', backref='pet', lazy='dynamic')
    health_records = db.relationship('HealthRecord', backref='pet', lazy='dynamic')
    adoption_applications = db.relationship('AdoptionApplication', backref='pet', lazy='dynamic')
    
    def to_dict(self, lang='zh'):
        return {
            'id': self.id,
            'name': self.name,
            'category_id': self.category_id,
            'category': self.category.to_dict(lang) if self.category else None,
            'breed': self.breed,
            'age': self.age,
            'age_months': self.age_months,
            'gender': self.gender,
            'weight': self.weight,
            'color': self.color,
            'description': self.description,
            'status': self.status,
            'address': self.address,
            'latitude': self.latitude,
            'longitude': self.longitude,
            'adoption_requirements': self.adoption_requirements,
            'is_featured': self.is_featured,
            'view_count': self.view_count,
            'like_count': self.like_count,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
        }

class PetImage(db.Model):
    __tablename__ = 'pet_images'
    
    id = db.Column(db.Integer, primary_key=True)
    pet_id = db.Column(db.Integer, db.ForeignKey('pets.id'), nullable=False)
    image_url = db.Column(db.String(500), nullable=False)
    thumbnail_url = db.Column(db.String(500), nullable=True)
    is_primary = db.Column(db.Boolean, default=False)
    sort_order = db.Column(db.Integer, default=0)
    caption = db.Column(db.String(500), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'pet_id': self.pet_id,
            'image_url': self.image_url,
            'thumbnail_url': self.thumbnail_url,
            'is_primary': self.is_primary,
            'sort_order': self.sort_order,
            'caption': self.caption,
        }

class PetVideo(db.Model):
    __tablename__ = 'pet_videos'
    
    id = db.Column(db.Integer, primary_key=True)
    pet_id = db.Column(db.Integer, db.ForeignKey('pets.id'), nullable=False)
    video_url = db.Column(db.String(500), nullable=False)
    thumbnail_url = db.Column(db.String(500), nullable=True)
    caption = db.Column(db.String(500), nullable=True)
    duration = db.Column(db.Integer, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'pet_id': self.pet_id,
            'video_url': self.video_url,
            'thumbnail_url': self.thumbnail_url,
            'caption': self.caption,
            'duration': self.duration,
        }

class HealthRecord(db.Model):
    __tablename__ = 'health_records'
    
    id = db.Column(db.Integer, primary_key=True)
    pet_id = db.Column(db.Integer, db.ForeignKey('pets.id'), nullable=False)
    record_type = db.Column(db.String(50), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    record_date = db.Column(db.DateTime, default=datetime.utcnow)
    next_check_date = db.Column(db.DateTime, nullable=True)
    veterinarian = db.Column(db.String(100), nullable=True)
    clinic = db.Column(db.String(200), nullable=True)
    document_url = db.Column(db.String(500), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'pet_id': self.pet_id,
            'record_type': self.record_type,
            'title': self.title,
            'description': self.description,
            'record_date': self.record_date.isoformat(),
            'next_check_date': self.next_check_date.isoformat() if self.next_check_date else None,
            'veterinarian': self.veterinarian,
            'clinic': self.clinic,
            'document_url': self.document_url,
        }

class AdoptionApplication(db.Model):
    __tablename__ = 'adoption_applications'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    pet_id = db.Column(db.Integer, db.ForeignKey('pets.id'), nullable=False)
    
    reason = db.Column(db.Text, nullable=False)
    living_situation = db.Column(db.String(200), nullable=True)
    has_pet_experience = db.Column(db.Boolean, default=False)
    pet_experience_details = db.Column(db.Text, nullable=True)
    monthly_budget = db.Column(db.Float, nullable=True)
    has_fenced_yard = db.Column(db.Boolean, default=False)
    work_schedule = db.Column(db.String(200), nullable=True)
    emergency_contact = db.Column(db.String(100), nullable=True)
    emergency_phone = db.Column(db.String(20), nullable=True)
    
    proof_documents = db.Column(db.Text, nullable=True)
    reference_name = db.Column(db.String(100), nullable=True)
    reference_phone = db.Column(db.String(20), nullable=True)
    
    status = db.Column(db.String(20), default='pending')
    admin_comment = db.Column(db.Text, nullable=True)
    processed_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    processed_at = db.Column(db.DateTime, nullable=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    status_history = db.relationship('ApplicationStatus', backref='application', lazy='dynamic', order_by='ApplicationStatus.created_at')
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'pet_id': self.pet_id,
            'pet': self.pet.to_dict() if self.pet else None,
            'reason': self.reason,
            'living_situation': self.living_situation,
            'has_pet_experience': self.has_pet_experience,
            'pet_experience_details': self.pet_experience_details,
            'monthly_budget': self.monthly_budget,
            'has_fenced_yard': self.has_fenced_yard,
            'work_schedule': self.work_schedule,
            'emergency_contact': self.emergency_contact,
            'emergency_phone': self.emergency_phone,
            'proof_documents': self.proof_documents,
            'status': self.status,
            'admin_comment': self.admin_comment,
            'processed_at': self.processed_at.isoformat() if self.processed_at else None,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
        }

class ApplicationStatus(db.Model):
    __tablename__ = 'application_status'
    
    id = db.Column(db.Integer, primary_key=True)
    application_id = db.Column(db.Integer, db.ForeignKey('adoption_applications.id'), nullable=False)
    status = db.Column(db.String(20), nullable=False)
    comment = db.Column(db.Text, nullable=True)
    changed_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'application_id': self.application_id,
            'status': self.status,
            'comment': self.comment,
            'created_at': self.created_at.isoformat(),
        }

class Notification(db.Model):
    __tablename__ = 'notifications'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=True)
    notification_type = db.Column(db.String(50), nullable=False)
    is_read = db.Column(db.Boolean, default=False)
    read_at = db.Column(db.DateTime, nullable=True)
    related_type = db.Column(db.String(50), nullable=True)
    related_id = db.Column(db.Integer, nullable=True)
    channel = db.Column(db.String(20), default='system')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'title': self.title,
            'content': self.content,
            'notification_type': self.notification_type,
            'is_read': self.is_read,
            'read_at': self.read_at.isoformat() if self.read_at else None,
            'related_type': self.related_type,
            'related_id': self.related_id,
            'channel': self.channel,
            'created_at': self.created_at.isoformat(),
        }

class CommunityPost(db.Model):
    __tablename__ = 'community_posts'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    post_type = db.Column(db.String(50), default='general')
    tags = db.Column(db.String(500), nullable=True)
    image_urls = db.Column(db.Text, nullable=True)
    view_count = db.Column(db.Integer, default=0)
    like_count = db.Column(db.Integer, default=0)
    comment_count = db.Column(db.Integer, default=0)
    is_pinned = db.Column(db.Boolean, default=False)
    is_approved = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    comments = db.relationship('Comment', backref='post', lazy='dynamic')
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'author': self.author.to_dict() if self.author else None,
            'title': self.title,
            'content': self.content,
            'post_type': self.post_type,
            'tags': self.tags.split(',') if self.tags else [],
            'image_urls': self.image_urls.split(',') if self.image_urls else [],
            'view_count': self.view_count,
            'like_count': self.like_count,
            'comment_count': self.comment_count,
            'is_pinned': self.is_pinned,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
        }

class Comment(db.Model):
    __tablename__ = 'comments'
    
    id = db.Column(db.Integer, primary_key=True)
    post_id = db.Column(db.Integer, db.ForeignKey('community_posts.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    parent_id = db.Column(db.Integer, db.ForeignKey('comments.id'), nullable=True)
    content = db.Column(db.Text, nullable=False)
    like_count = db.Column(db.Integer, default=0)
    is_approved = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    replies = db.relationship('Comment', backref=db.backref('parent', remote_side=[id]), lazy='dynamic')
    
    def to_dict(self):
        return {
            'id': self.id,
            'post_id': self.post_id,
            'user_id': self.user_id,
            'author': self.author.to_dict() if self.author else None,
            'parent_id': self.parent_id,
            'content': self.content,
            'like_count': self.like_count,
            'created_at': self.created_at.isoformat(),
        }

class Donation(db.Model):
    __tablename__ = 'donations'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    donation_type = db.Column(db.String(50), default='money')
    amount = db.Column(db.Float, nullable=True)
    item_description = db.Column(db.Text, nullable=True)
    item_value = db.Column(db.Float, nullable=True)
    donor_name = db.Column(db.String(100), nullable=True)
    donor_email = db.Column(db.String(120), nullable=True)
    donor_phone = db.Column(db.String(20), nullable=True)
    message = db.Column(db.Text, nullable=True)
    is_anonymous = db.Column(db.Boolean, default=False)
    payment_method = db.Column(db.String(50), nullable=True)
    payment_id = db.Column(db.String(255), nullable=True)
    status = db.Column(db.String(20), default='pending')
    receipt_url = db.Column(db.String(500), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'donation_type': self.donation_type,
            'amount': self.amount,
            'item_description': self.item_description,
            'item_value': self.item_value,
            'donor_name': 'Anonymous' if self.is_anonymous else self.donor_name,
            'message': self.message,
            'is_anonymous': self.is_anonymous,
            'status': self.status,
            'created_at': self.created_at.isoformat(),
        }

class Activity(db.Model):
    __tablename__ = 'activities'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    title_en = db.Column(db.String(200), nullable=True)
    title_ja = db.Column(db.String(200), nullable=True)
    description = db.Column(db.Text, nullable=True)
    description_en = db.Column(db.Text, nullable=True)
    description_ja = db.Column(db.Text, nullable=True)
    activity_type = db.Column(db.String(50), nullable=True)
    image_url = db.Column(db.String(500), nullable=True)
    start_date = db.Column(db.DateTime, nullable=False)
    end_date = db.Column(db.DateTime, nullable=False)
    location = db.Column(db.String(500), nullable=True)
    max_participants = db.Column(db.Integer, nullable=True)
    participant_count = db.Column(db.Integer, default=0)
    is_active = db.Column(db.Boolean, default=True)
    is_featured = db.Column(db.Boolean, default=False)
    view_count = db.Column(db.Integer, default=0)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self, lang='zh'):
        title = self.title
        description = self.description
        
        if lang == 'en':
            if self.title_en:
                title = self.title_en
            if self.description_en:
                description = self.description_en
        elif lang == 'ja':
            if self.title_ja:
                title = self.title_ja
            if self.description_ja:
                description = self.description_ja
        
        return {
            'id': self.id,
            'title': title,
            'description': description,
            'activity_type': self.activity_type,
            'image_url': self.image_url,
            'start_date': self.start_date.isoformat(),
            'end_date': self.end_date.isoformat(),
            'location': self.location,
            'max_participants': self.max_participants,
            'participant_count': self.participant_count,
            'is_active': self.is_active,
            'is_featured': self.is_featured,
            'view_count': self.view_count,
            'created_at': self.created_at.isoformat(),
        }

class AdminLog(db.Model):
    __tablename__ = 'admin_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    admin_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    action = db.Column(db.String(100), nullable=False)
    target_type = db.Column(db.String(50), nullable=True)
    target_id = db.Column(db.Integer, nullable=True)
    details = db.Column(db.Text, nullable=True)
    ip_address = db.Column(db.String(50), nullable=True)
    user_agent = db.Column(db.String(500), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'admin_id': self.admin_id,
            'action': self.action,
            'target_type': self.target_type,
            'target_id': self.target_id,
            'details': self.details,
            'ip_address': self.ip_address,
            'created_at': self.created_at.isoformat(),
        }
