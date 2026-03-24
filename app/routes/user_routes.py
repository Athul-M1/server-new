from flask import Blueprint, jsonify
from flask_jwt_extended import get_jwt_identity
from app.utils.auth_decorators import auth_required
from bson import ObjectId
from app.extensions import mongo

user_bp = Blueprint('user', __name__)

@user_bp.route('/profile', methods=['GET'])
@auth_required
def get_profile():
    user_id = get_jwt_identity()
    
    user = mongo.db.users.find_one({'_id': ObjectId(user_id)}, {'password': 0})
    if user:
        user['_id'] = str(user['_id'])
        if user.get('createdAt'):
            user['createdAt'] = user['createdAt'].isoformat()
        return jsonify(user), 200
    return jsonify({'error': 'User not found'}), 404
