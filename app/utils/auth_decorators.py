from functools import wraps
from flask import jsonify
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
from bson import ObjectId
from app.extensions import mongo

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            verify_jwt_in_request()
            user_id = get_jwt_identity()
            
            user = mongo.db.users.find_one({'_id': ObjectId(user_id)})
            
            if not user or user.get('role') != 'admin':
                return jsonify({'error': 'Admin access required'}), 403
            
            # Check if blocked
            if user.get('isBlocked', False):
                return jsonify({'error': 'Account is blocked'}), 403
                
            return f(*args, **kwargs)
        except Exception as e:
            return jsonify({'error': 'Authentication failed', 'msg': str(e)}), 401
    return decorated_function

def auth_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            verify_jwt_in_request()
            user_id = get_jwt_identity()
            
            user = mongo.db.users.find_one({'_id': ObjectId(user_id)}, {'password': 0})
            
            if not user:
                return jsonify({'error': 'User not found'}), 404
                
            if user.get('isBlocked', False):
                return jsonify({'error': 'Account is blocked'}), 403
            
            return f(*args, **kwargs)
        except Exception as e:
            return jsonify({'error': 'Authentication failed', 'msg': str(e)}), 401
    return decorated_function
