import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os
import pandas as pd

def detect_sarcasm(text):
    """Enhanced sarcasm detection"""
    if not text:
        return False
    
    text = text.lower()
    
    sarcasm_patterns = [
        "wow great", "just perfect", "yeah right", "oh great",
        "as if", "amazing job", "brilliant", "fantastic",
        "what a great", "so happy", "love it when"
    ]
    
    negation_words = ["not", "no", "never", "nothing", "nowhere"]
    positive_words = ["good", "great", "awesome", "amazing", "perfect", "nice", "love"]
    
    if any(pattern in text for pattern in sarcasm_patterns):
        if "great product" in text and not any(neg in text for neg in negation_words):
            return False
        return True
    
    for neg in negation_words:
        for pos in positive_words:
            if f"{neg} {pos}" in text:
                return True
    
    if text.count('!') > 2 or (text.isupper() and len(text) > 20):
        return True
    
    return False

def plot_charts(result):
    """Generate and save visualization charts"""
    os.makedirs("static", exist_ok=True)
    
    labels = ['Positive', 'Negative', 'Neutral']
    sizes = [
        len(result.get("positive", [])),
        len(result.get("negative", [])),
        len(result.get("neutral", []))
    ]
    colors = ['#2ecc71', '#e74c3c', '#f39c12']
    
    if sum(sizes) == 0:
        return
    
    # Bar Chart
    plt.figure(figsize=(10, 6))
    bars = plt.bar(labels, sizes, color=colors, alpha=0.8)
    plt.title('Sentiment Distribution', fontsize=14, fontweight='bold')
    plt.xlabel('Sentiment', fontsize=12)
    plt.ylabel('Number of Reviews', fontsize=12)
    
    for bar, size in zip(bars, sizes):
        if size > 0:
            plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
                     str(size), ha='center', va='bottom', fontweight='bold')
    
    plt.tight_layout()
    plt.savefig("static/bar_chart.png", dpi=100, bbox_inches='tight')
    plt.close()
    
    # Pie Chart
    plt.figure(figsize=(8, 8))
    plt.pie(sizes, labels=labels, colors=colors, autopct='%1.1f%%', startangle=90)
    plt.title('Sentiment Share', fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.savefig("static/pie_chart.png", dpi=100, bbox_inches='tight')
    plt.close()

def generate_report(result, filename="sentiment_report.txt"):
    """Generate a text report"""
    with open(filename, 'w', encoding='utf-8') as f:
        f.write("="*60 + "\n")
        f.write("SENTIMENT ANALYSIS REPORT\n")
        f.write("="*60 + "\n\n")
        f.write(f"Total Reviews: {result.get('total', 0)}\n")
        f.write(f"Average Rating: {result.get('average', 0)}/5\n")
        f.write(f"Sentiment Score: {result.get('sentiment_score', 0)}\n\n")
        f.write(f"Positive: {len(result.get('positive', []))}\n")
        f.write(f"Negative: {len(result.get('negative', []))}\n")
        f.write(f"Neutral: {len(result.get('neutral', []))}\n")
        f.write(f"Sarcastic: {len(result.get('sarcastic', []))}\n")
    
    print(f"📄 Report saved to {filename}")