import joblib
import os
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from app.config import Config
import re

class ModelManager:
    """Manages ML model training, loading, and prediction"""
    
    def __init__(self):
        self.model = None
        self.vectorizer = None
        self.model_trained = False
    
    def _clean_text(self, text: str) -> str:
        """Basic text cleaning for better modeling"""
        text = text.lower()
        text = re.sub(r'\[.*?\]', '', text)
        text = re.sub(r'https?://\S+|www\.\S+', '', text)
        text = re.sub(r'<.*?>+', '', text)
        text = re.sub(r'\n', '', text)
        text = re.sub(r'\w*\d\w*', '', text)
        return text

    def load_saved_model(self) -> bool:
        """Load previously trained model"""
        try:
            if (os.path.exists(Config.MODEL_PATH) and 
                os.path.exists(Config.VECTORIZER_PATH)):
                print("📦 Loading saved model...")
                self.model = joblib.load(Config.MODEL_PATH)
                self.vectorizer = joblib.load(Config.VECTORIZER_PATH)
                self.model_trained = True
                print("✅ Model loaded successfully!")
                return True
        except Exception as e:
            print(f"⚠️ Could not load saved model: {e}")
        
        return False
    
    def train_model(self) -> bool:
        """Train model from CSV files"""
        try:
            print("📊 Loading datasets for training...")
            if not os.path.exists(Config.TRUE_DATA_PATH) or not os.path.exists(Config.FAKE_DATA_PATH):
                print(f"❌ Dataset not found at {Config.TRUE_DATA_PATH}")
                return False

            true_df = pd.read_csv(Config.TRUE_DATA_PATH)
            fake_df = pd.read_csv(Config.FAKE_DATA_PATH)
            
            text_column = 'text'
            for col in ['text', 'content', 'article']:
                if col in true_df.columns:
                    text_column = col
                    break
            
            true_df['label'] = 0
            fake_df['label'] = 1
            
            df = pd.concat([true_df[[text_column, 'label']], 
                           fake_df[[text_column, 'label']]], ignore_index=True)
            df = df.dropna()
            
            print("🧹 Cleaning data...")
            df[text_column] = df[text_column].apply(self._clean_text)
            
            df = df.sample(frac=1, random_state=42).reset_index(drop=True)
            
            X = df[text_column]
            y = df['label']
            
            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
            
            print("🧪 Vectorizing text (Unigrams & Bigrams)...")
            self.vectorizer = TfidfVectorizer(
                stop_words='english', 
                max_df=0.7, 
                ngram_range=(1, 2),
                max_features=Config.TFIDF_MAX_FEATURES
            )
            X_train_vec = self.vectorizer.fit_transform(X_train)
            
            print("🧠 Training Random Forest Classifier...")
            self.model = RandomForestClassifier(
                n_estimators=Config.RF_N_ESTIMATORS, 
                max_depth=Config.RF_MAX_DEPTH, 
                random_state=42
            )
            self.model.fit(X_train_vec, y_train)
            
            # Save the model
            os.makedirs(os.path.dirname(Config.MODEL_PATH), exist_ok=True)
            joblib.dump(self.model, Config.MODEL_PATH)
            joblib.dump(self.vectorizer, Config.VECTORIZER_PATH)
            
            self.model_trained = True
            print("✨ Model training complete!")
            return True
        except Exception as e:
            print(f"❌ Training error: {str(e)}")
            import traceback
            traceback.print_exc()
            return False
    
    def predict(self, text: str) -> float:
        """Predict fake probability (0-1)"""
        if not self.model_trained or not self.model or not self.vectorizer:
            return 0.5
        
        try:
            cleaned_text = self._clean_text(text)
            text_vec = self.vectorizer.transform([cleaned_text])
            
            probabilities = self.model.predict_proba(text_vec)[0]
            if len(probabilities) >= 2:
                probability = float(probabilities[1])
            else:
                probability = 0.5
            
            return probability
        except Exception as e:
            print(f"ML prediction error: {e}")
            return 0.5
