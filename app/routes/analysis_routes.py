from flask import Blueprint, request, jsonify
from flask_jwt_extended import get_jwt_identity
from app.extensions import detector, model_manager, sentiment_analyzer, source_analyzer, mongo
from app.config import Config
from app.utils.auth_decorators import auth_required
from bson import ObjectId
from datetime import datetime

analysis_bp = Blueprint('analysis', __name__)

@analysis_bp.route('/analyze', methods=['POST'])
@auth_required
def analyze():
    """Main endpoint for news analysis"""
    try:
        data = request.json
        if not data:
            return jsonify({'error': 'No data provided'}), 400
            
        text = data.get('text', '').strip()
        url = data.get('url', '').strip()
        
        if not text:
            return jsonify({'error': 'No text provided for analysis'}), 400
            
        # 1. ML Prediction
        ml_prob = model_manager.predict(text)
        
        # 2. Rule-based Analysis
        features = detector.extract_text_features(text)
        features['raw_text'] = text # Pass raw text for gibberish check
        rule_prob = detector.calculate_rule_score(features) / 100
        
        # 3. Combine results
        # If model is not trained, use rule-based exclusively
        if model_manager.model_trained:
            final_prob = (ml_prob * Config.ML_WEIGHT) + (rule_prob * Config.RULE_WEIGHT)
        else:
            final_prob = rule_prob
            
        # 4. Sentiment and Source
        sentiment = sentiment_analyzer.analyze(text)
        source_quality = source_analyzer.analyze(url)
        
        # 5. Formulate response with refined thresholds
        # Using thresholds defined in .env / Config
        if detector._is_gibberish(text):
            prediction = "Unclear"
            final_prob = 0.50 # Neutral
        elif final_prob >= Config.FAKE_THRESHOLD:
            prediction = "Fake"
        elif final_prob <= Config.REAL_THRESHOLD:
            prediction = "Real"
        else:
            prediction = "Unclear"
        
        # Confidence logic: Higher as we move away from 0.5
        dist = abs(final_prob - 0.5)
        # Scale 0-0.5 to 0-100%
        confidence = int((dist / 0.5) * 100)
        
        # Ensure confidence is visible for Unclear too
        if prediction == "Unclear":
             confidence = max(confidence, 15) # Minimum confidence for unclear
        
        # Credibility is inverse of final_prob
        credibility = int((1 - final_prob) * 100)
        
        # 6. Save to DB
        try:
            user_id = get_jwt_identity()
            
            # A. Save to User's personal history (for fast UI recall)
            history_entry = {
                "id": str(ObjectId()),
                "text": text[:200] + ("..." if len(text) > 200 else ""),
                "result": prediction,
                "confidence": f"{max(1, min(99, confidence))}%",
                "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "sentiment": sentiment
            }
            
            mongo.db.users.update_one(
                {"_id": ObjectId(user_id)},
                {"$push": {"history": {"$each": [history_entry], "$position": 0, "$slice": 50}}}
            )

            # B. Save to Master global 'analyses' collection
            mongo.db.analyses.insert_one({
                "userId": ObjectId(user_id),
                "text": text,
                "url": url,
                "prediction": prediction,
                "confidence": confidence,
                "credibility": credibility,
                "sentiment": sentiment,
                "sourceQuality": source_quality,
                "ml_score": ml_prob,
                "rule_score": rule_prob,
                "timestamp": datetime.now()
            })
        except Exception as e:
            print(f"Error storing scan to DB: {e}")

        return jsonify({
            "prediction": prediction,
            "confidence": max(1, min(99, confidence)),
            "credibility": max(1, min(99, credibility)),
            "sentiment": sentiment,
            "sourceQuality": source_quality,
            "analysis_details": {
                "ml_score": round(ml_prob, 4),
                "rule_score": round(rule_prob, 4),
                "final_prob": round(final_prob, 4)
            }
        }), 200
        
    except Exception as e:
        print(f"Analysis error: {e}")
        return jsonify({'error': str(e)}), 500

@analysis_bp.route('/train', methods=['POST'])
def train():
    """Trigger model training"""
    success = model_manager.train_model()
    if success:
        return jsonify({'message': 'Model trained successfully'}), 200
    return jsonify({'error': 'Training failed'}), 500
