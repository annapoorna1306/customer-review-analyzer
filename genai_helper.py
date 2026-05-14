from google import genai
import os
from dotenv import load_dotenv

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

def generate_final_summary(positive, negative, neutral):
    """
    Generate a comprehensive AI summary based on ALL reviews
    """
    pos_count = len(positive)
    neg_count = len(negative)
    neu_count = len(neutral)
    total = pos_count + neg_count + neu_count
    
    if total == 0:
        return "No reviews to analyze."
    
    # Extract key phrases from each category
    positive_reviews = [r["review"] for r in positive[:5]]  # Top 5 positive
    negative_reviews = [r["review"] for r in negative[:5]]  # Top 5 negative
    neutral_reviews = [r["review"] for r in neutral[:3]]    # Top 3 neutral
    
    # Calculate percentages
    pos_pct = (pos_count / total) * 100
    neg_pct = (neg_count / total) * 100
    neu_pct = (neu_count / total) * 100
    
    # Determine overall sentiment
    if pos_pct > 60:
        overall = " overwhelmingly positive"
    elif neg_pct > 40:
        overall = " predominantly negative"
    elif pos_pct > 40 and neg_pct > 30:
        overall = " mixed"
    else:
        overall = " generally neutral"
    
    prompt = f"""
    You are a professional product analyst. Based on {total} customer reviews, provide a FINAL SUMMARY.
    
    📊 STATISTICS:
    - Positive: {pos_count} ({pos_pct:.1f}%)
    - Negative: {neg_count} ({neg_pct:.1f}%)
    - Neutral: {neu_count} ({neu_pct:.1f}%)
    - Overall Sentiment: {overall}
    
    📝 SAMPLE REVIEWS:
    
    ✅ POSITIVE (What customers like):
    {chr(10).join(['- ' + text for text in positive_reviews]) if positive_reviews else 'None'}
    
    ❌ NEGATIVE (What customers dislike):
    {chr(10).join(['- ' + text for text in negative_reviews]) if negative_reviews else 'None'}
    
    ⚪ NEUTRAL (Mixed feedback):
    {chr(10).join(['- ' + text for text in neutral_reviews]) if neutral_reviews else 'None'}
    
    Please provide a FINAL SUMMARY in this exact format:
    
    📋 FINAL ASSESSMENT:
    [2-3 sentences summarizing overall product reception]
    
    ✅ KEY STRENGTHS:
    • [Strength 1 - from positive reviews]
    • [Strength 2 - from positive reviews]
    • [Strength 3 - from positive reviews]
    
    ⚠️ AREAS FOR IMPROVEMENT:
    • [Issue 1 - from negative reviews]
    • [Issue 2 - from negative reviews]
    
    💡 RECOMMENDATION:
    [1-2 sentences with actionable advice for potential buyers]
    
    Keep the response concise and professional. Maximum 200 words.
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
        
        return generate_fallback_summary(pos_count, neg_count, total, pos_pct, neg_pct)
        
    except Exception as e:
        print(f"Gemini Summary Error: {e}")
        return generate_fallback_summary(pos_count, neg_count, total, pos_pct, neg_pct)

def generate_fallback_summary(pos_count, neg_count, total, pos_pct, neg_pct):
    """Fallback summary when AI is unavailable"""
    
    if total == 0:
        return "No reviews to analyze."
    
    # Determine overall sentiment
    if pos_pct > 60:
        assessment = f"✅ OVERALL: Customers are very satisfied ({pos_pct:.0f}% positive). This product is highly recommended based on customer feedback."
        strengths = "• Quality and performance meet expectations\n• Customers report good value for money"
        issues = "• Minor complaints about specific aspects"
        recommendation = "Recommended for most buyers, especially those prioritizing quality."
        
    elif neg_pct > 40:
        assessment = f"⚠️ OVERALL: Significant negative feedback ({neg_pct:.0f}% negative). Customers report serious issues with this product."
        strengths = "• Some customers find it acceptable for basic use"
        issues = "• Quality concerns reported\n• Performance issues mentioned\n• Value for money questioned"
        recommendation = "Consider alternatives or wait for improved version. Read detailed reviews before purchasing."
        
    else:
        assessment = f"📊 OVERALL: Mixed customer feedback. {pos_pct:.0f}% positive, {neg_pct:.0f}% negative. Product has both advocates and critics."
        strengths = "• Satisfies some customers' needs\n• Decent quality for the price"
        issues = "• Inconsistent quality reported\n• Mixed experiences with performance"
        recommendation = "Consider your specific needs and budget. May work well for some use cases but not others."
    
    return f"""
📋 FINAL ASSESSMENT:
{assessment}

✅ KEY STRENGTHS:
{strengths}

⚠️ AREAS FOR IMPROVEMENT:
{issues}

💡 RECOMMENDATION:
{recommendation}
"""

def generate_quick_summary(positive, negative, neutral):
    """Generate a quick one-line summary"""
    pos_count = len(positive)
    neg_count = len(negative)
    total = pos_count + neg_count + len(neutral)
    
    if total == 0:
        return "No reviews available"
    
    pos_pct = (pos_count / total) * 100
    
    if pos_pct >= 70:
        return f"🌟 Excellent! {pos_pct:.0f}% of customers recommend this product."
    elif pos_pct >= 50:
        return f"👍 Good product with {pos_pct:.0f}% positive feedback."
    elif pos_pct >= 30:
        return f"📊 Mixed reviews - {pos_pct:.0f}% positive, consider reading details."
    else:
        return f"⚠️ Mostly negative feedback - only {pos_pct:.0f}% positive reviews."