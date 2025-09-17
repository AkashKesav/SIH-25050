import asyncio
import aiohttp
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
import os
from typing import Dict, List, Any, Optional
import logging
from dataclasses import dataclass

@dataclass
class TrafficDataPoint:
    """Structured traffic data from various sources"""
    timestamp: datetime
    intersection_id: str
    latitude: float
    longitude: float
    vehicle_count: int
    average_speed: float
    congestion_level: str
    data_source: str
    confidence_score: float

class TrafficDataCollector:
    """Collects real-time traffic data from multiple public APIs"""
    
    def __init__(self):
        self.api_keys = {
            'tomtom': os.getenv('TOMTOM_API_KEY', ''),
            'mapbox': os.getenv('MAPBOX_API_KEY', ''),
            'openrouteservice': os.getenv('ORS_API_KEY', ''),
        }
        self.cache_dir = "data/traffic_cache"
        self.cache_duration = timedelta(minutes=5)
        
        # Create cache directory
        os.makedirs(self.cache_dir, exist_ok=True)
        
        # Setup logging
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
        
    async def collect_all_traffic_data(self, intersections: List[Dict]) -> List[TrafficDataPoint]:
        """Collect traffic data from all available sources"""
        tasks = []
        
        for intersection in intersections:
            tasks.extend([
                self._get_tomtom_traffic_data(intersection),
                self._get_mapbox_traffic_data(intersection),
                self._get_openstreetmap_data(intersection),
                self._get_simulated_historical_data(intersection)
            ])
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Filter out exceptions and process valid results
        traffic_data = []
        for result in results:
            if isinstance(result, Exception):
                self.logger.warning(f"Data collection error: {result}")
            elif isinstance(result, list):
                traffic_data.extend(result)
            elif result:
                traffic_data.append(result)
        
        return traffic_data
    
    async def _get_tomtom_traffic_data(self, intersection: Dict) -> Optional[TrafficDataPoint]:
        """Get traffic data from TomTom API"""
        if not self.api_keys['tomtom']:
            return None
            
        try:
            url = "https://api.tomtom.com/traffic/services/4/flowSegmentData/absolute/10/json"
            params = {
                'key': self.api_keys['tomtom'],
                'point': f"{intersection['latitude']},{intersection['longitude']}",
                'unit': 'KMPH'
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        
                        flow_data = data.get('flowSegmentData', {})
                        current_speed = flow_data.get('currentSpeed', 0)
                        free_flow_speed = flow_data.get('freeFlowSpeed', 50)
                        confidence = flow_data.get('confidence', 0.5)
                        
                        # Calculate congestion level
                        speed_ratio = current_speed / max(free_flow_speed, 1)
                        if speed_ratio > 0.8:
                            congestion_level = 'low'
                        elif speed_ratio > 0.5:
                            congestion_level = 'medium'
                        else:
                            congestion_level = 'high'
                        
                        # Estimate vehicle count based on speed and road type
                        vehicle_count = self._estimate_vehicle_count(current_speed, intersection)
                        
                        return TrafficDataPoint(
                            timestamp=datetime.now(),
                            intersection_id=intersection['id'],
                            latitude=intersection['latitude'],
                            longitude=intersection['longitude'],
                            vehicle_count=vehicle_count,
                            average_speed=current_speed,
                            congestion_level=congestion_level,
                            data_source='tomtom',
                            confidence_score=confidence
                        )
        except Exception as e:
            self.logger.error(f"TomTom API error: {e}")
            
        return None
    
    async def _get_mapbox_traffic_data(self, intersection: Dict) -> Optional[TrafficDataPoint]:
        """Get traffic data from Mapbox API"""
        if not self.api_keys['mapbox']:
            return None
            
        try:
            # Mapbox Traffic API endpoint
            url = f"https://api.mapbox.com/directions/v5/mapbox/driving/{intersection['longitude']},{intersection['latitude']};{intersection['longitude']+0.01},{intersection['latitude']+0.01}"
            params = {
                'access_token': self.api_keys['mapbox'],
                'annotations': 'duration,speed',
                'overview': 'simplified'
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        
                        routes = data.get('routes', [])
                        if routes:
                            route = routes[0]
                            legs = route.get('legs', [])
                            if legs:
                                leg = legs[0]
                                annotation = leg.get('annotation', {})
                                speeds = annotation.get('speed', [])
                                
                                if speeds:
                                    avg_speed = np.mean(speeds)
                                    
                                    # Estimate vehicle count
                                    vehicle_count = self._estimate_vehicle_count(avg_speed, intersection)
                                    
                                    return TrafficDataPoint(
                                        timestamp=datetime.now(),
                                        intersection_id=intersection['id'],
                                        latitude=intersection['latitude'],
                                        longitude=intersection['longitude'],
                                        vehicle_count=vehicle_count,
                                        average_speed=avg_speed,
                                        congestion_level=self._calculate_congestion_level(avg_speed),
                                        data_source='mapbox',
                                        confidence_score=0.8
                                    )
        except Exception as e:
            self.logger.error(f"Mapbox API error: {e}")
            
        return None
    
    async def _get_openstreetmap_data(self, intersection: Dict) -> Optional[TrafficDataPoint]:
        """Get traffic data from OpenStreetMap (via Overpass API)"""
        try:
            # Overpass API query for traffic-related data
            overpass_url = "https://overpass-api.de/api/interpreter"
            query = f"""
            [out:json][timeout:25];
            (
              way["highway"~"^(primary|secondary|tertiary|residential)"](around:500,{intersection['latitude']},{intersection['longitude']});
              way["maxspeed"](around:500,{intersection['latitude']},{intersection['longitude']});
            );
            out body;
            """
            
            async with aiohttp.ClientSession() as session:
                async with session.post(overpass_url, data={'data': query}) as response:
                    if response.status == 200:
                        data = await response.json()
                        
                        # Process OSM data to estimate traffic conditions
                        ways = data.get('elements', [])
                        if ways:
                            avg_speed_limit = self._calculate_avg_speed_limit(ways)
                            
                            # Simulate traffic based on road characteristics
                            vehicle_count = self._estimate_vehicle_count_osm(ways, intersection)
                            
                            return TrafficDataPoint(
                                timestamp=datetime.now(),
                                intersection_id=intersection['id'],
                                latitude=intersection['latitude'],
                                longitude=intersection['longitude'],
                                vehicle_count=vehicle_count,
                                average_speed=avg_speed_limit * 0.7,  # Assume 70% of speed limit
                                congestion_level=self._calculate_congestion_level(avg_speed_limit * 0.7),
                                data_source='openstreetmap',
                                confidence_score=0.6
                            )
        except Exception as e:
            self.logger.error(f"OpenStreetMap API error: {e}")
            
        return None
    
    async def _get_simulated_historical_data(self, intersection: Dict) -> Optional[TrafficDataPoint]:
        """Generate simulated historical traffic data based on time patterns"""
        current_hour = datetime.now().hour
        current_day = datetime.now().weekday()
        
        # Define traffic patterns
        weekday_patterns = {
            'morning_rush': (7, 9, 2.5),
            'daytime': (10, 16, 1.3),
            'evening_rush': (17, 19, 2.2),
            'night': (20, 6, 0.3)
        }
        
        weekend_patterns = {
            'daytime': (10, 18, 1.5),
            'night': (19, 9, 0.4)
        }
        
        # Determine base traffic multiplier
        base_multiplier = 1.0
        if current_day < 5:  # Weekday
            for pattern_name, (start, end, multiplier) in weekday_patterns.items():
                if start <= current_hour < end:
                    base_multiplier = multiplier
                    break
        else:  # Weekend
            for pattern_name, (start, end, multiplier) in weekend_patterns.items():
                if start <= current_hour < end:
                    base_multiplier = multiplier
                    break
        
        # Generate traffic data
        base_vehicles = 25
        base_speed = 45
        
        vehicle_count = int(base_vehicles * base_multiplier + np.random.randint(-10, 10))
        average_speed = max(10, base_speed / base_multiplier + np.random.randint(-10, 10))
        
        return TrafficDataPoint(
            timestamp=datetime.now(),
            intersection_id=intersection['id'],
            latitude=intersection['latitude'],
            longitude=intersection['longitude'],
            vehicle_count=max(0, vehicle_count),
            average_speed=average_speed,
            congestion_level=self._calculate_congestion_level(average_speed),
            data_source='historical_simulation',
            confidence_score=0.7
        )
    
    def _estimate_vehicle_count(self, speed: float, intersection: Dict) -> int:
        """Estimate vehicle count based on speed and intersection characteristics"""
        # Basic estimation based on speed and road type
        base_count = 30
        
        # Adjust based on speed (lower speed = more congestion = more vehicles)
        if speed < 20:
            base_count *= 2.0
        elif speed < 35:
            base_count *= 1.5
        elif speed > 50:
            base_count *= 0.7
        
        # Add randomness
        base_count += np.random.randint(-15, 15)
        
        return max(0, int(base_count))
    
    def _estimate_vehicle_count_osm(self, ways: List[Dict], intersection: Dict) -> int:
        """Estimate vehicle count from OpenStreetMap data"""
        # Count different road types
        road_types = {}
        for way in ways:
            tags = way.get('tags', {})
            highway = tags.get('highway', '')
            if highway:
                road_types[highway] = road_types.get(highway, 0) + 1
        
        # Base count on road infrastructure
        base_count = len(ways) * 5
        
        # Adjust for road types
        if 'primary' in road_types:
            base_count += 20
        if 'secondary' in road_types:
            base_count += 15
        if 'tertiary' in road_types:
            base_count += 10
        
        # Time-based adjustment
        current_hour = datetime.now().hour
        if 7 <= current_hour <= 9 or 17 <= current_hour <= 19:
            base_count *= 1.8
        
        return max(0, int(base_count + np.random.randint(-10, 10)))
    
    def _calculate_avg_speed_limit(self, ways: List[Dict]) -> float:
        """Calculate average speed limit from OSM ways"""
        speeds = []
        
        for way in ways:
            tags = way.get('tags', {})
            maxspeed = tags.get('maxspeed')
            
            if maxspeed:
                try:
                    # Extract numeric value
                    speed = float(maxspeed.replace('mph', '').replace('km/h', '').strip())
                    if 'mph' in maxspeed:
                        speed *= 1.609  # Convert to km/h
                    speeds.append(speed)
                except ValueError:
                    pass
        
        # Default speeds based on road type
        if not speeds:
            return 50  # Default urban speed limit
        
        return np.mean(speeds)
    
    def _calculate_congestion_level(self, speed: float) -> str:
        """Calculate congestion level based on speed"""
        if speed > 45:
            return 'low'
        elif speed > 25:
            return 'medium'
        else:
            return 'high'
    
    async def get_training_dataset(self, days: int = 30) -> pd.DataFrame:
        """Generate training dataset from collected data"""
        intersections = [
            {'id': 'INT001', 'latitude': 12.9716, 'longitude': 77.5946},
            {'id': 'INT002', 'latitude': 12.9352, 'longitude': 77.6245},
            {'id': 'INT003', 'latitude': 12.9083, 'longitude': 77.6510},
            {'id': 'INT004', 'latitude': 12.9279, 'longitude': 77.6271},
        ]
        
        all_data = []
        
        # Generate historical data
        for day in range(days):
            for hour in range(24):
                # Simulate data collection for this hour
                hour_data = []
                for intersection in intersections:
                    # Create timestamp for this hour
                    timestamp = datetime.now() - timedelta(days=day, hours=datetime.now().hour - hour)
                    
                    # Generate traffic data
                    traffic_point = await self._get_simulated_historical_data(intersection)
                    if traffic_point:
                        traffic_point.timestamp = timestamp
                        hour_data.append(traffic_point)
                
                all_data.extend(hour_data)
        
        # Convert to DataFrame
        df = pd.DataFrame([{
            'timestamp': point.timestamp,
            'intersection_id': point.intersection_id,
            'latitude': point.latitude,
            'longitude': point.longitude,
            'vehicle_count': point.vehicle_count,
            'average_speed': point.average_speed,
            'congestion_level': point.congestion_level,
            'data_source': point.data_source,
            'confidence_score': point.confidence_score,
            'hour': point.timestamp.hour,
            'day_of_week': point.timestamp.weekday(),
            'month': point.timestamp.month
        } for point in all_data])
        
        return df