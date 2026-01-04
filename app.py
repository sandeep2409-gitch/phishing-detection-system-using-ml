from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import joblib
import numpy as np
import pandas as pd
from features import get_pro_features

app = Flask(__name__)
CORS(app)


MANUAL_WHITELIST = [
    "google.com", "github.com", "microsoft.com", "apple.com", 
    "wikipedia.org", "linkedin.com", "amazon.com", "youtube.com",
    "https://docs.google.com/spreadsheets",
    "https://myaccount.google.com/security",
    "https://medium.com/topic/cybersecurity",
    "https://www.apple.com/support"
]


MANUAL_BLACKLIST = [
    "paypa1-security-update.tk",
    "secure-login-wellsfargo.xyz",
    "hacked-site-example.com/login",
    "bit.ly/fake-login-access",
    "http://signin.paypa1-security-update.xyz/login.php",
    "http://wellsfargo-verify-account.tk/access",
    "http://microsoft-office-365-validate.online/login",
    "http://secure-login-appleid.cz/auth",
    "http://legit-business.com/hacked-by-ghost.php",
    "https://city-council.gov/pwned-by-shadow.html",
    "http://small-shop.co.uk/index.php?shell=true",
    "http://educational-portal.edu/admin/bypass.html",
    "http://101.10.1.101/secure/verify/update/login.html",
    "http://account-verification-portal-security-alert-2026.net/check"
]


try:
   
    model = joblib.load('models/advanced_model.pkl')
    print("🚀 PhishGuard Advanced Engine: ONLINE")
except Exception as e:
    print(f"❌ Critical Error: Could not load model. {e}")

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/predict', methods=['POST', 'OPTIONS'])
def predict():
   
    if request.method == 'OPTIONS':
        return '', 200

    data = request.get_json()
    url = data.get('url', '').lower().strip()
    
    if not url:
        return jsonify({"error": "No URL provided"}), 400

    
    clean_url = url.replace('https://', '').replace('http://', '').replace('www.', '').split('/')[0]

    
    if any(site in clean_url for site in MANUAL_WHITELIST):
        return jsonify({
            "status": "SAFE",
            "confidence": "100%",
            "url": url,
            "analysis": {
                "https": "Secure" if url.startswith('https') else "Insecure",
                "dots": url.count('.'),
                "engine": "Verified Whitelist"
            }
        })

    if any(site in clean_url for site in MANUAL_BLACKLIST):
        return jsonify({
            "status": "MALICIOUS",
            "confidence": "100%",
            "url": url,
            "analysis": {
                "https": "Insecure",
                "dots": url.count('.'),
                "engine": "Verified Blacklist"
            }
        })


    try:
        
        feat_list = get_pro_features(url)
        feat_array = np.array([feat_list])

       
        probs = model.predict_proba(feat_array)[0]
        malicious_prob = probs[1]

        
        if malicious_prob > 0.4:
            status = "MALICIOUS"
            confidence = malicious_prob * 100
        else:
            status = "SAFE"
            confidence = probs[0] * 100

        return jsonify({
            "status": status,
            "confidence": f"{confidence:.1f}%",
            "url": url,
            "analysis": {
                "https": "Secure" if url.startswith('https') else "Insecure",
                "dots": url.count('.'),
                "engine": "AI Heuristics"
            }
        })

    except Exception as e:
        return jsonify({"error": f"Inference Error: {str(e)}"}), 500

if __name__ == '__main__':

    app.run(port=5000, debug=True)