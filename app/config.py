import os
from datetime import timedelta
from dotenv import load_dotenv

# Find .env in the parent directory of this file (server root)
basedir = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(os.path.dirname(basedir), '.env'))

class Config:
    # Flask
    SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'truth-net-tactical-secret-2024')
    DEBUG = os.getenv('DEBUG', 'True').lower() == 'true'
    HOST = os.getenv('HOST', '0.0.0.0')
    PORT = int(os.getenv('PORT', 5000))
    YEAR = "2024"
    
    # MongoDB
    MONGO_URI = os.getenv('MONGO_URI')
    
    # JWT
    JWT_SECRET_KEY = SECRET_KEY
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)
    
    # Mail settings
    MAIL_SERVER = os.getenv('MAIL_SERVER', 'smtp.gmail.com')
    MAIL_PORT = int(os.getenv('MAIL_PORT', 587))
    MAIL_USE_TLS = os.getenv('MAIL_USE_TLS', 'True').lower() == 'true'
    MAIL_USERNAME = os.getenv('MAIL_USERNAME', '')
    MAIL_PASSWORD = os.getenv('MAIL_PASSWORD', '')
    MAIL_DEFAULT_SENDER = os.getenv('MAIL_DEFAULT_SENDER', '')

    # Analysis Paths
    MODEL_PATH = os.path.join(os.path.dirname(basedir), 'models_data', 'model.pkl')
    VECTORIZER_PATH = os.path.join(os.path.dirname(basedir), 'models_data', 'vectorizer.pkl')
    TRUE_DATA_PATH = os.path.join(os.path.dirname(basedir), 'models_data', 'data', 'True.csv')
    FAKE_DATA_PATH = os.path.join(os.path.dirname(basedir), 'models_data', 'data', 'Fake.csv')

    # ML Parameters
    TFIDF_MAX_FEATURES = int(os.getenv('TFIDF_MAX_FEATURES', 3000))
    RF_N_ESTIMATORS = int(os.getenv('RF_N_ESTIMATORS', 100))
    RF_MAX_DEPTH = int(os.getenv('RF_MAX_DEPTH', 15))
    ML_WEIGHT = float(os.getenv('ML_WEIGHT', 0.6))
    RULE_WEIGHT = float(os.getenv('RULE_WEIGHT', 0.4))
    FAKE_THRESHOLD = float(os.getenv('FAKE_THRESHOLD', 0.65))
    REAL_THRESHOLD = float(os.getenv('REAL_THRESHOLD', 0.35))

    # Domain Intelligence
    RELIABLE_DOMAINS = [
        'reuters.com', 'apnews.com', 'bbc.com', 'nytimes.com',
        'theguardian.com', 'washingtonpost.com', 'wsj.com',
        'npr.org', 'ap.org', 'bloomberg.com'
    ]
    UNRELIABLE_DOMAINS = [
        'infowars.com', 'naturalnews.com', 'beforeitsnews.com',
        'worldtruth.tv', 'humansarefree.com', 'yournewswire.com'
    ]
