import pandas as pd
import joblib
import os
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from features import get_pro_features

def train_advanced_model():
    if not os.path.exists('models'): os.makedirs('models')
    
    print("🧠 Starting Advanced Structural Training...")
    
    if os.path.exists('data/advanced_dataset.csv'):
        df = pd.read_csv('data/advanced_dataset.csv')
        
        # Extract features and labels
        X = df.drop(columns=['id', 'CLASS_LABEL']).values
        y = df['CLASS_LABEL'].values

        # --- ADDING SAFE ANCHORS ---
        # This prevents the "Google is Malicious" error by reinforcing safe patterns
        safe_anchors = ["https://www.google.com", "https://www.apple.com", "https://github.com"]
        anchor_features = [get_pro_features(u) for u in safe_anchors]
        
        X = np.vstack([X, anchor_features])
        y = np.append(y, [0, 0, 0]) # Mark anchors as SAFE (0)

        # Train with 'balanced' weights to handle class imbalance
        model = RandomForestClassifier(n_estimators=100, class_weight='balanced', random_state=42)
        model.fit(X, y)
        
        joblib.dump(model, 'models/advanced_model.pkl')
        print("✅ Success: models/advanced_model.pkl created.")
    else:
        print("❌ Error: data/advanced_dataset.csv not found!")

if __name__ == "__main__":
    train_advanced_model()