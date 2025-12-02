from flask import Blueprint, request, jsonify
from app import db
from app.models.user import User
from app.utils.jwt_utils import generate_token, token_required

bp = Blueprint('auth', __name__, url_prefix='/api/auth')


@bp.route('/me', methods=['GET'])
@token_required
def get_current_user(user):
    """Get current authenticated user"""
    return jsonify({
        'user': user.to_dict()
    }), 200


@bp.route('/session', methods=['POST'])
def create_session():
    """
    Create a session for a user (called after TikTok OAuth)
    This creates or gets existing user and returns JWT token
    """
    data = request.json
    tiktok_user_id = data.get('tiktok_user_id')
    
    if not tiktok_user_id:
        return jsonify({'error': 'TikTok user ID required'}), 400
    
    # Find or create user
    user = User.query.filter_by(tiktok_user_id=tiktok_user_id).first()
    
    if not user:
        user = User(tiktok_user_id=tiktok_user_id)
        db.session.add(user)
        db.session.commit()
    
    # Generate JWT token
    token = generate_token(user.id)
    
    return jsonify({
        'token': token,
        'user': user.to_dict()
    }), 200

