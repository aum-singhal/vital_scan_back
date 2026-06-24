import pandas as pd
import numpy as np
import xgboost as xgb
import pickle
import os
from sklearn.utils.class_weight import compute_sample_weight

MODEL_PATH = os.path.join(os.path.dirname(__file__), "risk_model.pkl")
_model = None

def load_model():
    global _model
    if not os.path.exists(MODEL_PATH):
        raise RuntimeError(f"Model file not found: {MODEL_PATH}")
    with open(MODEL_PATH, "rb") as f:
        _model = pickle.load(f)

def train_risk_model():
    """Trains an XGBoost risk model on synthetic data and saves it to a .pkl file."""
    np.random.seed(42)
    
    n_samples = 1000
    
    # 0 = healthy adult (low risk)
    healthy_features = pd.DataFrame({
        "hr_mean_7d": np.random.uniform(0.2, 0.4, 400),
        "hr_std_7d": np.random.uniform(0.0, 0.1, 400),
        "spo2_mean_7d": np.random.uniform(0.8, 1.0, 400),
        "sleep_avg_7d": np.random.uniform(0.7, 1.0, 400),
        "steps_avg_7d": np.random.uniform(0.6, 1.0, 400),
        "activity_trend": np.random.uniform(-0.1, 0.1, 400),
        "hr_spike": np.zeros(400),
        "spo2_drop": np.zeros(400),
        "sleep_deficit": np.zeros(400)
    })
    healthy_labels = np.zeros(400)
    
    # 1 = sedentary lifestyle, poor sleep pattern (medium risk)
    medium_features = pd.DataFrame({
        "hr_mean_7d": np.random.uniform(0.3, 0.5, 300),
        "hr_std_7d": np.random.uniform(0.1, 0.2, 300),
        "spo2_mean_7d": np.random.uniform(0.7, 0.9, 300),
        "sleep_avg_7d": np.random.uniform(0.2, 0.5, 300),
        "steps_avg_7d": np.random.uniform(0.1, 0.4, 300),
        "activity_trend": np.random.uniform(-0.3, 0.0, 300),
        "hr_spike": np.random.choice([0, 1], p=[0.8, 0.2], size=300),
        "spo2_drop": np.zeros(300),
        "sleep_deficit": np.random.choice([0, 1], p=[0.2, 0.8], size=300)
    })
    medium_labels = np.ones(300)
    
    # 2 = elevated resting HR, low SpO2 trend (high risk)
    high_features = pd.DataFrame({
        "hr_mean_7d": np.random.uniform(0.5, 0.9, 300),
        "hr_std_7d": np.random.uniform(0.2, 0.4, 300),
        "spo2_mean_7d": np.random.uniform(0.4, 0.7, 300),
        "sleep_avg_7d": np.random.uniform(0.1, 0.6, 300),
        "steps_avg_7d": np.random.uniform(0.0, 0.3, 300),
        "activity_trend": np.random.uniform(-0.5, 0.1, 300),
        "hr_spike": np.random.choice([0, 1], p=[0.1, 0.9], size=300),
        "spo2_drop": np.random.choice([0, 1], p=[0.1, 0.9], size=300),
        "sleep_deficit": np.random.choice([0, 1], p=[0.4, 0.6], size=300)
    })
    high_labels = np.full(300, 2)
    
    X = pd.concat([healthy_features, medium_features, high_features], ignore_index=True)
    y = np.concatenate([healthy_labels, medium_labels, high_labels])
    
    sample_weights = compute_sample_weight(class_weight='balanced', y=y)
    
    model = xgb.XGBClassifier(
        objective='multi:softprob',
        num_class=3,
        eval_metric='mlogloss',
        seed=42
    )
    
    feature_cols = [
        "hr_mean_7d", "hr_std_7d", "spo2_mean_7d", "sleep_avg_7d", 
        "steps_avg_7d", "activity_trend", "hr_spike", "spo2_drop", "sleep_deficit"
    ]
    
    X = X[feature_cols]
    model.fit(X, y, sample_weight=sample_weights)
    
    with open(MODEL_PATH, "wb") as f:
        pickle.dump(model, f)
        
def predict_risk(feature_vector: pd.DataFrame) -> dict:
    global _model
    if _model is None:
        raise RuntimeError("Model is not loaded. Call load_model() first.")
        
    feature_cols = [
        "hr_mean_7d", "hr_std_7d", "spo2_mean_7d", "sleep_avg_7d", 
        "steps_avg_7d", "activity_trend", "hr_spike", "spo2_drop", "sleep_deficit"
    ]
    
    X = feature_vector[feature_cols]
    
    probs = _model.predict_proba(X)[0]
    pred_class = int(np.argmax(probs))
    confidence_score = float(probs[pred_class])
    
    risk_mapping = {0: "low", 1: "medium", 2: "high"}
    risk_level = risk_mapping[pred_class]
    
    factors = []
    if X.iloc[0]["hr_spike"] == 1:
        factors.append("Elevated resting heart rate detected")
    if X.iloc[0]["spo2_drop"] == 1:
        factors.append("Low oxygen saturation levels observed")
    if X.iloc[0]["sleep_deficit"] == 1:
        factors.append("Consistent sleep deficit")
    if X.iloc[0]["steps_avg_7d"] < 0.3:
        factors.append("Low average activity level")
        
    if not factors:
        factors.append("Overall vitals appear normal")
        
    return {
        "risk_level": risk_level,
        "confidence_score": confidence_score,
        "contributing_factors": factors
    }
