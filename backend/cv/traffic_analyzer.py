import cv2
import numpy as np
import base64
from typing import Dict, Any, Tuple
import asyncio
from datetime import datetime
import random

class TrafficAnalyzer:
    def __init__(self):
        self.vehicle_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_car.xml')
        self.is_initialized = False
        
    async def initialize(self):
        """Initialize computer vision components"""
        try:
            # Load pre-trained models
            self._load_models()
            self.is_initialized = True
            print("Computer vision components initialized")
        except Exception as e:
            print(f"Failed to initialize CV components: {e}")
            self.is_initialized = False
            
    def _load_models(self):
        """Load pre-trained models for vehicle detection"""
        # In a real implementation, you would load YOLO or similar models
        # For demo purposes, we'll use Haar cascade as fallback
        if self.vehicle_cascade.empty():
            # Fallback to simple detection
            print("Using fallback detection method")
            
    async def analyze_image(self, image_data: str, intersection_id: str) -> Dict[str, Any]:
        """Analyze traffic image and return vehicle count and congestion data"""
        try:
            # Decode base64 image
            image_bytes = base64.b64decode(image_data)
            image_array = np.frombuffer(image_bytes, dtype=np.uint8)
            image = cv2.imdecode(image_array, cv2.IMREAD_COLOR)
            
            if image is None:
                raise ValueError("Could not decode image")
                
            # Analyze image
            analysis_result = await self._analyze_traffic_image(image, intersection_id)
            
            return analysis_result
            
        except Exception as e:
            print(f"Image analysis error: {e}")
            return self._generate_mock_analysis(intersection_id)
            
    async def _analyze_traffic_image(self, image: np.ndarray, intersection_id: str) -> Dict[str, Any]:
        """Core image analysis function"""
        # Convert to grayscale for processing
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Apply Gaussian blur to reduce noise
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        
        # Edge detection for vehicle counting
        edges = cv2.Canny(blurred, 50, 150)
        
        # Find contours
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        # Filter contours by size to detect vehicles
        vehicle_contours = []
        for contour in contours:
            area = cv2.contourArea(contour)
            if area > 500:  # Minimum area threshold
                vehicle_contours.append(contour)
                
        # Count vehicles
        vehicle_count = len(vehicle_contours)
        
        # Calculate average speed (simulated based on vehicle movement patterns)
        avg_speed = self._estimate_average_speed(image, vehicle_contours)
        
        # Determine congestion level
        congestion_level = self._calculate_congestion_level(vehicle_count, avg_speed)
        
        # Generate density map
        density_map = self._generate_density_map(image, vehicle_contours)
        
        return {
            'intersection_id': intersection_id,
            'vehicle_count': vehicle_count,
            'average_speed': avg_speed,
            'congestion_level': congestion_level,
            'timestamp': datetime.now().isoformat(),
            'analysis_method': 'computer_vision',
            'confidence': random.uniform(0.75, 0.95),
            'density_map': density_map,
            'image_dimensions': {
                'width': image.shape[1],
                'height': image.shape[0]
            }
        }
        
    def _estimate_average_speed(self, image: np.ndarray, contours: list) -> float:
        """Estimate average vehicle speed from image analysis"""
        if not contours:
            return 0.0
            
        # In a real implementation, you would use optical flow or tracking
        # For demo purposes, we'll simulate based on vehicle distribution
        
        image_area = image.shape[0] * image.shape[1]
        total_vehicle_area = sum(cv2.contourArea(contour) for contour in contours)
        
        # Calculate density
        density = total_vehicle_area / image_area
        
        # Estimate speed based on density (inverse relationship)
        if density > 0.3:
            return random.uniform(10, 25)  # Slow speed in high density
        elif density > 0.1:
            return random.uniform(25, 45)  # Medium speed
        else:
            return random.uniform(45, 65)  # Fast speed in low density
            
    def _calculate_congestion_level(self, vehicle_count: int, avg_speed: float) -> str:
        """Calculate congestion level based on vehicle count and speed"""
        # Combine vehicle count and speed for congestion assessment
        if vehicle_count > 40 or avg_speed < 20:
            return 'high'
        elif vehicle_count > 20 or avg_speed < 35:
            return 'medium'
        else:
            return 'low'
            
    def _generate_density_map(self, image: np.ndarray, contours: list) -> Dict[str, Any]:
        """Generate traffic density map"""
        # Create density map overlay
        density_map = np.zeros((image.shape[0], image.shape[1]), dtype=np.uint8)
        
        for contour in contours:
            # Fill contour with density value
            cv2.drawContours(density_map, [contour], -1, 255, -1)
            
        # Apply Gaussian blur for smooth density map
        density_map = cv2.GaussianBlur(density_map, (15, 15), 0)
        
        # Calculate density statistics
        total_pixels = density_map.size
        dense_pixels = np.sum(density_map > 128)
        density_percentage = (dense_pixels / total_pixels) * 100
        
        return {
            'density_percentage': density_percentage,
            'high_density_areas': int(dense_pixels / 1000),  # Number of high-density regions
            'average_density': np.mean(density_map) / 255.0
        }
        
    def _generate_mock_analysis(self, intersection_id: str) -> Dict[str, Any]:
        """Generate mock analysis for demo purposes"""
        vehicle_count = random.randint(10, 60)
        avg_speed = random.uniform(15, 60)
        
        return {
            'intersection_id': intersection_id,
            'vehicle_count': vehicle_count,
            'average_speed': avg_speed,
            'congestion_level': self._calculate_congestion_level(vehicle_count, avg_speed),
            'timestamp': datetime.now().isoformat(),
            'analysis_method': 'mock_simulation',
            'confidence': random.uniform(0.8, 0.9),
            'density_map': {
                'density_percentage': random.uniform(5, 40),
                'high_density_areas': random.randint(1, 8),
                'average_density': random.uniform(0.1, 0.6)
            },
            'image_dimensions': {
                'width': 1920,
                'height': 1080
            }
        }
        
    async def process_video_stream(self, stream_url: str, intersection_id: str):
        """Process video stream for real-time traffic analysis"""
        # This would integrate with actual camera feeds
        # For demo purposes, we'll simulate stream processing
        print(f"Processing video stream for {intersection_id} from {stream_url}")
        
        # Simulate real-time processing
        while True:
            try:
                # In real implementation, you would capture frames from stream
                analysis_result = self._generate_mock_analysis(intersection_id)
                yield analysis_result
                
                # Wait for next frame
                await asyncio.sleep(1)  # 1 FPS for demo
                
            except Exception as e:
                print(f"Stream processing error: {e}")
                await asyncio.sleep(5)  # Wait before retry
                
    async def detect_incidents(self, image: np.ndarray) -> Dict[str, Any]:
        """Detect traffic incidents from image analysis"""
        # This would implement accident detection, stalled vehicles, etc.
        # For demo purposes, we'll simulate incident detection
        
        incident_types = ['accident', 'stalled_vehicle', 'road_blockage', 'none']
        detected_incident = random.choice(incident_types)
        
        if detected_incident == 'none':
            return {
                'incident_detected': False,
                'incident_type': None,
                'confidence': 0.0
            }
        else:
            return {
                'incident_detected': True,
                'incident_type': detected_incident,
                'confidence': random.uniform(0.6, 0.9),
                'location': {
                    'x': random.randint(100, 800),
                    'y': random.randint(100, 600)
                }
            }