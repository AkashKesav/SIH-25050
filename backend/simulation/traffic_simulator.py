import random
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Any
import asyncio

class TrafficSimulator:
    def __init__(self):
        self.intersections = {}
        self.traffic_patterns = self._initialize_traffic_patterns()
        self.is_running = False
        
    def _initialize_traffic_patterns(self):
        """Initialize realistic traffic patterns"""
        return {
            'morning_rush': {
                'start': 7, 'end': 9,
                'multiplier': 2.5,
                'speed_reduction': 0.6
            },
            'evening_rush': {
                'start': 17, 'end': 19,
                'multiplier': 2.2,
                'speed_reduction': 0.65
            },
            'daytime': {
                'start': 10, 'end': 16,
                'multiplier': 1.3,
                'speed_reduction': 0.85
            },
            'night': {
                'start': 20, 'end': 6,
                'multiplier': 0.3,
                'speed_reduction': 1.1
            }
        }
        
    def generate_traffic_data(self, intersection_id: str) -> Dict[str, Any]:
        """Generate realistic traffic data for an intersection"""
        current_hour = datetime.now().hour
        
        # Determine current traffic pattern
        pattern = self._get_current_pattern(current_hour)
        
        # Generate base values
        base_vehicles = random.randint(15, 45)
        base_speed = random.randint(35, 55)
        
        # Apply pattern modifiers
        vehicle_count = int(base_vehicles * pattern['multiplier'])
        average_speed = max(5, base_speed * pattern['speed_reduction'])
        
        # Add some randomness
        vehicle_count += random.randint(-10, 10)
        average_speed += random.randint(-5, 5)
        
        # Ensure values are within realistic bounds
        vehicle_count = max(0, min(vehicle_count, 100))
        average_speed = max(5, min(average_speed, 80))
        
        # Determine congestion level
        congestion_level = self._calculate_congestion_level(vehicle_count, average_speed)
        
        return {
            'intersection_id': intersection_id,
            'vehicle_count': vehicle_count,
            'average_speed': round(average_speed, 1),
            'congestion_level': congestion_level,
            'timestamp': datetime.now().isoformat(),
            'pattern': pattern['name'],
            'confidence': random.uniform(0.85, 0.98)
        }
        
    def _get_current_pattern(self, hour: int) -> Dict[str, Any]:
        """Get current traffic pattern based on time"""
        for pattern_name, pattern_data in self.traffic_patterns.items():
            if pattern_data['start'] <= hour < pattern_data['end']:
                return {
                    'name': pattern_name,
                    'multiplier': pattern_data['multiplier'],
                    'speed_reduction': pattern_data['speed_reduction']
                }
        
        # Default pattern
        return {
            'name': 'normal',
            'multiplier': 1.0,
            'speed_reduction': 1.0
        }
        
    def _calculate_congestion_level(self, vehicle_count: int, average_speed: float) -> str:
        """Calculate congestion level based on vehicle count and speed"""
        # Combined metric for congestion assessment
        congestion_score = (vehicle_count / 100) + (1 - average_speed / 80)
        
        if congestion_score > 0.7:
            return 'high'
        elif congestion_score > 0.4:
            return 'medium'
        else:
            return 'low'
            
    def simulate_traffic_lights(self, intersection_id: str) -> Dict[str, Any]:
        """Simulate traffic light behavior and optimization"""
        current_hour = datetime.now().hour
        pattern = self._get_current_pattern(current_hour)
        
        # Base timing
        base_green_duration = 60  # seconds
        base_yellow_duration = 5
        base_red_duration = 65
        
        # Adjust based on traffic pattern
        if pattern['name'] == 'morning_rush' or pattern['name'] == 'evening_rush':
            green_duration = int(base_green_duration * 1.3)
            red_duration = int(base_red_duration * 0.8)
        elif pattern['name'] == 'night':
            green_duration = int(base_green_duration * 0.5)
            red_duration = int(base_red_duration * 1.5)
        else:
            green_duration = base_green_duration
            red_duration = base_red_duration
            
        # Current phase simulation
        current_time = datetime.now()
        cycle_time = (green_duration + yellow_duration + red_duration)
        current_phase_time = (current_time.second % cycle_time)
        
        if current_phase_time < green_duration:
            current_phase = 'green'
            next_phase_in = green_duration - current_phase_time
        elif current_phase_time < green_duration + yellow_duration:
            current_phase = 'yellow'
            next_phase_in = green_duration + yellow_duration - current_phase_time
        else:
            current_phase = 'red'
            next_phase_in = cycle_time - current_phase_time
            
        return {
            'intersection_id': intersection_id,
            'current_phase': current_phase,
            'phase_duration': {
                'green': green_duration,
                'yellow': yellow_duration,
                'red': red_duration
            },
            'next_phase_in': next_phase_in,
            'pattern': pattern['name'],
            'optimization_applied': pattern['name'] != 'normal'
        }
        
    def simulate_incidents(self) -> List[Dict[str, Any]]:
        """Simulate random traffic incidents"""
        incidents = []
        
        # Random incident generation
        if random.random() < 0.1:  # 10% chance of incident
            incident_types = ['accident', 'stalled_vehicle', 'road_work', 'weather_related']
            severity_levels = ['minor', 'moderate', 'major']
            
            incident = {
                'id': f"INC_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                'type': random.choice(incident_types),
                'severity': random.choice(severity_levels),
                'location': {
                    'intersection_id': random.choice(['INT001', 'INT002', 'INT003', 'INT004']),
                    'coordinates': {
                        'lat': random.uniform(12.9, 13.0),
                        'lng': random.uniform(77.5, 77.7)
                    }
                },
                'timestamp': datetime.now().isoformat(),
                'estimated_duration': random.randint(15, 120),  # minutes
                'impact_on_traffic': random.uniform(0.1, 0.8)  # 0-1 scale
            }
            incidents.append(incident)
            
        return incidents
        
    def generate_city_wide_metrics(self) -> Dict[str, Any]:
        """Generate city-wide traffic metrics"""
        # Simulate data for all intersections
        all_intersections = ['INT001', 'INT002', 'INT003', 'INT004']
        total_vehicles = 0
        total_speed = 0
        congestion_counts = {'low': 0, 'medium': 0, 'high': 0}
        
        for intersection_id in all_intersections:
            data = self.generate_traffic_data(intersection_id)
            total_vehicles += data['vehicle_count']
            total_speed += data['average_speed']
            congestion_counts[data['congestion_level']] += 1
            
        # Calculate metrics
        avg_vehicles_per_intersection = total_vehicles / len(all_intersections)
        avg_speed = total_speed / len(all_intersections)
        
        # Calculate overall congestion level
        total_intersections = len(all_intersections)
        high_congestion_percentage = (congestion_counts['high'] / total_intersections) * 100
        
        return {
            'total_vehicles': total_vehicles,
            'average_vehicles_per_intersection': round(avg_vehicles_per_intersection, 1),
            'average_speed': round(avg_speed, 1),
            'congestion_distribution': congestion_counts,
            'high_congestion_percentage': round(high_congestion_percentage, 1),
            'system_efficiency': max(0, min(100, 100 - high_congestion_percentage * 1.5)),
            'timestamp': datetime.now().isoformat(),
            'active_incidents': len(self.simulate_incidents())
        }
        
    async def start_simulation(self):
        """Start the traffic simulation"""
        self.is_running = True
        print("Traffic simulation started")
        
        while self.is_running:
            try:
                # Generate and store simulation data
                metrics = self.generate_city_wide_metrics()
                
                # Store metrics for later use
                self.latest_metrics = metrics
                
                # Wait for next cycle
                await asyncio.sleep(5)  # Update every 5 seconds
                
            except Exception as e:
                print(f"Simulation error: {e}")
                await asyncio.sleep(1)
                
    def stop_simulation(self):
        """Stop the traffic simulation"""
        self.is_running = False
        print("Traffic simulation stopped")
        
    def get_latest_metrics(self) -> Dict[str, Any]:
        """Get the latest simulation metrics"""
        return getattr(self, 'latest_metrics', self.generate_city_wide_metrics())
        
    def predict_future_traffic(self, intersection_id: str, hours_ahead: int) -> List[Dict[str, Any]]:
        """Predict future traffic patterns"""
        predictions = []
        current_time = datetime.now()
        
        for i in range(hours_ahead):
            future_time = current_time + timedelta(hours=i)
            future_hour = future_time.hour
            
            # Get pattern for future hour
            pattern = self._get_current_pattern(future_hour)
            
            # Generate prediction
            base_vehicles = random.randint(15, 45)
            base_speed = random.randint(35, 55)
            
            predicted_vehicles = int(base_vehicles * pattern['multiplier'])
            predicted_speed = max(5, base_speed * pattern['speed_reduction'])
            
            predictions.append({
                'hour': future_hour,
                'time': future_time.strftime('%H:%M'),
                'predicted_vehicles': predicted_vehicles,
                'predicted_speed': round(predicted_speed, 1),
                'pattern': pattern['name'],
                'confidence': random.uniform(0.75, 0.95)
            })
            
        return predictions