from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime

from app import db
from app.models import (
    CommunityPost, Comment, User, Notification
)

community_bp = Blueprint('community', __name__)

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

@community_bp.route('/posts', methods=['GET'])
def get_posts():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    post_type = request.args.get('post_type')
    tag = request.args.get('tag')
    search = request.args.get('search')
    user_id = request.args.get('user_id', type=int)
    
    query = CommunityPost.query.filter_by(is_approved=True)
    
    if post_type:
        query = query.filter_by(post_type=post_type)
    
    if tag:
        query = query.filter(CommunityPost.tags.contains(tag))
    
    if search:
        query = query.filter(
            db.or_(
                CommunityPost.title.contains(search),
                CommunityPost.content.contains(search)
            )
        )
    
    if user_id:
        query = query.filter_by(user_id=user_id)
    
    query = query.order_by(
        CommunityPost.is_pinned.desc(),
        CommunityPost.created_at.desc()
    )
    
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    
    posts = []
    for post in pagination.items:
        post_dict = post.to_dict()
        if post.author:
            post_dict['author'] = {
                'id': post.author.id,
                'username': post.author.username,
                'avatar': post.author.profile.avatar if post.author.profile else None
            }
        posts.append(post_dict)
    
    return jsonify({
        'posts': posts,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    }), 200

@community_bp.route('/posts/<int:post_id>', methods=['GET'])
def get_post_detail(post_id):
    post = CommunityPost.query.filter_by(id=post_id, is_approved=True).first()
    
    if not post:
        return jsonify({'error': 'Post not found'}), 404
    
    post.view_count += 1
    db.session.commit()
    
    post_dict = post.to_dict()
    if post.author:
        post_dict['author'] = {
            'id': post.author.id,
            'username': post.author.username,
            'avatar': post.author.profile.avatar if post.author.profile else None
        }
    
    comments = Comment.query.filter_by(post_id=post_id, parent_id=None, is_approved=True).order_by(
        Comment.created_at.desc()
    ).limit(50).all()
    
    comments_list = []
    for comment in comments:
        comment_dict = comment.to_dict()
        if comment.author:
            comment_dict['author'] = {
                'id': comment.author.id,
                'username': comment.author.username,
                'avatar': comment.author.profile.avatar if comment.author.profile else None
            }
        
        replies = Comment.query.filter_by(parent_id=comment.id, is_approved=True).order_by(
            Comment.created_at
        ).limit(20).all()
        comment_dict['replies'] = [r.to_dict() for r in replies]
        
        comments_list.append(comment_dict)
    
    return jsonify({
        'post': post_dict,
        'comments': comments_list
    }), 200

@community_bp.route('/posts', methods=['POST'])
@jwt_required()
def create_post():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    data = request.get_json()
    
    required_fields = ['title', 'content']
    for field in required_fields:
        if not data.get(field):
            return jsonify({'error': f'{field} is required'}), 400
    
    tags = data.get('tags', [])
    if isinstance(tags, list):
        tags = ','.join(tags)
    
    image_urls = data.get('image_urls', [])
    if isinstance(image_urls, list):
        image_urls = ','.join(image_urls)
    
    post = CommunityPost(
        user_id=user_id,
        title=data['title'],
        content=data['content'],
        post_type=data.get('post_type', 'general'),
        tags=tags,
        image_urls=image_urls
    )
    
    db.session.add(post)
    db.session.commit()
    
    return jsonify({
        'message': 'Post created successfully',
        'post': post.to_dict()
    }), 201

@community_bp.route('/posts/<int:post_id>', methods=['PUT'])
@jwt_required()
def update_post(post_id):
    user_id = get_jwt_identity()
    post = CommunityPost.query.get(post_id)
    
    if not post:
        return jsonify({'error': 'Post not found'}), 404
    
    if post.user_id != user_id:
        return jsonify({'error': 'Access denied'}), 403
    
    data = request.get_json()
    
    if 'title' in data:
        post.title = data['title']
    
    if 'content' in data:
        post.content = data['content']
    
    if 'tags' in data:
        tags = data['tags']
        if isinstance(tags, list):
            tags = ','.join(tags)
        post.tags = tags
    
    if 'image_urls' in data:
        image_urls = data['image_urls']
        if isinstance(image_urls, list):
            image_urls = ','.join(image_urls)
        post.image_urls = image_urls
    
    post.updated_at = datetime.utcnow()
    db.session.commit()
    
    return jsonify({
        'message': 'Post updated successfully',
        'post': post.to_dict()
    }), 200

@community_bp.route('/posts/<int:post_id>', methods=['DELETE'])
@jwt_required()
def delete_post(post_id):
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    post = CommunityPost.query.get(post_id)
    
    if not post:
        return jsonify({'error': 'Post not found'}), 404
    
    if post.user_id != user_id and not user.is_admin:
        return jsonify({'error': 'Access denied'}), 403
    
    Comment.query.filter_by(post_id=post_id).delete()
    
    db.session.delete(post)
    db.session.commit()
    
    return jsonify({
        'message': 'Post deleted successfully'
    }), 200

@community_bp.route('/posts/<int:post_id>/like', methods=['POST'])
@jwt_required()
def like_post(post_id):
    post = CommunityPost.query.get(post_id)
    
    if not post:
        return jsonify({'error': 'Post not found'}), 404
    
    post.like_count += 1
    db.session.commit()
    
    return jsonify({
        'message': 'Like added successfully',
        'like_count': post.like_count
    }), 200

@community_bp.route('/posts/<int:post_id>/comments', methods=['POST'])
@jwt_required()
def create_comment(post_id):
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    post = CommunityPost.query.get(post_id)
    if not post:
        return jsonify({'error': 'Post not found'}), 404
    
    data = request.get_json()
    
    if not data.get('content'):
        return jsonify({'error': 'Content is required'}), 400
    
    parent_id = data.get('parent_id')
    if parent_id:
        parent_comment = Comment.query.get(parent_id)
        if not parent_comment or parent_comment.post_id != post_id:
            return jsonify({'error': 'Invalid parent comment'}), 400
    
    comment = Comment(
        post_id=post_id,
        user_id=user_id,
        parent_id=parent_id,
        content=data['content']
    )
    
    db.session.add(comment)
    db.session.flush()
    
    post.comment_count += 1
    
    db.session.commit()
    
    if post.user_id != user_id:
        create_notification(
            user_id=post.user_id,
            title='收到新评论',
            content=f'用户 "{user.username}" 评论了您的帖子 "{post.title}"',
            notification_type='community',
            related_type='post',
            related_id=post_id
        )
    
    comment_dict = comment.to_dict()
    comment_dict['author'] = {
        'id': user.id,
        'username': user.username,
        'avatar': user.profile.avatar if user.profile else None
    }
    
    return jsonify({
        'message': 'Comment created successfully',
        'comment': comment_dict
    }), 201

@community_bp.route('/comments/<int:comment_id>/like', methods=['POST'])
@jwt_required()
def like_comment(comment_id):
    comment = Comment.query.get(comment_id)
    
    if not comment:
        return jsonify({'error': 'Comment not found'}), 404
    
    comment.like_count += 1
    db.session.commit()
    
    return jsonify({
        'message': 'Like added successfully',
        'like_count': comment.like_count
    }), 200

@community_bp.route('/comments/<int:comment_id>', methods=['DELETE'])
@jwt_required()
def delete_comment(comment_id):
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    comment = Comment.query.get(comment_id)
    
    if not comment:
        return jsonify({'error': 'Comment not found'}), 404
    
    if comment.user_id != user_id and not user.is_admin:
        return jsonify({'error': 'Access denied'}), 403
    
    post = CommunityPost.query.get(comment.post_id)
    if post:
        post.comment_count -= 1
    
    Comment.query.filter_by(parent_id=comment_id).delete()
    
    db.session.delete(comment)
    db.session.commit()
    
    return jsonify({
        'message': 'Comment deleted successfully'
    }), 200

@community_bp.route('/my-posts', methods=['GET'])
@jwt_required()
def get_my_posts():
    user_id = get_jwt_identity()
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    pagination = CommunityPost.query.filter_by(user_id=user_id).order_by(
        CommunityPost.created_at.desc()
    ).paginate(page=page, per_page=per_page, error_out=False)
    
    posts = [post.to_dict() for post in pagination.items]
    
    return jsonify({
        'posts': posts,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    }), 200

@community_bp.route('/tags', methods=['GET'])
def get_popular_tags():
    tags_result = db.session.query(CommunityPost.tags).filter(
        CommunityPost.tags.isnot(None),
        CommunityPost.is_approved == True
    ).all()
    
    all_tags = []
    for row in tags_result:
        if row[0]:
            tags = row[0].split(',')
            all_tags.extend([t.strip() for t in tags if t.strip()])
    
    from collections import Counter
    tag_counts = Counter(all_tags)
    
    popular_tags = [
        {'tag': tag, 'count': count}
        for tag, count in tag_counts.most_common(20)
    ]
    
    return jsonify({
        'popular_tags': popular_tags
    }), 200
