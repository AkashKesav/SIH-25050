import os
import subprocess
import xml.etree.ElementTree as ET
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
import asyncio
import json
import logging
from pathlib import Path

class SUMOSimulator:
    """SUMO (Simulation of Urban MObility) integration for traffic simulation"""
    
    def __init__(self, sumo_home: str = None):
        self.sumo_home = sumo_home or os.getenv('SUMO_HOME', '')
        self.simulation_dir = "sumo_simulations"
        self.network_dir = f"{self.simulation_dir}/networks"
        self.route_dir = f"{self.simulation_dir}/routes"
        self.output_dir = f"{self.simulation_dir}/output"
        
        # Create directories
        for dir_path in [self.simulation_dir, self.network_dir, self.route_dir, self.output_dir]:
            os.makedirs(dir_path, exist_ok=True)
        
        # Setup logging
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
        
        # Check SUMO installation
        self._check_sumo_installation()
    
    def _check_sumo_installation(self):
        """Check if SUMO is properly installed"""
        try:
            result = subprocess.run(['sumo', '--version'], 
                                 capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                self.logger.info("SUMO is installed and accessible")
                return True
            else:
                self.logger.warning("SUMO installation check failed")
                return False
        except (subprocess.TimeoutExpired, FileNotFoundError):
            self.logger.warning("SUMO not found. Please install SUMO and set SUMO_HOME environment variable")
            return False
    
    def create_intersection_network(self, intersection_id: str, 
                                  coordinates: Dict[str, float],
                                  num_roads: int = 4) -> str:
        """Create a SUMO network for a single intersection"""
        
        # Generate network file
        network_file = f"{self.network_dir}/{intersection_id}_network.net.xml"
        
        # Create simple intersection network
        self._create_intersection_netxml(intersection_id, coordinates, network_file, num_roads)
        
        return network_file
    
    def _create_intersection_netxml(self, intersection_id: str, 
                                   coordinates: Dict[str, float],
                                   output_file: str, num_roads: int):
        """Create SUMO network XML file for intersection"""
        
        # Create root element
        net = ET.Element('net')
        
        # Add location information
        location = ET.SubElement(net, 'location')
        location.set('netOffset', '0.00,0.00')
        location.set('convBoundary', f'{coordinates["longitude"]-0.01},{coordinates["latitude"]-0.01},{coordinates["longitude"]+0.01},{coordinates["latitude"]+0.01}')
        location.set('origBoundary', f'{coordinates["longitude"]-0.01},{coordinates["latitude"]-0.01},{coordinates["longitude"]+0.01},{coordinates["latitude"]+0.01}')
        location.set('projParameter', '+proj=longlat +datum=WGS84')
        
        # Create intersection node
        node_id = f"{intersection_id}_center"
        node = ET.SubElement(net, 'node')
        node.set('id', node_id)
        node.set('x', '0.00')
        node.set('y', '0.00')
        node.set('type', 'traffic_light')
        
        # Create edge nodes
        edge_nodes = []
        for i in range(num_roads):
            angle = (2 * np.pi * i) / num_roads
            x = 200 * np.cos(angle)
            y = 200 * np.sin(angle)
            
            edge_node = ET.SubElement(net, 'node')
            edge_node_id = f"{intersection_id}_edge_{i}"
            edge_node.set('id', edge_node_id)
            edge_node.set('x', str(x))
            edge_node.set('y', str(y))
            edge_nodes.append(edge_node_id)
        
        # Create edges
        for i, edge_node_id in enumerate(edge_nodes):
            # Edge towards intersection
            edge_in = ET.SubElement(net, 'edge')
            edge_in.set('id', f"{intersection_id}_in_{i}")
            edge_in.set('from', edge_node_id)
            edge_in.set('to', node_id)
            edge_in.set('numLanes', '2')
            edge_in.set('speed', '13.89')  # 50 km/h in m/s
            
            # Edge away from intersection
            edge_out = ET.SubElement(net, 'edge')
            edge_out.set('id', f"{intersection_id}_out_{i}")
            edge_out.set('from', node_id)
            edge_out.set('to', edge_node_id)
            edge_out.set('numLanes', '2')
            edge_out.set('speed', '13.89')
        
        # Add traffic light logic
        tl_logic = ET.SubElement(net, 'tlLogic')
        tl_logic.set('id', node_id)
        tl_logic.set('type', 'static')
        tl_logic.set('programID', '0')
        tl_logic.set('offset', '0')
        
        # Add phases
        phases = [
            'rrrrGGGGrrrr',  # North-South green
            'GGGGrrrrGGGG',  # East-West green
            'rrrrYYYYrrrr',  # North-South yellow
            'YYYYrrrrYYYY'   # East-West yellow
        ]
        
        durations = [30, 30, 5, 5]
        
        for i, (phase, duration) in enumerate(zip(phases, durations)):
            phase_elem = ET.SubElement(tl_logic, 'phase')
            phase_elem.set('duration', str(duration))
            phase_elem.set('state', phase)
            phase_elem.set('minDur', str(duration))
            phase_elem.set('maxDur', str(duration))
        
        # Write to file
        tree = ET.ElementTree(net)
        tree.write(output_file, encoding='utf-8', xml_declaration=True)
        
        self.logger.info(f"Created SUMO network: {output_file}")
    
    def generate_traffic_routes(self, intersection_id: str, 
                               vehicle_count: int, simulation_time: int) -> str:
        """Generate traffic routes for SUMO simulation"""
        
        route_file = f"{self.route_dir}/{intersection_id}_routes.rou.xml"
        
        # Create routes XML
        routes = ET.Element('routes')
        
        # Add vehicle types
        vehicle_types = [
            {'id': 'car', 'length': '5.0', 'maxSpeed': '13.89', 'accel': '2.6', 'decel': '4.5'},
            {'id': 'truck', 'length': '12.0', 'maxSpeed': '11.11', 'accel': '1.0', 'decel': '3.0'},
            {'id': 'bus', 'length': '10.0', 'maxSpeed': '11.11', 'accel': '1.5', 'decel': '3.5'}
        ]
        
        for vtype in vehicle_types:
            vtype_elem = ET.SubElement(routes, 'vType')
            for key, value in vtype.items():
                vtype_elem.set(key, value)
        
        # Generate routes for each direction
        for i in range(4):  # 4 directions
            for j in range(4):  # 4 destinations
                if i != j:
                    route_elem = ET.SubElement(routes, 'route')
                    route_elem.set('id', f'route_{i}_{j}')
                    route_elem.set('edges', f'{intersection_id}_in_{i} {intersection_id}_out_{j}')
        
        # Generate vehicles
        vehicles_per_route = vehicle_count // 12  # 12 possible routes
        
        for route_idx in range(12):
            for vehicle_idx in range(vehicles_per_route):
                vehicle_elem = ET.SubElement(routes, 'vehicle')
                vehicle_elem.set('id', f'veh_{route_idx}_{vehicle_idx}')
                vehicle_elem.set('type', np.random.choice(['car', 'car', 'truck', 'bus'], 
                                                           p=[0.8, 0.8, 0.15, 0.05]))
                vehicle_elem.set('route', f'route_{route_idx}')
                vehicle_elem.set('depart', str(np.random.randint(0, simulation_time)))
                vehicle_elem.set('color', np.random.choice(['red', 'blue', 'green', 'yellow', 'orange']))
        
        # Write to file
        tree = ET.ElementTree(routes)
        tree.write(route_file, encoding='utf-8', xml_declaration=True)
        
        self.logger.info(f"Generated traffic routes: {route_file}")
        return route_file
    
    def run_simulation(self, intersection_id: str, simulation_time: int = 3600) -> Dict[str, Any]:
        """Run SUMO simulation and return results"""
        
        network_file = f"{self.network_dir}/{intersection_id}_network.net.xml"
        route_file = f"{self.route_dir}/{intersection_id}_routes.rou.xml"
        output_file = f"{self.output_dir}/{intersection_id}_output.xml"
        
        # Check if files exist
        if not os.path.exists(network_file):
            self.logger.error(f"Network file not found: {network_file}")
            return {}
        
        if not os.path.exists(route_file):
            self.logger.error(f"Route file not found: {route_file}")
            return {}
        
        # Build SUMO command
        sumo_cmd = [
            'sumo',
            '--net-file', network_file,
            '--route-files', route_file,
            '--xml-output', output_file,
            '--time-to-teleport', '300',
            '--step-length', '1.0',
            '--end', str(simulation_time),
            '--verbose', 'true'
        ]
        
        try:
            # Run simulation
            self.logger.info(f"Running SUMO simulation for {intersection_id}")
            result = subprocess.run(sumo_cmd, capture_output=True, text=True, timeout=300)
            
            if result.returncode == 0:
                self.logger.info("SUMO simulation completed successfully")
                return self._parse_simulation_output(output_file, intersection_id)
            else:
                self.logger.error(f"SUMO simulation failed: {result.stderr}")
                return {}
                
        except subprocess.TimeoutExpired:
            self.logger.error("SUMO simulation timed out")
            return {}
        except Exception as e:
            self.logger.error(f"SUMO simulation error: {e}")
            return {}
    
    def _parse_simulation_output(self, output_file: str, intersection_id: str) -> Dict[str, Any]:
        """Parse SUMO simulation output XML"""
        
        if not os.path.exists(output_file):
            self.logger.warning(f"Output file not found: {output_file}")
            return {}
        
        try:
            tree = ET.parse(output_file)
            root = tree.getroot()
            
            # Initialize metrics
            total_vehicles = 0
            total_waiting_time = 0
            avg_speed = 0
            max_speed = 0
            min_speed = float('inf')
            speed_data = []
            
            # Parse timestep data
            timestep_data = []
            for timestep in root.findall('timestep'):
                time = float(timestep.get('time'))
                vehicles = timestep.findall('vehicle')
                
                current_speeds = []
                waiting_vehicles = 0
                
                for vehicle in vehicles:
                    speed = float(vehicle.get('speed', 0))
                    waiting_time = float(vehicle.get('waitingTime', 0))
                    
                    current_speeds.append(speed)
                    speed_data.append(speed)
                    
                    if waiting_time > 0:
                        waiting_vehicles += 1
                        total_waiting_time += waiting_time
                
                if current_speeds:
                    avg_current_speed = np.mean(current_speeds)
                    max_speed = max(max_speed, max(current_speeds))
                    min_speed = min(min_speed, min(current_speeds))
                    
                    timestep_data.append({
                        'time': time,
                        'vehicle_count': len(vehicles),
                        'avg_speed': avg_current_speed,
                        'waiting_vehicles': waiting_vehicles
                    })
            
            # Calculate final metrics
            total_vehicles = len(speed_data)
            if speed_data:
                avg_speed = np.mean(speed_data)
                max_speed = max(speed_data)
                min_speed = min(speed_data)
            
            # Determine congestion level
            congestion_level = self._calculate_congestion_level(avg_speed)
            
            return {
                'intersection_id': intersection_id,
                'simulation_time': timestep_data[-1]['time'] if timestep_data else 0,
                'total_vehicles': total_vehicles,
                'average_speed': avg_speed,
                'max_speed': max_speed,
                'min_speed': min_speed,
                'total_waiting_time': total_waiting_time,
                'congestion_level': congestion_level,
                'timestep_data': timestep_data,
                'efficiency_metrics': self._calculate_efficiency_metrics(timestep_data)
            }
            
        except Exception as e:
            self.logger.error(f"Error parsing SUMO output: {e}")
            return {}
    
    def _calculate_congestion_level(self, avg_speed: float) -> str:
        """Calculate congestion level based on average speed"""
        if avg_speed > 10:
            return 'low'
        elif avg_speed > 5:
            return 'medium'
        else:
            return 'high'
    
    def _calculate_efficiency_metrics(self, timestep_data: List[Dict]) -> Dict[str, float]:
        """Calculate traffic efficiency metrics"""
        if not timestep_data:
            return {}
        
        # Calculate throughput
        total_vehicles = max([data['vehicle_count'] for data in timestep_data])
        
        # Calculate average waiting time per vehicle
        total_waiting = sum([data['waiting_vehicles'] for data in timestep_data])
        avg_waiting = total_waiting / total_vehicles if total_vehicles > 0 else 0
        
        # Calculate speed consistency
        speeds = [data['avg_speed'] for data in timestep_data if data['avg_speed'] > 0]
        speed_consistency = 1.0 - (np.std(speeds) / np.mean(speeds)) if speeds else 0
        
        return {
            'throughput': total_vehicles,
            'avg_waiting_time': avg_waiting,
            'speed_consistency': speed_consistency,
            'efficiency_score': (total_vehicles / max(avg_waiting, 1)) * speed_consistency
        }
    
    def optimize_traffic_light_timing(self, intersection_id: str, 
                                     current_timing: Dict[str, int]) -> Dict[str, Any]:
        """Use SUMO to test different traffic light timings and find optimal"""
        
        # Test different timing configurations
        test_configurations = [
            {'green_ns': 25, 'green_ew': 25, 'yellow': 5},
            {'green_ns': 30, 'green_ew': 30, 'yellow': 5},
            {'green_ns': 35, 'green_ew': 25, 'yellow': 5},
            {'green_ns': 25, 'green_ew': 35, 'yellow': 5},
            {'green_ns': 40, 'green_ew': 20, 'yellow': 5},
            {'green_ns': 20, 'green_ew': 40, 'yellow': 5},
        ]
        
        best_config = None
        best_efficiency = -1
        
        results = []
        
        for config in test_configurations:
            # Update traffic light timing in network file
            self._update_traffic_light_timing(intersection_id, config)
            
            # Run simulation
            simulation_result = self.run_simulation(intersection_id, simulation_time=1800)
            
            if simulation_result:
                efficiency = simulation_result.get('efficiency_metrics', {}).get('efficiency_score', 0)
                results.append({
                    'config': config,
                    'efficiency': efficiency,
                    'avg_speed': simulation_result.get('average_speed', 0),
                    'total_vehicles': simulation_result.get('total_vehicles', 0)
                })
                
                if efficiency > best_efficiency:
                    best_efficiency = efficiency
                    best_config = config
        
        return {
            'best_configuration': best_config,
            'best_efficiency': best_efficiency,
            'all_results': results,
            'improvement_percentage': ((best_efficiency - results[0]['efficiency']) / results[0]['efficiency'] * 100) if results else 0
        }
    
    def _update_traffic_light_timing(self, intersection_id: str, config: Dict[str, int]):
        """Update traffic light timing in network file"""
        network_file = f"{self.network_dir}/{intersection_id}_network.net.xml"
        
        if not os.path.exists(network_file):
            return
        
        try:
            tree = ET.parse(network_file)
            root = tree.getroot()
            
            # Find traffic light logic
            tl_logic = root.find('.//tlLogic')
            if tl_logic is not None:
                # Update phases
                phases = tl_logic.findall('phase')
                if len(phases) >= 2:
                    phases[0].set('duration', str(config['green_ns']))
                    phases[1].set('duration', str(config['green_ew']))
                    if len(phases) >= 4:
                        phases[2].set('duration', str(config['yellow']))
                        phases[3].set('duration', str(config['yellow']))
                
                # Save updated network
                tree.write(network_file, encoding='utf-8', xml_declaration=True)
                
        except Exception as e:
            self.logger.error(f"Error updating traffic light timing: {e}")
    
    def create_city_network(self, intersections: List[Dict]) -> str:
        """Create a larger city network with multiple intersections"""
        
        network_file = f"{self.network_dir}/city_network.net.xml"
        
        # Create more complex network
        self._create_city_netxml(intersections, network_file)
        
        return network_file
    
    def _create_city_netxml(self, intersections: List[Dict], output_file: str):
        """Create city network XML file"""
        
        net = ET.Element('net')
        
        # Add location
        location = ET.SubElement(net, 'location')
        location.set('netOffset', '0.00,0.00')
        location.set('convBoundary', '0.00,0.00,1000.00,1000.00')
        location.set('origBoundary', '0.00,0.00,1000.00,1000.00')
        location.set('projParameter', '+proj=longlat +datum=WGS84')
        
        # Create intersection nodes
        intersection_nodes = {}
        for i, intersection in enumerate(intersections):
            x = 200 + (i % 3) * 300
            y = 200 + (i // 3) * 300
            
            node = ET.SubElement(net, 'node')
            node_id = f"intersection_{i}"
            node.set('id', node_id)
            node.set('x', str(x))
            node.set('y', str(y))
            node.set('type', 'traffic_light')
            
            intersection_nodes[intersection['id']] = node_id
        
        # Create connecting roads
        for i, intersection in enumerate(intersections):
            node_id = intersection_nodes[intersection['id']]
            
            # Connect to adjacent intersections
            for j, other_intersection in enumerate(intersections):
                if i != j:
                    other_node_id = intersection_nodes[other_intersection['id']]
                    
                    # Calculate distance (simplified)
                    distance = abs(i - j)
                    if distance == 1 or (i % 3 == 0 and j % 3 == 0):  # Connect adjacent
                        # Create bidirectional edge
                        edge1 = ET.SubElement(net, 'edge')
                        edge1.set('id', f"edge_{i}_{j}")
                        edge1.set('from', node_id)
                        edge1.set('to', other_node_id)
                        edge1.set('numLanes', '2')
                        edge1.set('speed', '13.89')
                        
                        edge2 = ET.SubElement(net, 'edge')
                        edge2.set('id', f"edge_{j}_{i}")
                        edge2.set('from', other_node_id)
                        edge2.set('to', node_id)
                        edge2.set('numLanes', '2')
                        edge2.set('speed', '13.89')
        
        # Write to file
        tree = ET.ElementTree(net)
        tree.write(output_file, encoding='utf-8', xml_declaration=True)
        
        self.logger.info(f"Created city network: {output_file}")
    
    def generate_city_traffic(self, intersections: List[Dict], vehicle_count: int) -> str:
        """Generate traffic for city network"""
        
        route_file = f"{self.route_dir}/city_routes.rou.xml"
        
        # Create routes XML
        routes = ET.Element('routes')
        
        # Add vehicle types
        vehicle_types = [
            {'id': 'car', 'length': '5.0', 'maxSpeed': '13.89', 'accel': '2.6', 'decel': '4.5'},
            {'id': 'truck', 'length': '12.0', 'maxSpeed': '11.11', 'accel': '1.0', 'decel': '3.0'},
            {'id': 'bus', 'length': '10.0', 'maxSpeed': '11.11', 'accel': '1.5', 'decel': '3.5'}
        ]
        
        for vtype in vehicle_types:
            vtype_elem = ET.SubElement(routes, 'vType')
            for key, value in vtype.items():
                vtype_elem.set(key, value)
        
        # Generate routes between intersections
        for i in range(len(intersections)):
            for j in range(len(intersections)):
                if i != j:
                    route_elem = ET.SubElement(routes, 'route')
                    route_elem.set('id', f'route_{i}_{j}')
                    route_elem.set('edges', f'edge_{i}_{j}')
        
        # Generate vehicles
        vehicles_per_route = vehicle_count // (len(intersections) * (len(intersections) - 1))
        
        for i in range(len(intersections)):
            for j in range(len(intersections)):
                if i != j:
                    for vehicle_idx in range(vehicles_per_route):
                        vehicle_elem = ET.SubElement(routes, 'vehicle')
                        vehicle_elem.set('id', f'veh_{i}_{j}_{vehicle_idx}')
                        vehicle_elem.set('type', np.random.choice(['car', 'car', 'truck', 'bus'], 
                                                           p=[0.8, 0.8, 0.15, 0.05]))
                        vehicle_elem.set('route', f'route_{i}_{j}')
                        vehicle_elem.set('depart', str(np.random.randint(0, 3600)))
                        vehicle_elem.set('color', np.random.choice(['red', 'blue', 'green', 'yellow', 'orange']))
        
        # Write to file
        tree = ET.ElementTree(routes)
        tree.write(route_file, encoding='utf-8', xml_declaration=True)
        
        self.logger.info(f"Generated city traffic routes: {route_file}")
        return route_file