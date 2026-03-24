from flask import Flask, jsonify
from flask_cors import CORS
import certifi
from app.config import Config
from app.extensions import mongo, bcrypt, jwt, mail

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    # Enable CORS
    CORS(app)
    
    # Initialize Extensions with App
    if app.config.get('MONGO_URI') and 'mongodb+srv' in app.config['MONGO_URI']:
        app.config['MONGO_CONNECT_OPTIONS'] = {'tlsCAFile': certifi.where()}
        
    mongo.init_app(app)
    bcrypt.init_app(app)
    jwt.init_app(app)
    mail.init_app(app)
    
    # Verify Connection and Database
    with app.app_context():
        try:
            # Load ML Model
            from app.extensions import model_manager
            model_manager.load_saved_model()
            
            # This triggers the initialization and checks if the db attribute is populated
            if mongo.db is not None:
                print(f"✅ MongoDB Database '{mongo.db.name}' initialized successfully.")
            else:
                print("❌ ERROR: mongo.db is still None after init_app!")
        except Exception as e:
            print(f"❌ Initialization Error: {e}")
    
    # Register Blueprints
    from app.routes.auth_routes import auth_bp
    from app.routes.admin_routes import admin_bp
    from app.routes.user_routes import user_bp
    from app.routes.analysis_routes import analysis_bp
    
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(admin_bp, url_prefix='/api/admin')
    app.register_blueprint(user_bp, url_prefix='/api/user')
    app.register_blueprint(analysis_bp, url_prefix='/api/analysis')
    
    # Base route
    @app.route('/')
    def index():
        return jsonify({
            'message': 'Truth nEt Backend API',
            'status': 'Running',
            'version': '1.0.0'
        })

    return app
