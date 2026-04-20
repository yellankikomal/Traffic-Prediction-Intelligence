import cv2
import torch
from ultralytics import YOLO
import numpy as np

class TrafficCVModule:
    def __init__(self, model_path='yolov8n.pt'):
        # Load YOLOv8 model (downloads automatically if not found)
        self.model = YOLO(model_path)
        
        # COCO class IDs for vehicles
        self.vehicle_classes = [2, 3, 5, 7] # car, motorcycle, bus, truck
        
    def process_frame(self, frame):
        """
        Process a single frame to count vehicles and detect anomalies.
        """
        results = self.model(frame, classes=self.vehicle_classes, conf=0.3, verbose=False)[0]
        
        vehicle_count = len(results.boxes)
        
        # Estimate density based on simple count (can be refined with road area)
        if vehicle_count < 10:
            density = "low"
        elif vehicle_count < 25:
            density = "medium"
        else:
            density = "high"
            
        # Detect anomaly (e.g., stopped vehicles) - placeholder logic
        # Real logic would track vehicles across frames and flag if speed ~ 0
        anomaly = "None"
        if vehicle_count > 40:
            anomaly = "High congestion / possible bottleneck"
            
        return {
            "vehicle_count": vehicle_count,
            "density": density,
            "anomaly": anomaly
        }

    def process_video_stream(self, source, max_frames=None):
        """
        Generator yielding results for each frame of a video or RTSP stream.
        """
        cap = cv2.VideoCapture(source)
        frame_idx = 0
        
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
                
            if max_frames and frame_idx >= max_frames:
                break
                
            # Process every nth frame to save compute
            if frame_idx % 5 == 0:
                stats = self.process_frame(frame)
                yield stats
                
            frame_idx += 1
            
        cap.release()
