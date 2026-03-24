from flask import Blueprint, request, jsonify
from flask_bcrypt import Bcrypt
from flask_jwt_extended import create_access_token
from app.models.user_model import User
from app.utils.otp_generator import generate_otp
from app.utils.email_service import send_otp_email
from datetime import datetime
from bson import ObjectId
from app.extensions import mongo, mail, bcrypt

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['POST'])
def register():
    try:
        data = request.json
        
        if mongo.db is None:
            return jsonify({'error': 'Database connection not initialized. Please check your MONGO_URI in .env (make sure it includes a database name).'}), 500
            
        if mongo.db.users.find_one({'email': data['email']}):
            return jsonify({'error': 'Email already exists'}), 400
            
        hashed_password = bcrypt.generate_password_hash(data['password']).decode('utf-8')
        otp = generate_otp()
        
        user_doc = User.create_user_doc(data['name'], data['email'], hashed_password, data.get('role', 'user'))
        user_doc.update(User.set_otp(otp))
        
        mongo.db.users.insert_one(user_doc)
        
        success, err_msg = send_otp_email(mail, data['email'], otp, "registration")
        if success:
            return jsonify({'message': 'Registration successful. Please check your email for OTP.'}), 201
        else:
            return jsonify({'error': f'Failed to send OTP email: {err_msg}'}), 500
    except Exception as e:
        return jsonify({'error': f'Registration failed: {str(e)}'}), 500

@auth_bp.route('/verify-otp', methods=['POST'])
def verify_otp():
    try:
        data = request.json
        
        user = mongo.db.users.find_one({'email': data['email']})
        if not user:
            return jsonify({'error': 'User not found'}), 404
            
        if user.get('otp') == data['otp'] and user.get('otpExpiry') > datetime.utcnow():
            mongo.db.users.update_one(
                {'email': data['email']},
                {'$set': {'isVerified': True}, '$unset': {'otp': "", 'otpExpiry': ""}}
            )
            return jsonify({'message': 'Account verified successfully!'}), 200
        else:
            return jsonify({'error': 'Invalid or expired OTP'}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    try:
        data = request.json
        
        user = mongo.db.users.find_one({'email': data['email']})
        if user and bcrypt.check_password_hash(user['password'], data['password']):
            if not user.get('isVerified'):
                return jsonify({'error': 'Please verify your account first'}), 403
            if user.get('isBlocked'):
                return jsonify({'error': 'Account is blocked'}), 403
                
            token = create_access_token(identity=str(user['_id']))
            return jsonify({
                'access_token': token,
                'user': {
                    'id': str(user['_id']),
                    'name': user['name'],
                    'role': user['role']
                }
            }), 200
        return jsonify({'error': 'Invalid credentials'}), 401
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/forgot-password', methods=['POST'])
def forgot_password():
    try:
        data = request.json
        
        email = data.get('email')
        user = mongo.db.users.find_one({'email': email})
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
            
        otp = generate_otp()
        mongo.db.users.update_one(
            {'email': email},
            {'$set': User.set_otp(otp)}
        )
        
        success, err_msg = send_otp_email(mail, email, otp, "reset")
        if success:
            return jsonify({'message': 'Reset OTP sent to your email.'}), 200
        else:
            return jsonify({'error': f'Failed to send email: {err_msg}'}), 500
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/reset-password', methods=['POST'])
def reset_password():
    try:
        data = request.json # email, otp, new_password
        
        user = mongo.db.users.find_one({'email': data['email']})
        if not user:
            return jsonify({'error': 'User not found'}), 404
            
        if user.get('otp') == data['otp'] and user.get('otpExpiry') > datetime.utcnow():
            hashed_password = bcrypt.generate_password_hash(data['new_password']).decode('utf-8')
            mongo.db.users.update_one(
                {'email': data['email']},
                {'$set': {'password': hashed_password}, '$unset': {'otp': "", 'otpExpiry': ""}}
            )
            return jsonify({'message': 'Password reset successful!'}), 200
        else:
            return jsonify({'error': 'Invalid or expired OTP'}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500
