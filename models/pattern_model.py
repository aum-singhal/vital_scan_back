import torch
import torch.nn as nn
import numpy as np
import os

MODEL_PATH = os.path.join(os.path.dirname(__file__), "pattern_model.pt")
_model = None

PATTERN_LABELS = [
    "sedentary_trend", "poor_sleep_cycle", "active_and_healthy",
    "irregular_heart_rate", "improving_fitness"
]

class PatternLSTM(nn.Module):
    def __init__(self, input_size=7, num_classes=5):
        super(PatternLSTM, self).__init__()
        self.lstm1 = nn.LSTM(input_size, 64, batch_first=True)
        self.dropout = nn.Dropout(0.2)
        self.lstm2 = nn.LSTM(64, 32, batch_first=True)
        self.fc1 = nn.Linear(32, 16)
        self.relu = nn.ReLU()
        self.fc2 = nn.Linear(16, num_classes)
        
    def forward(self, x):
        x, _ = self.lstm1(x)
        x = self.dropout(x)
        x, _ = self.lstm2(x)
        # Take the last time step
        x = x[:, -1, :]
        x = self.fc1(x)
        x = self.relu(x)
        x = self.fc2(x)
        return x

def load_model():
    global _model
    if not os.path.exists(MODEL_PATH):
        raise RuntimeError(f"Model file not found: {MODEL_PATH}")
    _model = PatternLSTM()
    _model.load_state_dict(torch.load(MODEL_PATH))
    _model.eval()

def train_pattern_model():
    """Trains a PyTorch LSTM on synthetic data and saves to .pt file."""
    torch.manual_seed(42)
    np.random.seed(42)
    
    num_samples = 1000
    seq_length = 168
    n_features = 7
    
    # Simple synthetic data: random tensors
    # In reality, this would have distinct shapes for each pattern label
    X = torch.rand(num_samples, seq_length, n_features)
    y = torch.randint(0, 5, (num_samples,))
    
    model = PatternLSTM(input_size=n_features, num_classes=5)
    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=0.01)
    
    model.train()
    for epoch in range(5):
        optimizer.zero_grad()
        outputs = model(X)
        loss = criterion(outputs, y)
        loss.backward()
        optimizer.step()
        
    torch.save(model.state_dict(), MODEL_PATH)

def predict_pattern(sequence_tensor: torch.Tensor) -> dict:
    global _model
    if _model is None:
        raise RuntimeError("Model is not loaded. Call load_model() first.")
        
    if len(sequence_tensor.shape) == 2:
        sequence_tensor = sequence_tensor.unsqueeze(0)
        
    with torch.no_grad():
        outputs = _model(sequence_tensor)
        probs = torch.softmax(outputs, dim=1)[0]
        
    pred_idx = int(torch.argmax(probs))
    confidence_score = float(probs[pred_idx])
    
    if pred_idx == 2 or pred_idx == 4:
        anomaly_score = max(0.0, 1.0 - confidence_score)
        trend_direction = "improving" if pred_idx == 4 else "stable"
    else:
        anomaly_score = min(1.0, confidence_score)
        trend_direction = "declining"
        
    return {
        "pattern_label": PATTERN_LABELS[pred_idx],
        "trend_direction": trend_direction,
        "anomaly_score": anomaly_score,
        "confidence_score": confidence_score
    }
