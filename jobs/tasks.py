from core.config import settings
from services.ai_engine import (
    fetch_vitals_for_user,
    run_risk_analysis,
    run_pattern_analysis,
    run_recommendations
)
from core.database import get_service_supabase

def run_ai_analysis(user_id: str):
    print(f"Starting AI analysis for {user_id}")
    
    db = get_service_supabase()
    
    # Fetch user profile
    user_response = db.table("users").select("age, weight_kg, height_cm, activity_level, dietary_preference").eq("id", user_id).execute()
    user_profile = user_response.data[0] if user_response.data else {}
    
    vitals_data = fetch_vitals_for_user(user_id, days=7)
    
    risk_output = run_risk_analysis(vitals_data)
    pattern_output = run_pattern_analysis(vitals_data)
    recommendation_payload = run_recommendations(risk_output, pattern_output, user_profile)
    
    # Store to recommendations table
    db.table("recommendations").insert({
        "user_id": user_id,
        "payload": recommendation_payload
    }).execute()
    
    print(f"Completed AI analysis for {user_id}")
    return True

def generate_weekly_reports():
    db = get_service_supabase()
    # Fetch all users
    response = db.table("users").select("id").execute()
    for user in response.data:
        generate_report_for_user(user['id'])
    return True

def generate_report_for_user(user_id: str):
    from services.report_generator import create_and_store_report
    create_and_store_report(user_id)
    return True
