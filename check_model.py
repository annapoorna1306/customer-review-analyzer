# check_model.py
import pandas as pd
from ml_model import MLAnalyzer

def check_training_data():
    """Analyze your dataset to see what the model is learning"""
    
    print("=" * 60)
    print("📊 ANALYZING TRAINING DATA")
    print("=" * 60)
    
    # Load your training data
    df = pd.read_csv('reviews.csv')
    
    print(f"\n📈 Total reviews: {len(df)}")
    print(f"\nRating distribution:")
    print(df['Rating'].value_counts().sort_index())
    
    # Check how rating 3 (neutral) reviews actually look
    print("\n📝 Sample of Rating 3 (Should be NEUTRAL) reviews:")
    neutral_reviews = df[df['Rating'] == 3]['Review Text'].dropna().head(10)
    for i, review in enumerate(neutral_reviews, 1):
        print(f"   {i}. {review[:80]}...")
    
    # Check how rating 5 (positive) reviews actually look
    print("\n👍 Sample of Rating 5 (Should be POSITIVE) reviews:")
    positive_reviews = df[df['Rating'] == 5]['Review Text'].dropna().head(5)
    for i, review in enumerate(positive_reviews, 1):
        print(f"   {i}. {review[:80]}...")
    
    # Check how rating 1 (negative) reviews actually look
    print("\n👎 Sample of Rating 1 (Should be NEGATIVE) reviews:")
    negative_reviews = df[df['Rating'] == 1]['Review Text'].dropna().head(5)
    for i, review in enumerate(negative_reviews, 1):
        print(f"   {i}. {review[:80]}...")
    
    print("\n" + "=" * 60)
    print("💡 If Rating 3 reviews sound NEGATIVE, that's the problem!")
    print("=" * 60)

if __name__ == "__main__":
    check_training_data()