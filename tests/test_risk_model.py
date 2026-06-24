import pytest
import pandas as pd
import numpy as np
from models.risk_model import train_risk_model, load_model, predict_risk

@pytest.fixture(scope="module", autouse=True)
def setup_model():
    train_risk_model()
    load_model()

def test_healthy_inputs():
    features = pd.DataFrame([{
        "hr_mean_7d": 0.2, "hr_std_7d": 0.05, "spo2_mean_7d": 0.95,
        "sleep_avg_7d": 0.9, "steps_avg_7d": 0.8, "activity_trend": 0.05,
        "hr_spike": 0, "spo2_drop": 0, "sleep_deficit": 0
    }])
    result = predict_risk(features)
    assert result["risk_level"] == "low"
    assert 0.0 <= result["confidence_score"] <= 1.0
    assert len(result["contributing_factors"]) > 0

def test_low_spo2_inputs():
    features = pd.DataFrame([{
        "hr_mean_7d": 0.8, "hr_std_7d": 0.3, "spo2_mean_7d": 0.2,
        "sleep_avg_7d": 0.3, "steps_avg_7d": 0.1, "activity_trend": -0.2,
        "hr_spike": 1, "spo2_drop": 1, "sleep_deficit": 1
    }])
    result = predict_risk(features)
    assert result["risk_level"] in ["medium", "high"]
    assert 0.0 <= result["confidence_score"] <= 1.0
    assert len(result["contributing_factors"]) > 0
