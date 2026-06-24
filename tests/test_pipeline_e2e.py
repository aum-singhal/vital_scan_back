import pytest
import datetime
from models.risk_model import train_risk_model, load_model as load_risk_model
from models.pattern_model import train_pattern_model, load_model as load_pattern_model
from services.ai_engine import run_risk_analysis, run_pattern_analysis, run_recommendations

@pytest.fixture(scope="module", autouse=True)
def setup_models():
    train_risk_model()
    load_risk_model()
    train_pattern_model()
    load_pattern_model()

def test_full_pipeline():
    vitals_data = []
    base_time = datetime.datetime.utcnow()
    
    for i in range(168): # hourly
        ts = (base_time - datetime.timedelta(hours=168 - i)).isoformat() + "Z"
        vitals_data.append({
            "resourceType": "Observation",
            "effectiveDateTime": ts,
            "code": {"coding": [{"system": "http://loinc.org", "code": "8867-4"}]}, 
            "valueQuantity": {"value": 85}
        })
        vitals_data.append({
            "resourceType": "Observation",
            "effectiveDateTime": ts,
            "code": {"coding": [{"system": "http://loinc.org", "code": "2708-6"}]},
            "valueQuantity": {"value": 96}
        })
    
    risk_output = run_risk_analysis(vitals_data)
    assert "risk_level" in risk_output
    assert risk_output["confidence_score"] >= 0.0
    
    pattern_output = run_pattern_analysis(vitals_data)
    assert "pattern_label" in pattern_output
    assert pattern_output["confidence_score"] >= 0.0
    
    profile = {
        "age": 45,
        "weight_kg": 80.5,
        "height_cm": 175.0,
        "activity_level": "lightly_active",
        "dietary_preference": "vegetarian"
    }
    
    recs = run_recommendations(risk_output, pattern_output, profile)
    
    assert isinstance(recs, list)
    assert len(recs) > 0
    for rec in recs:
        assert "type" in rec
        assert "title" in rec
        assert "detail" in rec
        assert "confidence_score" in rec
        assert "reasoning" in rec
        assert rec["disclaimer"] == "This is not medical advice. Consult a doctor."
