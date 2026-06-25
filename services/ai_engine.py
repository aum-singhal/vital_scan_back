from core.database import get_service_supabase
from datetime import datetime, timedelta

def fetch_vitals_for_user(user_id: str, days: int = 7):
    db = get_service_supabase()
    start_time = datetime.utcnow() - timedelta(days=days)
    
    response = db.table("vitals").select("*") \
        .eq("user_id", user_id) \
        .gte("timestamp", start_time.isoformat()) \
        .execute()
    
    return response.data

def run_risk_analysis(vitals_data):
    return {
        "risk_level": "low",
        "confidence_score": 0.95,
        "contributing_factors": ["Overall vitals appear normal (stub)"]
    }

def run_pattern_analysis(vitals_data):
    return {
        "pattern_label": "active_and_healthy",
        "trend_direction": "stable",
        "anomaly_score": 0.05,
        "confidence_score": 0.90
    }

def run_recommendations(risk_output, pattern_output, user_profile):
    # Retrieve user diet preference if available to personalize stub
    dietary = user_profile.get("dietary_preference", "None")
    diet_detail = "Focus on a balanced intake of protein, complex carbs, and fiber aligning with ICMR guidelines."
    if dietary == "Vegetarian":
        diet_detail = "Focus on plant-based proteins like lentils, paneer, and beans, along with fiber-rich vegetables following ICMR guidelines."
    elif dietary == "Vegan":
        diet_detail = "Focus on plant-based proteins like tofu, lentils, and nuts, along with diverse vegetables following ICMR guidelines."

    return [
        {
            "type": "diet",
            "title": "Maintain Balanced Nutrition",
            "detail": diet_detail,
            "confidence_score": 0.92,
            "reasoning": "Vitals and activity logs indicate a stable wellness profile.",
            "disclaimer": "This is not medical advice. Consult a doctor."
        },
        {
            "type": "exercise",
            "title": "Moderate Cardiovascular Exercise",
            "detail": "Perform 30 minutes of brisk walking or light cardiovascular activity, 5 days a week.",
            "confidence_score": 0.88,
            "reasoning": "Maintains physical fitness and supports cardiovascular health.",
            "disclaimer": "This is not medical advice. Consult a doctor."
        },
        {
            "type": "lifestyle",
            "title": "Consistent Sleep Schedule",
            "detail": "Aim for 7-8 hours of sleep nightly, keeping bedtime and wake times within a 1-hour range.",
            "confidence_score": 0.85,
            "reasoning": "Promotes consistent energy levels and optimal recovery.",
            "disclaimer": "This is not medical advice. Consult a doctor."
        }
    ]
