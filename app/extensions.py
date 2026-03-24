from flask_pymongo import PyMongo
from flask_bcrypt import Bcrypt
from flask_jwt_extended import JWTManager
from flask_mail import Mail

from app.models.detector import FakeNewsDetector
from app.models.model_manager import ModelManager
from app.services.sentiment_analyzer import SentimentAnalyzer
from app.services.source_analyzer import SourceAnalyzer

mongo = PyMongo()
bcrypt = Bcrypt()
jwt = JWTManager()
mail = Mail()

# Analysis Tools
detector = FakeNewsDetector()
model_manager = ModelManager()
sentiment_analyzer = SentimentAnalyzer()
source_analyzer = SourceAnalyzer()
