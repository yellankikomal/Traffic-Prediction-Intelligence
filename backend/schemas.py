from pydantic import BaseModel
from typing import Optional, List

class YOLOOutput(BaseModel):
    location: str
    vehicle_count: int
    density: str
    anomaly: Optional[str] = None

class MapsData(BaseModel):
    location: str
    travel_time_mins: int
    congestion_level: str

class FusedData(BaseModel):
    location: str
    vehicle_count: int
    density: str
    travel_time_mins: int
    congestion_level: str
    anomaly: Optional[str] = None
    timestamp: str

class PredictionResult(BaseModel):
    location: str
    predicted_congestion: str
    confidence: float
    time_horizon: str
    latitude: float
    longitude: float

class DashboardResponse(BaseModel):
    live_traffic: List[FusedData]
    predictions: List[PredictionResult]
