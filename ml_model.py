# ml_model.py - UPDATE this file
import pickle
import os
import re

class MLAnalyzer:
    """ML Model for sentiment analysis"""
    
    def __init__(self, model_path="models/sentiment_model.pkl"):
        self.model_path = model_path
        self.pipeline = None
        self.load_model()
    
    def load_model(self):
        """Load pre-trained model from disk"""
        if os.path.exists(self.model_path):
            try:
                with open(self.model_path, 'rb') as f:
                    self.pipeline = pickle.load(f)
                print("✅ ML Model loaded successfully")
                return True
            except Exception as e:
                print(f"⚠️ Error loading model: {e}")
                self.pipeline = None
                return False
        else:
            print("⚠️ No trained model found. Run train_model.py first.")
            self.pipeline = None
            return False
    
    def predict(self, text):
        """Predict sentiment for a single review"""
        if not text or len(text.strip()) < 3 or self.pipeline is None:
            return 'neutral'
        
        # Clean text
        cleaned = re.sub(r'[^a-zA-Z\s]', '', text.lower())
        
        try:
            return self.pipeline.predict([cleaned])[0]
        except Exception as e:
            print(f"Prediction error: {e}")
            return 'neutral'
    
    def predict_with_confidence(self, text):
        """Predict sentiment with confidence score"""
        if not text or self.pipeline is None:
            return 'neutral', 0.0
        
        cleaned = re.sub(r'[^a-zA-Z\s]', '', text.lower())
        
        try:
            pred = self.pipeline.predict([cleaned])[0]
            proba = self.pipeline.predict_proba([cleaned])[0]
            confidence = max(proba)
            return pred, confidence
        except:
            return 'neutral', 0.0
    
    def predict_batch(self, texts):
        """Predict sentiment for multiple reviews"""
        return [self.predict(text) for text in texts]