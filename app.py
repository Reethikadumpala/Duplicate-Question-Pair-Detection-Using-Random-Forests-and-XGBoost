from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import re
from fuzzywuzzy import fuzz
from nltk.corpus import stopwords
import nltk

# Download stopwords if not already present
try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

app = Flask(__name__, static_folder='.')
CORS(app)

STOP_WORDS = set(stopwords.words('english'))

def preprocess_text(text):
    # Remove non-alphanumeric chars and lowercase
    text = re.sub(r'[^\w\s]', '', text).lower().strip()
    # Filter stopwords
    words = [w for w in text.split() if w not in STOP_WORDS]
    return " ".join(words)

def get_common_words(q1, q2):
    w1 = set(q1.split())
    w2 = set(q2.split())    
    return len(w1 & w2)

def get_total_words(q1, q2):
    w1 = set(q1.split())
    w2 = set(q2.split())    
    return (len(w1) + len(w2))

def feature_extraction(q1, q2):
    # NLP Preprocessing (filtering stopwords)
    clean_q1 = preprocess_text(q1)
    clean_q2 = preprocess_text(q2)
    
    # NLP Features
    common_word_count = get_common_words(clean_q1, clean_q2)
    total_word_count = get_total_words(clean_q1, clean_q2)
    word_share = common_word_count / (total_word_count + 1e-6)
    
    # Fuzzy Features (using original text for better context)
    f_ratio = fuzz.ratio(q1, q2)
    f_partial = fuzz.partial_ratio(q1, q2)
    f_token_set = fuzz.token_set_ratio(q1, q2)
    f_token_sort = fuzz.token_sort_ratio(q1, q2)
    
    # Length features
    diff_len = abs(len(q1) - len(q2))
    
    return {
        "word_share": word_share,
        "fuzz_ratio": f_ratio,
        "fuzz_partial_ratio": f_partial,
        "fuzz_token_set_ratio": f_token_set,
        "fuzz_token_sort_ratio": f_token_sort,
        "diff_len": diff_len
    }

def simulate_prediction(features):
    # Weighted average of features to simulate an ensemble model
    score = (features['word_share'] * 0.4 + 
             (features['fuzz_ratio'] / 100.0) * 0.2 + 
             (features['fuzz_token_set_ratio'] / 100.0) * 0.4)
    
    is_duplicate = score > 0.6
    confidence = score * 100
    
    # Generate Reasoning
    reasons: list[str] = []
    if features['word_share'] > 0.5:
        share_pct = int(features['word_share'] * 100)
        reasons.append(f"High word overlap ({share_pct}% words shared).")
    if features['fuzz_token_set_ratio'] > 85:
        reasons.append("Words appear in similar contexts/sets.")
    if features['fuzz_ratio'] > 80:
        reasons.append("High character-level similarity.")
    if features['diff_len'] < 5:
        reasons.append("Sentences have almost identical lengths.")
        
    reason_str = " ".join(reasons) if reasons else "Partial keyword matching and structural similarity detected."
    
    return is_duplicate, confidence, reason_str

@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/<path:path>')
def static_files(path):
    return send_from_directory('.', path)

@app.route('/favicon.ico')
def favicon():
    return '', 204

@app.route('/predict', methods=['POST'])
def predict():
    try:
        data = request.json
        q1 = data.get('question1', '')
        q2 = data.get('question2', '')
        
        if not q1 or not q2:
            return jsonify({"error": "Both questions are required"}), 400
        
        features = feature_extraction(q1, q2)
        is_duplicate, confidence, reasoning = simulate_prediction(features)
        
        # Simulate Random Forest vs XGBoost confidence spikes
        rf_score = confidence - 1.5
        xgb_score = confidence + 2.5 if is_duplicate else confidence - 4.0
        
        return jsonify({
            "is_duplicate": bool(is_duplicate),
            "confidence": round(min(confidence, 100), 2),
            "rf_score": round(min(max(rf_score, 0), 100), 2),
            "xgb_score": round(min(max(xgb_score, 0), 100), 2),
            "features": features,
            "reasoning": reasoning
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    # Using port 5000 as requested
    app.run(debug=True, port=5000)
