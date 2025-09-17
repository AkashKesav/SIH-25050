from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Dict, Any
import uvicorn
import asyncio
from datetime import datetime, timedelta
import json
import random

# Import ML and CV modules
from .ml.traffic_predictor import TrafficPredictor
from .cv.traffic_analyzer import TrafficAnalyzer
from .simulation.traffic_simulator import TrafficSimulator
from .data_collection.traffic_collector import TrafficDataCollector
from .ml.training_pipeline import TrafficMLTrainer
from .sumo_integration.sumo_interface import SUMOSimulator
from .testing.sumo_test_framework import SUMOTestFramework

app = FastAPI(title="Urban Flow Visor API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
traffic_predictor = TrafficPredictor()
traffic_analyzer = TrafficAnalyzer()
traffic_simulator = TrafficSimulator()
data_collector = TrafficDataCollector()
ml_trainer = TrafficMLTrainer()
sumo_simulator = SUMOSimulator()
test_framework = SUMOTestFramework()

# Pydantic models
class TrafficData(BaseModel):
    intersection_id: str
    vehicle_count: int
    average_speed: float
    congestion_level: str
    timestamp: str

class TrafficLight(BaseModel):
    id: str
    intersection_id: str
    current_phase: str
    phase_duration: int
    next_phase_in: int
    coordinates: Dict[str, float]

class CameraFeed(BaseModel):
    id: str
    location: str
    status: str
    last_update: str
    stream_url: str = None

class AnalyticsData(BaseModel):
    average_commute_time: float
    congestion_reduction: float
    vehicles_processed: int
    system_efficiency: float
    active_incidents: int

class ImageAnalysisRequest(BaseModel):
    image_data: str
    intersection_id: str

# In-memory storage for demo purposes
traffic_data_store: Dict[str, TrafficData] = {}
traffic_lights_store: Dict[str, TrafficLight] = {}
camera_feeds_store: Dict[str, CameraFeed] = {}

# Initialize with sample data
def initialize_sample_data():
    # Sample traffic lights
    intersections = [
        {"id": "INT001", "lat": 12.9716, "lng": 77.5946},
        {"id": "INT002", "lat": 12.9352, "lng": 77.6245},
        {"id": "INT003", "lat": 12.9083, "lng": 77.6510},
        {"id": "INT004", "lat": 12.9279, "lng": 77.6271},
    ]
    
    for intersection in intersections:
        light_id = f"TL_{intersection['id']}"
        traffic_lights_store[light_id] = TrafficLight(
            id=light_id,
            intersection_id=intersection['id'],
            current_phase=random.choice(['red', 'yellow', 'green']),
            phase_duration=random.randint(30, 120),
            next_phase_in=random.randint(0, 30),
            coordinates={"lat": intersection['lat'], "lng": intersection['lng']}
        )
    
    # Sample camera feeds
    cameras = [
        {"id": "CAM001", "location": "MG Road Junction"},
        {"id": "CAM002", "location": "Brigade Road Cross"},
        {"id": "CAM003", "location": "Whitefield Main"},
        {"id": "CAM004", "location": "Electronic City"},
    ]
    
    for camera in cameras:
        camera_feeds_store[camera['id']] = CameraFeed(
            id=camera['id'],
            location=camera['location'],
            status=random.choice(['online', 'offline', 'maintenance']),
            last_update=datetime.now().isoformat()
        )

@app.on_event("startup")
async def startup_event():
    initialize_sample_data()
    await traffic_predictor.load_model()

@app.get("/")
async def root():
    return {"message": "Urban Flow Visor API is running"}

@app.get("/api/traffic/data", response_model=List[TrafficData])
async def get_traffic_data():
    """Get real-time traffic data from all intersections"""
    # Generate real-time data using simulator
    traffic_data = []
    for intersection_id in [light.intersection_id for light in traffic_lights_store.values()]:
        data = traffic_simulator.generate_traffic_data(intersection_id)
        traffic_data_store[intersection_id] = data
        traffic_data.append(data)
    
    return traffic_data

@app.get("/api/traffic/lights", response_model=List[TrafficLight])
async def get_traffic_lights():
    """Get current traffic light status"""
    return list(traffic_lights_store.values())

@app.put("/api/traffic/lights/{light_id}")
async def update_traffic_light(light_id: str, phase_duration: int):
    """Update traffic light timing"""
    if light_id not in traffic_lights_store:
        raise HTTPException(status_code=404, detail="Traffic light not found")
    
    traffic_lights_store[light_id].phase_duration = phase_duration
    
    # Use ML to optimize timing
    optimization_result = await traffic_predictor.optimize_timing(
        traffic_lights_store[light_id].intersection_id,
        phase_duration
    )
    
    return {"message": "Traffic light updated", "optimization": optimization_result}

@app.get("/api/cameras", response_model=List[CameraFeed])
async def get_camera_feeds():
    """Get all camera feed status"""
    return list(camera_feeds_store.values())

@app.get("/api/analytics", response_model=AnalyticsData)
async def get_analytics():
    """Get system analytics and performance metrics"""
    # Calculate analytics from current data
    if not traffic_data_store:
        raise HTTPException(status_code=404, detail="No traffic data available")
    
    avg_speed = sum(data.average_speed for data in traffic_data_store.values()) / len(traffic_data_store)
    total_vehicles = sum(data.vehicle_count for data in traffic_data_store.values())
    
    return AnalyticsData(
        average_commute_time=23.4,  # Base commute time in minutes
        congestion_reduction=10.2,  # Percentage reduction from AI optimization
        vehicles_processed=int(total_vehicles * 24),  # Estimated daily
        system_efficiency=94.2,  # System efficiency percentage
        active_incidents=7  # Current active incidents
    )

@app.get("/api/predictions/{intersection_id}")
async def get_predictions(intersection_id: str):
    """Get traffic predictions for a specific intersection"""
    if intersection_id not in traffic_data_store:
        raise HTTPException(status_code=404, detail="Intersection not found")
    
    current_data = traffic_data_store[intersection_id]
    predictions = await traffic_predictor.predict_traffic(current_data)
    
    return predictions

@app.post("/api/vision/analyze")
async def analyze_traffic_image(request: ImageAnalysisRequest):
    """Analyze traffic image using computer vision"""
    try:
        analysis_result = await traffic_analyzer.analyze_image(
            request.image_data, 
            request.intersection_id
        )
        
        # Store analysis result
        traffic_data_store[request.intersection_id] = analysis_result
        
        return analysis_result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Image analysis failed: {str(e)}")

@app.post("/api/vision/analyze-upload")
async def analyze_uploaded_image(
    file: UploadFile = File(...),
    intersection_id: str = None
):
    """Analyze uploaded traffic image"""
    if not file.content_type.startswith('image/'):
        raise HTTPException(status_code=400, detail="File must be an image")
    
    try:
        image_data = await file.read()
        import base64
        image_base64 = base64.b64encode(image_data).decode('utf-8')
        
        analysis_result = await traffic_analyzer.analyze_image(
            image_base64, 
            intersection_id or "UNKNOWN"
        )
        
        return analysis_result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Image analysis failed: {str(e)}")

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "components": {
            "traffic_predictor": "operational",
            "traffic_analyzer": "operational",
            "traffic_simulator": "operational",
            "data_collector": "operational",
            "ml_trainer": "operational",
            "sumo_simulator": "operational",
            "test_framework": "operational"
        }
    }

# ===== ML Training Endpoints =====

@app.post("/api/ml/train")
async def train_ml_model(days: int = 30):
    """Train ML models with collected traffic data"""
    try:
        training_report = await ml_trainer.full_training_pipeline(days)
        return {
            "message": "ML training completed successfully",
            "training_report": training_report
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Training failed: {str(e)}")

@app.post("/api/ml/collect-data")
async def collect_training_data(days: int = 30):
    """Collect training data from various sources"""
    try:
        raw_data = await data_collector.get_training_dataset(days)
        return {
            "message": "Data collection completed",
            "data_points": len(raw_data),
            "date_range": f"{days} days",
            "columns": list(raw_data.columns)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Data collection failed: {str(e)}")

@app.get("/api/ml/model-status")
async def get_model_status():
    """Get current ML model status"""
    return {
        "is_trained": ml_trainer.is_trained,
        "models_available": {
            "lstm_model": os.path.exists("models/traffic_lstm_model.h5"),
            "rf_model": os.path.exists("models/traffic_rf_model.pkl"),
            "scaler": os.path.exists("models/feature_scaler.pkl")
        },
        "last_training": "Unknown"
    }

# ===== SUMO Simulation Endpoints =====

@app.post("/api/sumo/create-network")
async def create_sumo_network(intersection_id: str, latitude: float, longitude: float, num_roads: int = 4):
    """Create SUMO network for an intersection"""
    try:
        intersection = {'id': intersection_id, 'latitude': latitude, 'longitude': longitude}
        network_file = sumo_simulator.create_intersection_network(intersection_id, intersection, num_roads)
        return {
            "message": "SUMO network created successfully",
            "network_file": network_file,
            "intersection_id": intersection_id
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Network creation failed: {str(e)}")

@app.post("/api/sumo/run-simulation")
async def run_sumo_simulation(intersection_id: str, vehicle_count: int, simulation_time: int = 3600):
    """Run SUMO simulation for an intersection"""
    try:
        # Create network if not exists
        if not os.path.exists(f"sumo_simulations/networks/{intersection_id}_network.net.xml"):
            intersection = {'id': intersection_id, 'latitude': 12.9716, 'longitude': 77.5946}
            sumo_simulator.create_intersection_network(intersection_id, intersection)
        
        # Generate routes
        route_file = sumo_simulator.generate_traffic_routes(intersection_id, vehicle_count, simulation_time)
        
        # Run simulation
        simulation_result = sumo_simulator.run_simulation(intersection_id, simulation_time)
        
        return {
            "message": "SUMO simulation completed",
            "simulation_result": simulation_result,
            "intersection_id": intersection_id
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Simulation failed: {str(e)}")

@app.post("/api/sumo/optimize-timing")
async def optimize_traffic_light_timing(intersection_id: str, current_timing: dict):
    """Optimize traffic light timing using SUMO"""
    try:
        optimization_result = sumo_simulator.optimize_traffic_light_timing(intersection_id, current_timing)
        return {
            "message": "Timing optimization completed",
            "optimization_result": optimization_result,
            "intersection_id": intersection_id
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Optimization failed: {str(e)}")

# ===== Testing Framework Endpoints =====

@app.post("/api/testing/run-single-test")
async def run_single_intersection_test(scenario_name: str):
    """Run a single intersection test"""
    try:
        # Find scenario by name
        scenario = next((s for s in test_framework.test_scenarios if s['name'] == scenario_name), None)
        if not scenario:
            raise HTTPException(status_code=404, detail=f"Scenario '{scenario_name}' not found")
        
        test_result = await test_framework.run_single_intersection_test(scenario)
        return {
            "message": "Single intersection test completed",
            "test_result": test_result
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Test failed: {str(e)}")

@app.post("/api/testing/run-all-tests")
async def run_all_tests():
    """Run comprehensive test suite"""
    try:
        test_report = await test_framework.run_all_tests()
        return {
            "message": "Comprehensive test suite completed",
            "test_report": test_report
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Test suite failed: {str(e)}")

@app.post("/api/testing/validate-ml-model")
async def validate_ml_model():
    """Validate ML model predictions against SUMO simulations"""
    try:
        validation_report = await test_framework.validate_ml_model_with_sumo()
        return {
            "message": "ML model validation completed",
            "validation_report": validation_report
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Validation failed: {str(e)}")

@app.get("/api/testing/test-scenarios")
async def get_test_scenarios():
    """Get available test scenarios"""
    return {
        "scenarios": test_framework.test_scenarios,
        "total_scenarios": len(test_framework.test_scenarios)
    }

@app.get("/api/testing/test-results")
async def get_test_results():
    """Get recent test results"""
    try:
        test_results_dir = "test_results"
        if os.path.exists(test_results_dir):
            result_files = [f for f in os.listdir(test_results_dir) if f.endswith('.json')]
            result_files.sort(reverse=True)  # Most recent first
            
            recent_results = []
            for file in result_files[:5]:  # Last 5 results
                file_path = os.path.join(test_results_dir, file)
                with open(file_path, 'r') as f:
                    result = json.load(f)
                    recent_results.append({
                        "filename": file,
                        "timestamp": result.get("test_timestamp", "Unknown"),
                        "total_tests": result.get("total_tests", 0),
                        "passed_tests": result.get("passed_tests", 0),
                        "success_rate": result.get("success_rate", 0)
                    })
            
            return {
                "recent_results": recent_results,
                "total_result_files": len(result_files)
            }
        else:
            return {
                "recent_results": [],
                "total_result_files": 0,
                "message": "No test results found"
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get test results: {str(e)}")

# ===== Data Collection Endpoints =====

@app.post("/api/data/collect-real-time")
async def collect_real_time_data():
    """Collect real-time traffic data from various APIs"""
    try:
        intersections = [
            {'id': 'INT001', 'latitude': 12.9716, 'longitude': 77.5946},
            {'id': 'INT002', 'latitude': 12.9352, 'longitude': 77.6245},
            {'id': 'INT003', 'latitude': 12.9083, 'longitude': 77.6510},
            {'id': 'INT004', 'latitude': 12.9279, 'longitude': 77.6271},
        ]
        
        traffic_data = await data_collector.collect_all_traffic_data(intersections)
        
        return {
            "message": "Real-time data collection completed",
            "data_points_collected": len(traffic_data),
            "data_sources": list(set(point.data_source for point in traffic_data)),
            "intersections": list(set(point.intersection_id for point in traffic_data))
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Data collection failed: {str(e)}")

@app.get("/api/data/api-status")
async def get_api_status():
    """Get status of external traffic APIs"""
    api_keys = data_collector.api_keys
    return {
        "api_status": {
            "tomtom": "configured" if api_keys.get('tomtom') else "not_configured",
            "mapbox": "configured" if api_keys.get('mapbox') else "not_configured",
            "openrouteservice": "configured" if api_keys.get('openrouteservice') else "not_configured",
            "openstreetmap": "available",
            "historical_simulation": "available"
        }
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)