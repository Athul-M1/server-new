from datetime import datetime, timedelta

class User:
    @staticmethod
    def create_user_doc(name, email, hashed_password, role='user'):
        return {
            'name': name,
            'email': email,
            'password': hashed_password,
            'role': role,
            'isVerified': False,
            'isBlocked': False,
            'createdAt': datetime.utcnow(),
            'otp': None,
            'otpExpiry': None
        }

    @staticmethod
    def set_otp(otp):
        return {
            'otp': otp,
            'otpExpiry': datetime.utcnow() + timedelta(minutes=5)
        }
