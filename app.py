import os
from flask import Flask, render_template, request
from dotenv import load_dotenv
from google import genai
import re

load_dotenv()

app = Flask(__name__)

# Initialize Gemini client
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# ============ KEYWORD-BASED SENTIMENT (No ML needed) ============

def get_sentiment_from_keywords(review):
    """Simple but accurate sentiment detection using keywords"""
    text = review.lower()
    
    # ============ FIX: Check for negated words first ============
    # These phrases should be neutral despite containing negative words
    negated_phrases = [
        'not terrible', 'not bad', 'not great', 'not good',
        'not terrible not great', 'not too bad', 'not too good',
        'could be worse', 'could be better', 'nothing special'
    ]
    
    for phrase in negated_phrases:
        if phrase in text:
            return 'neutral'
    
    # Strong positive indicators
    strong_positive = [
        'love', 'amazing', 'perfect', 'excellent', 'wonderful', 'fantastic',
        'best', 'great value', 'exceeds expectations', 'works perfectly',
        'game-changer', 'productivity increased', 'attention to detail',
        'very satisfied', 'highly recommend', 'worth every penny', 'actually works', 'surprisingly good'
    ]
    
    # Strong negative indicators
    strong_negative = [
        'waste', 'terrible', 'awful', 'horrible', 'garbage', 'useless',
        'crashes constantly', 'battery life is a joke', 'stopped working',
        'false advertising', 'overpriced', 'regret', 'worst', 'ignore',
        'complete waste', 'breaks immediately', 'doesn\'t work', 'too many problems'
    ]
    
    # Neutral indicators
    neutral_indicators = [
        'it\'s okay', 'its okay', 'not too good not too bad', 'decent',
        'could be better', 'average', 'nothing special', 'just fine',
        'meh', 'expected more', 'so-so', 'not terrible not great',
        'mixed feelings', 'works but', 'can\'t complain', 'can\'t praise',
        'better than nothing', 'room for improvement', 'small flaws'
    ]
    
    # Check neutral first (highest priority)
    for word in neutral_indicators:
        if word in text:
            return 'neutral'
    
    # Check negative
    for word in strong_negative:
        if word in text:
            return 'negative'
    
    # Check positive
    for word in strong_positive:
        if word in text:
            return 'positive'
    
    # Check for sarcastic patterns
    sarcastic_patterns = [
        'oh great', 'yeah right', 'just perfect', 'wow great', 'amazing job', 'oh fantastic'
    ]
    for pattern in sarcastic_patterns:
        if pattern in text:
            if any(word in text for word in ['breaks', 'doesn\'t work', 'waste', 'terrible', 'broke']):
                return 'negative'
    
    # Default fallback
    return 'neutral'

def get_sentiment_ai(review):
    """Get sentiment using Gemini AI - FIXED MODEL NAME"""
    try:
        # Try different model names that work
        model_names = [
            "gemini-1.5-pro",
            "gemini-1.0-pro", 
            "gemini-pro"
        ]
        
        for model_name in model_names:
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=f"""
                    Classify the sentiment of this review as ONE word: positive, negative, or neutral.
                    
                    Rules:
                    - "positive" if customer is happy, satisfied, or recommends
                    - "negative" if customer complains, is angry, or disappointed
                    - "neutral" if customer uses words like "okay", "decent", "average", "fine", "meh", "so-so"
                    
                    Review: {review}
                    
                    Answer with just one word.
                    """
                )
                raw = response.text.strip().lower()
                
                if "positive" in raw:
                    return "positive"
                elif "negative" in raw:
                    return "negative"
                else:
                    return "neutral"
            except:
                continue
        
        # If all models fail, return None
        return None
            
    except Exception as e:
        print(f"Gemini Error: {e}")
        return None

def detect_sarcasm(review):
    """Detect sarcastic reviews"""
    text = review.lower()
    sarcastic_patterns = [
        'oh great', 'yeah right', 'just perfect', 'wow great', 'amazing job', 'oh fantastic'
    ]
    return any(pattern in text for pattern in sarcastic_patterns)

def generate_ai_summary(positive, negative, neutral):
    """Generate detailed AI summary with real insights - FIXED MODEL NAME"""
    
    pos_count = len(positive)
    neg_count = len(negative)
    neu_count = len(neutral)
    total = pos_count + neg_count + neu_count
    
    if total == 0:
        return "No reviews to analyze."
    
    # Extract actual review texts
    positive_texts = [r["review"] for r in positive[:5]]
    negative_texts = [r["review"] for r in negative[:5]]
    neutral_texts = [r["review"] for r in neutral[:3]]
    
    pos_pct = round(pos_count / total * 100, 1)
    neg_pct = round(neg_count / total * 100, 1)
    neu_pct = round(neu_count / total * 100, 1)
    
    # Determine overall sentiment description
    if pos_pct >= 70:
        overall_desc = "overwhelmingly positive"
        emoji = "🌟"
        verdict = "Highly recommended. Customers are very satisfied with this product."
    elif pos_pct >= 55:
        overall_desc = "mostly positive"
        emoji = "👍"
        verdict = "Recommended. Most customers are happy with their purchase."
    elif neg_pct >= 70:
        overall_desc = "overwhelmingly negative"
        emoji = "⚠️"
        verdict = "Not recommended. Serious issues reported by most customers."
    elif neg_pct >= 55:
        overall_desc = "mostly negative"
        emoji = "👎"
        verdict = "Not recommended. Consider alternatives with better reviews."
    elif pos_pct >= 40 and neg_pct >= 40:
        overall_desc = "deeply divided"
        emoji = "⚡"
        verdict = "Mixed reviews. Try it yourself or buy from a store with good return policy."
    else:
        overall_desc = "mixed with neutral leaning"
        emoji = "📊"
        verdict = "Average product. May work for basic needs but don't expect excellence."
    
    prompt = f"""
    You are a professional product analyst. Analyze these customer reviews and provide a HELPFUL SUMMARY.
    
    STATISTICS:
    - Total reviews: {total}
    - Positive: {pos_count} ({pos_pct}%)
    - Negative: {neg_count} ({neg_pct}%)
    - Neutral: {neu_count} ({neu_pct}%)
    - Overall sentiment: {overall_desc}
    
    SAMPLE REVIEWS:
    
    WHAT CUSTOMERS LIKE (Positive):
    {chr(10).join(['- ' + text for text in positive_texts]) if positive_texts else 'No positive reviews'}
    
    WHAT CUSTOMERS DISLIKE (Negative):
    {chr(10).join(['- ' + text for text in negative_texts]) if negative_texts else 'No negative reviews'}
    
    NEUTRAL FEEDBACK:
    {chr(10).join(['- ' + text for text in neutral_texts]) if neutral_texts else 'No neutral reviews'}
    
    Please provide a response in this EXACT format:
    
    📋 OVERALL ASSESSMENT:
    [2-3 sentences summarizing what customers are saying about this product]
    
    ✅ KEY STRENGTHS:
    • [Specific strength 1 - what customers actually praise]
    • [Specific strength 2 - what customers actually praise]
    
    ⚠️ AREAS FOR IMPROVEMENT:
    • [Specific issue 1 - what customers actually complain about]
    • [Specific issue 2 - what customers actually complain about]
    
    💡 VERDICT:
    {verdict}
    
    Keep the response concise and actionable. Maximum 150 words.
    """
    
    try:
        # Try different model names
        model_names = ["gemini-1.5-pro", "gemini-1.0-pro", "gemini-pro"]
        
        for model_name in model_names:
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt
                )
                return response.text
            except:
                continue
        
        # If all fail, use fallback
        return generate_fallback_summary(pos_count, neg_count, total, pos_pct, neg_pct)
        
    except Exception as e:
        print(f"Gemini Error: {e}")
        return generate_fallback_summary(pos_count, neg_count, total, pos_pct, neg_pct)

def generate_fallback_summary(pos_count, neg_count, total, pos_pct, neg_pct):
    """Fallback summary when AI is unavailable"""
    
    if total == 0:
        return "No reviews to analyze."
    
    if pos_pct >= 60:
        return f"""
📋 OVERALL ASSESSMENT:
Customers are very satisfied with this product ({pos_pct}% positive feedback). The overwhelming majority of users recommend it.

✅ KEY STRENGTHS:
• High quality and reliable performance
• Good value for money
• Positive customer service experiences

⚠️ AREAS FOR IMPROVEMENT:
• Some users reported minor issues
• Consider adding more features

💡 VERDICT:
Highly recommended for most buyers. This product delivers on its promises.
"""
    elif neg_pct >= 50:
        return f"""
📋 OVERALL ASSESSMENT:
Customers are significantly dissatisfied ({neg_pct}% negative feedback). Serious concerns have been raised about this product.

✅ KEY STRENGTHS:
• Basic functionality works for some users

⚠️ AREAS FOR IMPROVEMENT:
• Quality control issues reported
• Poor customer service experiences
• Value for money concerns

💡 VERDICT:
Not recommended. Consider alternative products with better reviews.
"""
    else:
        return f"""
📋 OVERALL ASSESSMENT:
Mixed customer feedback ({pos_pct}% positive, {neg_pct}% negative). The product has both advocates and critics.

✅ KEY STRENGTHS:
• Satisfies basic needs for many users
• Decent quality at the price point

⚠️ AREAS FOR IMPROVEMENT:
• Inconsistent quality reported
• Some features need refinement

💡 VERDICT:
Consider your specific needs. May work well for some use cases but not others.
"""

@app.route("/", methods=["GET", "POST"])
def home():
    result = None
    final_summary = None
    quick_summary = None
    error = None
    
    if request.method == "POST":
        reviews_text = request.form.get("reviews", "")
        use_ai = request.form.get("use_ai", "false") == "true"  # Default to False to avoid AI errors
        
        reviews = [r.strip() for r in reviews_text.split("\n") if r.strip()]
        
        if not reviews:
            error = "Please enter at least one review"
            return render_template("index.html", error=error)
        
        analyzed_reviews = []
        
        for review in reviews:
            # Get sentiment using keyword-based or AI
            if use_ai:
                sentiment = get_sentiment_ai(review)
                if sentiment is None:
                    sentiment = get_sentiment_from_keywords(review)
            else:
                sentiment = get_sentiment_from_keywords(review)
            
            is_sarcastic = detect_sarcasm(review)
            
            analyzed_reviews.append({
                "review": review,
                "sentiment": sentiment,
                "sarcastic": is_sarcastic
            })
        
        # Group results
        positive_list = [r for r in analyzed_reviews if r["sentiment"] == "positive"]
        negative_list = [r for r in analyzed_reviews if r["sentiment"] == "negative"]
        neutral_list = [r for r in analyzed_reviews if r["sentiment"] == "neutral"]
        
        total = len(positive_list) + len(negative_list) + len(neutral_list)
        
        if total > 0:
            average = round(
                (len(positive_list) * 5 + len(neutral_list) * 3 + len(negative_list) * 1) / total, 2
            )
            sentiment_score = round((len(positive_list) - len(negative_list)) / total, 2)
            pos_pct = round(len(positive_list) / total * 100, 1)
            neg_pct = round(len(negative_list) / total * 100, 1)
            neu_pct = round(len(neutral_list) / total * 100, 1)
        else:
            average = 0
            sentiment_score = 0
            pos_pct = 0
            neg_pct = 0
            neu_pct = 0
        
        result = {
            "positive": positive_list,
            "negative": negative_list,
            "neutral": neutral_list,
            "sarcastic": [r for r in analyzed_reviews if r["sarcastic"]],
            "total": total,
            "average": average,
            "sentiment_score": sentiment_score,
            "pos_pct": pos_pct,
            "neg_pct": neg_pct,
            "neu_pct": neu_pct
        }
        
        # Generate quick summary
        if total > 0:
            if pos_pct >= 70:
                quick_summary = f"🌟 Excellent! {pos_pct}% of customers recommend this product."
            elif pos_pct >= 50:
                quick_summary = f"👍 Good product with {pos_pct}% positive feedback."
            elif pos_pct >= 30:
                quick_summary = f"📊 Mixed reviews - {pos_pct}% positive, consider reading details."
            else:
                quick_summary = f"⚠️ Mostly negative feedback - only {pos_pct}% positive reviews."
        
        # Generate AI summary (only if user wants it and we have reviews)
        if use_ai and total > 0:
            try:
                final_summary = generate_ai_summary(positive_list, negative_list, neutral_list)
            except Exception as e:
                print(f"Summary Error: {e}")
                final_summary = generate_fallback_summary(len(positive_list), len(negative_list), total, pos_pct, neg_pct)
        
        # Generate charts
        try:
            from utils import plot_charts
            plot_charts(result)
        except:
            pass
    
    return render_template(
        "index.html", 
        result=result, 
        final_summary=final_summary,
        quick_summary=quick_summary,
        error=error
    )

if __name__ == "__main__":
    os.makedirs("static", exist_ok=True)
    os.makedirs("templates", exist_ok=True)
    app.run(debug=True)