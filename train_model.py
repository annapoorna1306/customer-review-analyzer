# train_model.py - REPLACE with this
import pandas as pd
import pickle
import os
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split

def improved_sentiment_label(row):
    """Better sentiment labeling using rating AND text"""
    rating = row['Rating']
    text = str(row['Review Text']) if pd.notna(row['Review Text']) else ""
    text_lower = text.lower()
    
    # Strong indicators override rating
    strong_positive = ['love', 'amazing', 'great', 'perfect', 'excellent', 'best']
    strong_negative = ['waste', 'terrible', 'awful', 'horrible', 'broken', 'crashes']
    neutral_words = ['okay', 'decent', 'average', 'fine', 'so-so', 'meh']
    
    for word in strong_positive:
        if word in text_lower:
            return 'positive'
    for word in strong_negative:
        if word in text_lower:
            return 'negative'
    for word in neutral_words:
        if word in text_lower:
            return 'neutral'
    
    # Fallback to rating
    if rating >= 4:
        return 'positive'
    elif rating <= 2:
        return 'negative'
    else:
        return 'neutral'

def clean_text(text):
    text = text.lower()
    text = re.sub(r'[^a-zA-Z\s]', '', text)
    return text

def train_model():
    print("📊 Loading dataset...")
    df = pd.read_csv('reviews.csv')
    df = df.dropna(subset=['Review Text'])
    df = df[df['Review Text'].str.len() > 20]
    
    df['sentiment'] = df.apply(improved_sentiment_label, axis=1)
    df['clean_text'] = df['Review Text'].apply(clean_text)
    
    print(f"   Positive: {len(df[df['sentiment'] == 'positive'])}")
    print(f"   Negative: {len(df[df['sentiment'] == 'negative'])}")
    print(f"   Neutral: {len(df[df['sentiment'] == 'neutral'])}")
    
    X = df['clean_text'].values
    y = df['sentiment'].values
    
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    
    pipeline = Pipeline([
        ('tfidf', TfidfVectorizer(max_features=5000, ngram_range=(1, 2))),
        ('clf', LogisticRegression(C=1.0, max_iter=1000))
    ])
    
    print("🔄 Training model...")
    pipeline.fit(X_train, y_train)
    
    # Test on problem cases
    print("\n🧪 Testing:")
    test_reviews = [
        "Great value for money. The quality exceeds expectations.",
        "The app crashes constantly and the battery life is a joke.",
        "It's okay, not too good not too bad.",
    ]
    
    for review in test_reviews:
        cleaned = clean_text(review)
        pred = pipeline.predict([cleaned])[0]
        print(f"   '{review[:40]}...' → {pred}")
    
    os.makedirs('models', exist_ok=True)
    with open('models/sentiment_model.pkl', 'wb') as f:
        pickle.dump(pipeline, f)
    
    print("\n✅ Model saved to 'models/sentiment_model.pkl'")

if __name__ == "__main__":
    train_model()