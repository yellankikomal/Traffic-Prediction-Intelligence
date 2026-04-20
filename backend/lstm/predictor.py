import torch
import torch.nn as nn
import numpy as np

class TrafficLSTM(nn.Module):
    def __init__(self, input_size=4, hidden_size=64, num_layers=2, output_size=1):
        super(TrafficLSTM, self).__init__()
        self.hidden_size = hidden_size
        self.num_layers = num_layers
        
        self.lstm = nn.LSTM(input_size, hidden_size, num_layers, batch_first=True)
        self.fc = nn.Linear(hidden_size, output_size)
        
    def forward(self, x):
        h0 = torch.zeros(self.num_layers, x.size(0), self.hidden_size).to(x.device)
        c0 = torch.zeros(self.num_layers, x.size(0), self.hidden_size).to(x.device)
        
        out, _ = self.lstm(x, (h0, c0))
        # Take the output of the last time step
        out = self.fc(out[:, -1, :])
        return out

class TrafficPredictor:
    def __init__(self, model_path=None):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model = TrafficLSTM().to(self.device)
        
        if model_path:
            try:
                self.model.load_state_dict(torch.load(model_path, map_location=self.device))
                self.model.eval()
            except Exception as e:
                print(f"Failed to load model from {model_path}: {e}")
                
    def predict(self, historical_data):
        """
        historical_data: list of dicts with traffic logs from DB.
        """
        if not historical_data:
            return {
                "predicted_congestion": "Unknown (Insufficient Data)",
                "confidence": 0.0,
                "time_horizon": "30 mins",
                "raw_score": 0.0
            }
            
        # Parse features from historical data
        # We need 4 features: vehicle_count, travel_time_mins, and time of day (sin/cos)
        # We will approximate time of day based on the timestamp or just use dummy sin/cos for this MVP
        features = []
        for row in reversed(historical_data): # Reverse to get chronological order
            count = row.get("vehicle_count", 0)
            # if 'travel_time_mins' doesn't exist, use 10 as default
            travel_time = row.get("travel_time_mins", 10) 
            
            # Simple dummy sin/cos for time (mocking actual time parsing for simplicity)
            features.append([count, travel_time, 0.5, 0.5])
            
        # Convert to tensor: shape (batch_size=1, sequence_length, input_size=4)
        tensor_input = torch.tensor([features], dtype=torch.float32).to(self.device)
        
        self.model.eval()
        with torch.no_grad():
            output = self.model(tensor_input)
            
        # Output is a single value, let's map it to a congestion level
        score = output.item()
        
        # Determine congestion string based on raw score
        if score < 1.0:
            pred = "Level 1 (Free Flow)"
        elif score < 2.0:
            pred = "Level 2 (Mild)"
        elif score < 3.0:
            pred = "Level 3 (Moderate)"
        elif score < 4.0:
            pred = "Level 4 (Heavy)"
        else:
            pred = "Level 5 (Severe)"
            
        # Mocking confidence since it's a regression model and doesn't output softmax probs
        # We just create a dynamic pseudo-confidence based on the tensor length
        conf = min(0.95, 0.5 + (len(historical_data) * 0.04))
            
        return {
            "predicted_congestion": pred,
            "confidence": conf,
            "time_horizon": "30 mins",
            "raw_score": score
        }
