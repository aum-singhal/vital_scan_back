from core.database import get_service_supabase
from datetime import datetime, timedelta
import torch

from models.vitals_preprocessor import preprocess_vitals
from models.feature_engineer import engineer_features
from models.risk_model import predict_risk
from models.pattern_model import predict_pattern
from services.recommendation_engine import generate_recommendations
from services.recommendation_filter import filter_recommendations

def fetch_vitals_for_user(user_id: str, days: int = 7):
    db = get_service_supabase()
    start_time = datetime.utcnow() - timedelta(days=days)
    
    response = db.table("vitals").select("*") \
        .eq("user_id", user_id) \
        .gte("timestamp", start_time.isoformat()) \
        .execute()
    
    return response.data

def run_risk_analysis(vitals_data):
    df, meta = preprocess_vitals(vitals_data)
    features = engineer_features(df, meta)
    risk = predict_risk(features)
    return risk

def run_pattern_analysis(vitals_data):
    df, meta = preprocess_vitals(vitals_data)
    
    expected_cols = ["hr", "spo2", "steps", "sleep_score", "body_fat_pct", "muscle_mass_kg", "calories"]
    
    if df.empty:
        seq = torch.zeros(168, 7)
    else:
        tensor_data = torch.tensor(df[expected_cols].values, dtype=torch.float32)
        if len(tensor_data) >= 168:
            seq = tensor_data[-168:]
        else:
            pad = torch.zeros(168 - len(tensor_data), 7)
            seq = torch.cat([pad, tensor_data])
            
    pattern = predict_pattern(seq)
    return pattern

def run_recommendations(risk_output, pattern_output, user_profile):
    raw_recs = generate_recommendations(risk_output, pattern_output, user_profile)
    
    # Placeholder for Agent 2: fetch user history from DB to pass here
    history_titles = [] 
    
    filtered_recs = filter_recommendations(raw_recs, history_titles)
    return filtered_recs
