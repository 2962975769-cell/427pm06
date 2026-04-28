from app import create_app, db
from app.models import (
    User, UserProfile, PetCategory, Pet, PetImage, HealthRecord,
    AdoptionApplication, Notification, CommunityPost, Donation, Activity
)
import os
from datetime import datetime, timedelta

app = create_app(os.getenv('FLASK_ENV', 'development'))

@app.shell_context_processor
def make_shell_context():
    return {
        'db': db,
        'User': User,
        'UserProfile': UserProfile,
        'PetCategory': PetCategory,
        'Pet': Pet,
        'PetImage': PetImage,
        'HealthRecord': HealthRecord,
        'AdoptionApplication': AdoptionApplication,
        'Notification': Notification,
        'CommunityPost': CommunityPost,
        'Donation': Donation,
        'Activity': Activity
    }

@app.cli.command('init-db')
def init_db():
    db.create_all()
    print('Database initialized!')

@app.cli.command('seed-data')
def seed_data():
    if PetCategory.query.count() == 0:
        categories = [
            PetCategory(name='狗', name_en='Dog', name_ja='犬', description='可爱的狗狗们', sort_order=1),
            PetCategory(name='猫', name_en='Cat', name_ja='猫', description='可爱的猫咪们', sort_order=2),
            PetCategory(name='兔子', name_en='Rabbit', name_ja='ウサギ', description='可爱的兔子们', sort_order=3),
            PetCategory(name='鸟类', name_en='Bird', name_ja='鳥', description='可爱的鸟类', sort_order=4),
            PetCategory(name='其他', name_en='Other', name_ja='その他', description='其他小动物', sort_order=5),
        ]
        for cat in categories:
            db.session.add(cat)
        db.session.commit()
        print('Categories seeded!')
    
    if User.query.filter_by(is_admin=True).count() == 0:
        admin = User(
            username='admin',
            email='admin@petadoption.com',
            is_admin=True,
            is_verified=True
        )
        admin.set_password('Admin123!')
        db.session.add(admin)
        db.session.flush()
        
        admin_profile = UserProfile(
            user_id=admin.id,
            real_name='系统管理员',
            id_verified=True,
            verification_status='approved'
        )
        db.session.add(admin_profile)
        db.session.commit()
        print('Admin user created! Username: admin, Password: Admin123!')
    
    if Pet.query.count() == 0:
        dog_cat = PetCategory.query.filter_by(name='狗').first()
        cat_cat = PetCategory.query.filter_by(name='猫').first()
        
        pets = [
            Pet(
                name='小黄',
                category_id=dog_cat.id,
                breed='金毛寻回犬',
                age='2岁',
                age_months=24,
                gender='公',
                weight=25.5,
                color='金色',
                description='小黄是一只非常温顺的金毛，性格开朗，喜欢与人互动。他已经完成了基础训练，懂得坐下、握手等基本指令。',
                status='available',
                address='北京市朝阳区救助站',
                latitude=39.9042,
                longitude=116.4074,
                adoption_requirements='有稳定住所，有养犬经验优先，需要定期回访。',
                is_featured=True,
                view_count=156,
                like_count=42
            ),
            Pet(
                name='小白',
                category_id=cat_cat.id,
                breed='英国短毛猫',
                age='1岁',
                age_months=12,
                gender='母',
                weight=4.2,
                color='白色',
                description='小白是一只安静的英短母猫，喜欢独处但也会撒娇。她已绝育，定期接种疫苗。',
                status='available',
                address='北京市海淀区救助站',
                latitude=39.9542,
                longitude=116.3374,
                adoption_requirements='有养猫经验，家中无其他宠物优先。',
                is_featured=True,
                view_count=234,
                like_count=67
            ),
            Pet(
                name='旺财',
                category_id=dog_cat.id,
                breed='中华田园犬',
                age='3岁',
                age_months=36,
                gender='公',
                weight=18.0,
                color='黄色',
                description='旺财是一只聪明的土狗，非常忠诚。他曾是流浪狗，被救助后表现非常好。',
                status='available',
                address='北京市丰台区救助站',
                latitude=39.8642,
                longitude=116.2874,
                adoption_requirements='有爱心，能够给予足够的关爱和陪伴。',
                is_featured=False,
                view_count=89,
                like_count=23
            ),
            Pet(
                name='花花',
                category_id=cat_cat.id,
                breed='橘猫',
                age='6个月',
                age_months=6,
                gender='公',
                weight=2.5,
                color='橘色',
                description='花花是一只活泼的小橘猫，非常粘人，喜欢玩逗猫棒。他正在等待一个温暖的家。',
                status='available',
                address='北京市西城区救助站',
                latitude=39.9142,
                longitude=116.3674,
                adoption_requirements='有耐心，能够照顾小猫长大。',
                is_featured=True,
                view_count=312,
                like_count=89
            )
        ]
        
        for pet in pets:
            db.session.add(pet)
        
        db.session.commit()
        
        for i, pet in enumerate(Pet.query.all()):
            image_urls = [
                'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=cute%20golden%20retriever%20dog%20smiling%20portrait&image_size=square_hd',
                'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=adorable%20british%20shorthair%20cat%20white%20fur%20portrait&image_size=square_hd',
                'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=friendly%20chinese%20rural%20dog%20yellow%20fur%20portrait&image_size=square_hd',
                'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=playful%20orange%20tabby%20kitten%20portrait&image_size=square_hd'
            ]
            
            image = PetImage(
                pet_id=pet.id,
                image_url=image_urls[i % len(image_urls)],
                is_primary=True,
                sort_order=0,
                caption=f'{pet.name}的照片'
            )
            db.session.add(image)
        
        db.session.commit()
        
        health_records = [
            HealthRecord(
                pet_id=1,
                record_type='vaccination',
                title='狂犬疫苗接种',
                description='定期狂犬疫苗接种',
                record_date=datetime.utcnow() - timedelta(days=30),
                next_check_date=datetime.utcnow() + timedelta(days=335),
                veterinarian='张医生',
                clinic='爱心宠物医院'
            ),
            HealthRecord(
                pet_id=1,
                record_type='checkup',
                title='年度体检',
                description='身体健康，体重正常',
                record_date=datetime.utcnow() - timedelta(days=60),
                veterinarian='李医生',
                clinic='阳光宠物医院'
            ),
            HealthRecord(
                pet_id=2,
                record_type='vaccination',
                title='猫三联疫苗',
                description='完成猫三联疫苗接种',
                record_date=datetime.utcnow() - timedelta(days=45),
                next_check_date=datetime.utcnow() + timedelta(days=320),
                veterinarian='王医生',
                clinic='宠物健康中心'
            ),
            HealthRecord(
                pet_id=2,
                record_type='surgery',
                title='绝育手术',
                description='已完成绝育手术，恢复良好',
                record_date=datetime.utcnow() - timedelta(days=90),
                veterinarian='刘医生',
                clinic='专业宠物医院'
            )
        ]
        
        for record in health_records:
            db.session.add(record)
        
        db.session.commit()
        print('Pets seeded!')
    
    if Activity.query.count() == 0:
        activities = [
            Activity(
                title='周末领养日',
                title_en='Weekend Adoption Day',
                title_ja='週末里親デー',
                description='每周六下午在朝阳公园举办领养日活动，欢迎前来与可爱的宠物们互动！',
                activity_type='adoption_event',
                image_url='https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=outdoor%20pet%20adoption%20event%20with%20happy%20people%20and%20dogs&image_size=landscape_16_9',
                start_date=datetime.utcnow() + timedelta(days=5),
                end_date=datetime.utcnow() + timedelta(days=5, hours=4),
                location='北京市朝阳公园南门广场',
                max_participants=100,
                participant_count=0,
                is_active=True,
                is_featured=True
            ),
            Activity(
                title='宠物护理讲座',
                title_en='Pet Care Workshop',
                title_ja='ペットケア講座',
                description='专业兽医为您讲解宠物日常护理知识，包括饮食、健康、行为训练等内容。',
                activity_type='workshop',
                image_url='https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=veterinarian%20giving%20pet%20care%20presentation%20workshop&image_size=landscape_16_9',
                start_date=datetime.utcnow() + timedelta(days=10),
                end_date=datetime.utcnow() + timedelta(days=10, hours=2),
                location='北京市海淀区社区中心',
                max_participants=50,
                participant_count=12,
                is_active=True,
                is_featured=True
            ),
            Activity(
                title='志愿者招募',
                title_en='Volunteer Recruitment',
                title_ja='ボランティア募集',
                description='加入我们的志愿者团队，帮助照顾流浪动物，参与领养活动，为公益事业贡献力量！',
                activity_type='volunteer',
                image_url='https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=group%20of%20volunteers%20with%20dogs%20at%20animal%20shelter&image_size=landscape_16_9',
                start_date=datetime.utcnow(),
                end_date=datetime.utcnow() + timedelta(days=365),
                location='全市各救助站',
                is_active=True,
                is_featured=False
            )
        ]
        
        for activity in activities:
            db.session.add(activity)
        
        db.session.commit()
        print('Activities seeded!')
    
    print('Sample data seeding completed!')

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
