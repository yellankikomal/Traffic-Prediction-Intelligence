import random
import time

class TrafficDataFusion:
    def __init__(self):
        pass
        
    def fetch_mock_maps_data(self, location):
        """
        Mock fallback for Google Maps Distance Matrix / Traffic Layer API.
        """
        # Randomize travel time and congestion
        base_time = 10 # mins
        congestion_levels = ["Low", "Moderate", "High", "Severe"]
        
        # Simulate an API response
        travel_time = base_time + random.randint(0, 20)
        
        if travel_time < 15:
            congestion = "Low"
        elif travel_time < 22:
            congestion = "Moderate"
        elif travel_time < 28:
            congestion = "High"
        else:
            congestion = "Severe"
            
        return {
            "location": location,
            "travel_time_mins": travel_time,
            "congestion_level": congestion
        }

    def fuse_data(self, cv_data, maps_data):
        """
        Combine micro-level CCTV data with macro-level Maps data to validate congestion.
        """
        fused_congestion = maps_data["congestion_level"]
        
        # Validate Maps data using CCTV Ground Truth
        if cv_data["density"] == "high" and maps_data["congestion_level"] in ["Low", "Moderate"]:
            # CCTV sees high density, override Maps
            fused_congestion = "High"
        elif cv_data["density"] == "low" and maps_data["congestion_level"] in ["High", "Severe"]:
            # False positive in Maps, override
            fused_congestion = "Moderate"
            
        return {
            "location": maps_data["location"],
            "vehicle_count": cv_data["vehicle_count"],
            "density": cv_data["density"],
            "travel_time_mins": maps_data["travel_time_mins"],
            "congestion_level": fused_congestion,
            "anomaly": cv_data.get("anomaly", "None"),
            "timestamp": time.strftime('%Y-%m-%d %H:%M:%S')
        }
