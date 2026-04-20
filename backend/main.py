from fastapi import FastAPI, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from database import init_db, insert_traffic_log, get_recent_traffic_logs
from schemas import DashboardResponse, FusedData, PredictionResult
import time
import asyncio
import cv2
import numpy as np
app = FastAPI(title="Traffic Predictive Intelligence API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from cv.yolo_module import TrafficCVModule
from fusion.data_fusion import TrafficDataFusion
from lstm.predictor import TrafficPredictor

# Initialize modules
cv_module = TrafficCVModule()
fusion_layer = TrafficDataFusion()
predictor = TrafficPredictor()

latest_fused_data = None

async def video_processing_loop():
    global latest_fused_data
    video_path = "sample_traffic.mp4"
    cap = cv2.VideoCapture(video_path)
    
    # Coordinates to mock location for the demo
    base_lat = 40.7128
    base_lng = -74.0060
    
    frame_idx = 0
    while True:
        if not cap.isOpened():
            cap.open(video_path)
            
        ret, frame = cap.read()
        if not ret:
            # Loop the video
            cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            continue
            
        # Process every nth frame to prevent blocking completely
        if frame_idx % 5 == 0:
            # Run YOLO in a non-blocking way
            cv_data = await asyncio.to_thread(cv_module.process_frame, frame)
            
            # Fuse with mock maps data
            maps_data = fusion_layer.fetch_mock_maps_data(f"{base_lat},{base_lng}")
            fused = fusion_layer.fuse_data(cv_data, maps_data)
            
            # Add coordinates explicitly for DB
            fused["latitude"] = base_lat
            fused["longitude"] = base_lng
            
            latest_fused_data = fused
            
            # Insert to database
            await asyncio.to_thread(insert_traffic_log, fused)
            
        frame_idx += 1
        await asyncio.sleep(0.01) # Yield control to the event loop
@app.on_event("startup")
async def startup_event():
    init_db()
    asyncio.create_task(video_processing_loop())
@app.get("/traffic/current")
def get_current_traffic():
    global latest_fused_data
    if latest_fused_data:
        return FusedData(**latest_fused_data)
        
    # Fallback mock if loop hasn't run yet
    mock_frame = np.zeros((480, 640, 3), dtype=np.uint8)
    cv_data = cv_module.process_frame(mock_frame)
    maps_data = fusion_layer.fetch_mock_maps_data("40.7128,-74.0060")
    fused = fusion_layer.fuse_data(cv_data, maps_data)
    return FusedData(**fused)

@app.get("/traffic/predict")
def predict_traffic():
    # Fetch recent history from DB
    history = get_recent_traffic_logs(limit=10)
    
    # If no history yet, pass empty list which predictor handles gracefully
    prediction = predictor.predict(history)
    
    return PredictionResult(
        location="40.7128,-74.0060",
        predicted_congestion=prediction["predicted_congestion"],
        confidence=prediction["confidence"],
        time_horizon=prediction["time_horizon"],
        latitude=40.7128,
        longitude=-74.0060
    )

@app.get("/dashboard", response_model=DashboardResponse)
def get_dashboard_data():
    return DashboardResponse(
        live_traffic=[get_current_traffic()],
        predictions=[predict_traffic()]
    )
