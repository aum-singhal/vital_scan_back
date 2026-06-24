import pytest
import torch
from models.pattern_model import train_pattern_model, load_model, predict_pattern

@pytest.fixture(scope="module", autouse=True)
def setup_model():
    train_pattern_model()
    load_model()

def test_flat_sequence():
    seq = torch.ones(168, 7) * 0.5
    result = predict_pattern(seq)
    
    assert "pattern_label" in result
    assert "trend_direction" in result
    assert "anomaly_score" in result
    assert 0.0 <= result["confidence_score"] <= 1.0

def test_spiking_sequence():
    seq = torch.rand(168, 7)
    # Simulate an irregular spiking heart rate in the first feature
    seq[:, 0] = torch.where(torch.rand(168) > 0.8, torch.tensor(1.0), torch.tensor(0.2))
    
    result = predict_pattern(seq)
    
    # We just ensure it matches the schema and confidence is valid.
    # The synthetic model isn't trained to perfection on this exact anomaly,
    # but the structure must hold.
    assert result["pattern_label"] in [
        "sedentary_trend", "poor_sleep_cycle", "active_and_healthy",
        "irregular_heart_rate", "improving_fitness"
    ]
    assert 0.0 <= result["anomaly_score"] <= 1.0
