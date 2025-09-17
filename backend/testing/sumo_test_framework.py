import asyncio
import subprocess
import os
import json
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import logging
from pathlib import Path

from ..sumo_integration.sumo_interface import SUMOSimulator
from ..ml.training_pipeline import TrafficMLTrainer

class SUMOTestFramework:
    """Comprehensive testing framework using SUMO simulations"""
    
    def __init__(self):
        self.sumo_simulator = SUMOSimulator()
        self.ml_trainer = TrafficMLTrainer()
        self.test_results_dir = "test_results"
        self.scenarios_dir = "test_scenarios"
        
        # Create directories
        for dir_path in [self.test_results_dir, self.scenarios_dir]:
            os.makedirs(dir_path, exist_ok=True)
        
        # Setup logging
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
        
        # Define test scenarios
        self.test_scenarios = self._define_test_scenarios()
    
    def _define_test_scenarios(self) -> List[Dict[str, Any]]:
        """Define comprehensive test scenarios"""
        return [
            {
                'name': 'baseline_intersection',
                'type': 'single_intersection',
                'description': 'Standard intersection with moderate traffic',
                'intersection': {
                    'id': 'TEST_INT_001',
                    'latitude': 12.9716,
                    'longitude': 77.5946
                },
                'traffic_config': {
                    'vehicle_count': 150,
                    'simulation_time': 3600,
                    'traffic_light_timing': {'green_ns': 30, 'green_ew': 30, 'yellow': 5}
                },
                'expected_metrics': {
                    'avg_speed': 25,
                    'throughput': 140,
                    'waiting_time': 45
                }
            },
            {
                'name': 'rush_hour_congestion',
                'type': 'single_intersection',
                'description': 'High traffic during rush hour conditions',
                'intersection': {
                    'id': 'TEST_INT_002',
                    'latitude': 12.9352,
                    'longitude': 77.6245
                },
                'traffic_config': {
                    'vehicle_count': 300,
                    'simulation_time': 3600,
                    'traffic_light_timing': {'green_ns': 45, 'green_ew': 45, 'yellow': 5}
                },
                'expected_metrics': {
                    'avg_speed': 15,
                    'throughput': 280,
                    'waiting_time': 120
                }
            },
            {
                'name': 'light_traffic_night',
                'type': 'single_intersection',
                'description': 'Low traffic conditions during night time',
                'intersection': {
                    'id': 'TEST_INT_003',
                    'latitude': 12.9083,
                    'longitude': 77.6510
                },
                'traffic_config': {
                    'vehicle_count': 50,
                    'simulation_time': 3600,
                    'traffic_light_timing': {'green_ns': 20, 'green_ew': 20, 'yellow': 3}
                },
                'expected_metrics': {
                    'avg_speed': 40,
                    'throughput': 48,
                    'waiting_time': 10
                }
            },
            {
                'name': 'incident_scenario',
                'type': 'single_intersection',
                'description': 'Traffic incident reducing capacity',
                'intersection': {
                    'id': 'TEST_INT_004',
                    'latitude': 12.9279,
                    'longitude': 77.6271
                },
                'traffic_config': {
                    'vehicle_count': 200,
                    'simulation_time': 3600,
                    'traffic_light_timing': {'green_ns': 35, 'green_ew': 35, 'yellow': 5},
                    'incident_config': {
                        'blocked_lanes': 1,
                        'capacity_reduction': 0.5,
                        'incident_duration': 600
                    }
                },
                'expected_metrics': {
                    'avg_speed': 12,
                    'throughput': 150,
                    'waiting_time': 180
                }
            },
            {
                'name': 'city_grid_network',
                'type': 'city_network',
                'description': 'Multiple interconnected intersections',
                'intersections': [
                    {'id': 'CITY_INT_001', 'latitude': 12.9716, 'longitude': 77.5946},
                    {'id': 'CITY_INT_002', 'latitude': 12.9352, 'longitude': 77.6245},
                    {'id': 'CITY_INT_003', 'latitude': 12.9083, 'longitude': 77.6510},
                    {'id': 'CITY_INT_004', 'latitude': 12.9279, 'longitude': 77.6271}
                ],
                'traffic_config': {
                    'total_vehicles': 800,
                    'simulation_time': 7200,
                    'traffic_light_timing': {'green_ns': 30, 'green_ew': 30, 'yellow': 5}
                },
                'expected_metrics': {
                    'avg_speed': 22,
                    'throughput': 750,
                    'waiting_time': 60
                }
            }
        ]
    
    async def run_single_intersection_test(self, scenario: Dict[str, Any]) -> Dict[str, Any]:
        """Run test for single intersection scenario"""
        self.logger.info(f"Running test: {scenario['name']}")
        
        intersection = scenario['intersection']
        traffic_config = scenario['traffic_config']
        
        # Create SUMO network
        network_file = self.sumo_simulator.create_intersection_network(
            intersection['id'], intersection['coordinates']
        )
        
        # Update traffic light timing
        self.sumo_simulator._update_traffic_light_timing(
            intersection['id'], traffic_config['traffic_light_timing']
        )
        
        # Generate traffic routes
        route_file = self.sumo_simulator.generate_traffic_routes(
            intersection['id'], 
            traffic_config['vehicle_count'], 
            traffic_config['simulation_time']
        )
        
        # Handle incident scenario
        if 'incident_config' in traffic_config:
            self._apply_incident_config(intersection['id'], traffic_config['incident_config'])
        
        # Run simulation
        simulation_result = self.sumo_simulator.run_simulation(
            intersection['id'], 
            traffic_config['simulation_time']
        )
        
        # Calculate performance metrics
        performance_metrics = self._calculate_performance_metrics(
            simulation_result, scenario['expected_metrics']
        )
        
        # Test AI optimization
        optimization_result = await self._test_ai_optimization(intersection['id'])
        
        test_result = {
            'scenario_name': scenario['name'],
            'scenario_type': scenario['type'],
            'description': scenario['description'],
            'test_timestamp': datetime.now().isoformat(),
            'simulation_result': simulation_result,
            'performance_metrics': performance_metrics,
            'optimization_result': optimization_result,
            'test_passed': self._evaluate_test_pass(performance_metrics)
        }
        
        return test_result
    
    async def run_city_network_test(self, scenario: Dict[str, Any]) -> Dict[str, Any]:
        """Run test for city network scenario"""
        self.logger.info(f"Running city network test: {scenario['name']}")
        
        intersections = scenario['intersections']
        traffic_config = scenario['traffic_config']
        
        # Create city network
        network_file = self.sumo_simulator.create_city_network(intersections)
        
        # Generate city traffic
        route_file = self.sumo_simulator.generate_city_traffic(
            intersections, traffic_config['total_vehicles']
        )
        
        # Run simulation (simplified for city network)
        city_simulation_result = self._run_city_simulation(
            intersections, traffic_config
        )
        
        # Calculate performance metrics
        performance_metrics = self._calculate_performance_metrics(
            city_simulation_result, scenario['expected_metrics']
        )
        
        # Test coordinated optimization
        coordination_result = await self._test_coordinated_optimization(intersections)
        
        test_result = {
            'scenario_name': scenario['name'],
            'scenario_type': scenario['type'],
            'description': scenario['description'],
            'test_timestamp': datetime.now().isoformat(),
            'simulation_result': city_simulation_result,
            'performance_metrics': performance_metrics,
            'coordination_result': coordination_result,
            'test_passed': self._evaluate_test_pass(performance_metrics)
        }
        
        return test_result
    
    def _apply_incident_config(self, intersection_id: str, incident_config: Dict[str, Any]):
        """Apply incident configuration to reduce capacity"""
        # This would modify the SUMO network to simulate incidents
        # For now, we'll adjust the traffic light timing to simulate reduced capacity
        timing = {
            'green_ns': 20,  # Reduced green time
            'green_ew': 20,  # Reduced green time
            'yellow': 5
        }
        self.sumo_simulator._update_traffic_light_timing(intersection_id, timing)
    
    def _run_city_simulation(self, intersections: List[Dict], 
                           traffic_config: Dict[str, Any]) -> Dict[str, Any]:
        """Run simulation for city network"""
        # Simplified city simulation - aggregate results from individual intersections
        total_vehicles = 0
        total_waiting_time = 0
        all_speeds = []
        
        for intersection in intersections:
            # Run individual intersection simulation
            simulation_result = self.sumo_simulator.run_simulation(
                intersection['id'], 
                traffic_config['simulation_time'] // len(intersections)
            )
            
            if simulation_result:
                total_vehicles += simulation_result.get('total_vehicles', 0)
                total_waiting_time += simulation_result.get('total_waiting_time', 0)
                all_speeds.append(simulation_result.get('average_speed', 0))
        
        # Calculate aggregated metrics
        avg_speed = np.mean(all_speeds) if all_speeds else 0
        
        return {
            'total_vehicles': total_vehicles,
            'average_speed': avg_speed,
            'total_waiting_time': total_waiting_time,
            'congestion_level': self._calculate_congestion_level(avg_speed)
        }
    
    def _calculate_performance_metrics(self, simulation_result: Dict[str, Any],
                                     expected_metrics: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate performance metrics compared to expected values"""
        
        if not simulation_result:
            return {'error': 'No simulation result available'}
        
        actual_vehicles = simulation_result.get('total_vehicles', 0)
        actual_speed = simulation_result.get('average_speed', 0)
        actual_waiting = simulation_result.get('total_waiting_time', 0)
        
        # Calculate accuracy percentages
        vehicle_accuracy = 1 - abs(actual_vehicles - expected_metrics['throughput']) / expected_metrics['throughput']
        speed_accuracy = 1 - abs(actual_speed - expected_metrics['avg_speed']) / expected_metrics['avg_speed']
        waiting_accuracy = 1 - abs(actual_waiting - expected_metrics['waiting_time']) / expected_metrics['waiting_time']
        
        # Calculate overall score
        overall_score = (vehicle_accuracy + speed_accuracy + waiting_accuracy) / 3
        
        return {
            'vehicle_accuracy': max(0, vehicle_accuracy),
            'speed_accuracy': max(0, speed_accuracy),
            'waiting_accuracy': max(0, waiting_accuracy),
            'overall_score': max(0, overall_score),
            'actual_metrics': {
                'vehicles': actual_vehicles,
                'avg_speed': actual_speed,
                'waiting_time': actual_waiting
            },
            'expected_metrics': expected_metrics
        }
    
    async def _test_ai_optimization(self, intersection_id: str) -> Dict[str, Any]:
        """Test AI optimization capabilities"""
        try:
            # Test different traffic light configurations
            optimization_result = self.sumo_simulator.optimize_traffic_light_timing(
                intersection_id, 
                {'green_ns': 30, 'green_ew': 30, 'yellow': 5}
            )
            
            return {
                'optimization_tested': True,
                'best_configuration': optimization_result.get('best_configuration'),
                'efficiency_improvement': optimization_result.get('improvement_percentage', 0),
                'all_results': optimization_result.get('all_results', [])
            }
        except Exception as e:
            self.logger.error(f"AI optimization test failed: {e}")
            return {
                'optimization_tested': False,
                'error': str(e)
            }
    
    async def _test_coordinated_optimization(self, intersections: List[Dict]) -> Dict[str, Any]:
        """Test coordinated optimization across multiple intersections"""
        try:
            # Test simple coordination by offsetting traffic light timings
            coordination_results = []
            
            for i, intersection in enumerate(intersections):
                # Create offset timing
                offset_timing = {
                    'green_ns': 30 + (i * 5),  # Staggered green times
                    'green_ew': 30 + (i * 5),
                    'yellow': 5
                }
                
                optimization_result = self.sumo_simulator.optimize_traffic_light_timing(
                    intersection['id'], offset_timing
                )
                
                coordination_results.append({
                    'intersection_id': intersection['id'],
                    'timing': offset_timing,
                    'efficiency': optimization_result.get('best_efficiency', 0)
                })
            
            return {
                'coordination_tested': True,
                'coordination_strategy': 'staggered_timing',
                'results': coordination_results
            }
        except Exception as e:
            self.logger.error(f"Coordinated optimization test failed: {e}")
            return {
                'coordination_tested': False,
                'error': str(e)
            }
    
    def _calculate_congestion_level(self, avg_speed: float) -> str:
        """Calculate congestion level from average speed"""
        if avg_speed > 30:
            return 'low'
        elif avg_speed > 15:
            return 'medium'
        else:
            return 'high'
    
    def _evaluate_test_pass(self, performance_metrics: Dict[str, Any]) -> bool:
        """Evaluate if test passes based on performance metrics"""
        overall_score = performance_metrics.get('overall_score', 0)
        return overall_score >= 0.7  # 70% accuracy threshold
    
    async def run_all_tests(self) -> Dict[str, Any]:
        """Run all test scenarios"""
        self.logger.info("Starting comprehensive test suite...")
        
        all_results = []
        passed_tests = 0
        failed_tests = 0
        
        for scenario in self.test_scenarios:
            try:
                if scenario['type'] == 'single_intersection':
                    result = await self.run_single_intersection_test(scenario)
                elif scenario['type'] == 'city_network':
                    result = await self.run_city_network_test(scenario)
                else:
                    self.logger.warning(f"Unknown scenario type: {scenario['type']}")
                    continue
                
                all_results.append(result)
                
                if result['test_passed']:
                    passed_tests += 1
                else:
                    failed_tests += 1
                    
            except Exception as e:
                self.logger.error(f"Test failed for scenario {scenario['name']}: {e}")
                failed_tests += 1
                all_results.append({
                    'scenario_name': scenario['name'],
                    'test_passed': False,
                    'error': str(e)
                })
        
        # Generate test report
        test_report = {
            'test_timestamp': datetime.now().isoformat(),
            'total_tests': len(self.test_scenarios),
            'passed_tests': passed_tests,
            'failed_tests': failed_tests,
            'success_rate': passed_tests / len(self.test_scenarios) if self.test_scenarios else 0,
            'test_results': all_results,
            'summary': self._generate_test_summary(all_results)
        }
        
        # Save test report
        report_path = f"{self.test_results_dir}/comprehensive_test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(report_path, 'w') as f:
            json.dump(test_report, f, indent=2)
        
        self.logger.info(f"Test suite completed. Success rate: {test_report['success_rate']:.2%}")
        
        return test_report
    
    def _generate_test_summary(self, test_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate summary statistics from test results"""
        
        total_scores = []
        optimization_improvements = []
        
        for result in test_results:
            if 'performance_metrics' in result:
                metrics = result['performance_metrics']
                if 'overall_score' in metrics:
                    total_scores.append(metrics['overall_score'])
            
            if 'optimization_result' in result:
                opt_result = result['optimization_result']
                if 'efficiency_improvement' in opt_result:
                    optimization_improvements.append(opt_result['efficiency_improvement'])
        
        return {
            'avg_performance_score': np.mean(total_scores) if total_scores else 0,
            'max_performance_score': max(total_scores) if total_scores else 0,
            'min_performance_score': min(total_scores) if total_scores else 0,
            'avg_optimization_improvement': np.mean(optimization_improvements) if optimization_improvements else 0,
            'optimization_success_rate': len([imp for imp in optimization_improvements if imp > 0]) / len(optimization_improvements) if optimization_improvements else 0
        }
    
    def generate_test_scenarios_file(self):
        """Generate test scenarios configuration file"""
        scenarios_file = f"{self.scenarios_dir}/test_scenarios_config.json"
        
        with open(scenarios_file, 'w') as f:
            json.dump(self.test_scenarios, f, indent=2)
        
        self.logger.info(f"Test scenarios saved to {scenarios_file}")
    
    async def validate_ml_model_with_sumo(self) -> Dict[str, Any]:
        """Validate ML model predictions against SUMO simulations"""
        self.logger.info("Validating ML model with SUMO simulations...")
        
        if not self.ml_trainer.is_trained:
            self.logger.warning("ML model not trained. Running quick training...")
            # Quick training with minimal data
            await self.ml_trainer.full_training_pipeline(days=7)
        
        # Test different traffic conditions
        validation_scenarios = [
            {'intersection_id': 'TEST_INT_001', 'vehicle_count': 100, 'description': 'light traffic'},
            {'intersection_id': 'TEST_INT_002', 'vehicle_count': 200, 'description': 'moderate traffic'},
            {'intersection_id': 'TEST_INT_003', 'vehicle_count': 300, 'description': 'heavy traffic'},
            {'intersection_id': 'TEST_INT_004', 'vehicle_count': 400, 'description': 'congested traffic'}
        ]
        
        validation_results = []
        
        for scenario in validation_scenarios:
            try:
                # Get ML prediction
                ml_prediction = await self.ml_trainer.predict_traffic_scenario(
                    scenario['intersection_id'], 
                    {'vehicle_count': scenario['vehicle_count']}
                )
                
                # Run SUMO simulation
                intersection = {
                    'id': scenario['intersection_id'],
                    'latitude': 12.9716,
                    'longitude': 77.5946
                }
                
                network_file = self.sumo_simulator.create_intersection_network(
                    scenario['intersection_id'], intersection['coordinates']
                )
                
                route_file = self.sumo_simulator.generate_traffic_routes(
                    scenario['intersection_id'], scenario['vehicle_count'], 3600
                )
                
                sumo_result = self.sumo_simulator.run_simulation(scenario['intersection_id'], 3600)
                
                # Compare results
                comparison = {
                    'scenario': scenario['description'],
                    'ml_prediction': ml_prediction,
                    'sumo_result': {
                        'vehicle_count': sumo_result.get('total_vehicles', 0),
                        'average_speed': sumo_result.get('average_speed', 0),
                        'congestion_level': sumo_result.get('congestion_level', 'unknown')
                    },
                    'prediction_accuracy': {
                        'vehicle_error': abs(ml_prediction['predicted_vehicles'] - sumo_result.get('total_vehicles', 0)),
                        'speed_error': abs(ml_prediction['predicted_speed'] - sumo_result.get('average_speed', 0)),
                        'congestion_match': ml_prediction['congestion_level'] == sumo_result.get('congestion_level', 'unknown')
                    }
                }
                
                validation_results.append(comparison)
                
            except Exception as e:
                self.logger.error(f"Validation failed for {scenario['description']}: {e}")
                validation_results.append({
                    'scenario': scenario['description'],
                    'error': str(e)
                })
        
        # Calculate overall accuracy
        if validation_results:
            avg_vehicle_error = np.mean([
                r['prediction_accuracy']['vehicle_error'] 
                for r in validation_results 
                if 'prediction_accuracy' in r
            ])
            avg_speed_error = np.mean([
                r['prediction_accuracy']['speed_error'] 
                for r in validation_results 
                if 'prediction_accuracy' in r
            ])
            congestion_accuracy = np.mean([
                r['prediction_accuracy']['congestion_match'] 
                for r in validation_results 
                if 'prediction_accuracy' in r
            ])
        else:
            avg_vehicle_error = avg_speed_error = congestion_accuracy = 0
        
        validation_report = {
            'validation_timestamp': datetime.now().isoformat(),
            'validation_results': validation_results,
            'overall_accuracy': {
                'avg_vehicle_error': avg_vehicle_error,
                'avg_speed_error': avg_speed_error,
                'congestion_accuracy': congestion_accuracy
            },
            'model_performance': {
                'vehicle_mae': avg_vehicle_error,
                'speed_mae': avg_speed_error,
                'congestion_accuracy': congestion_accuracy,
                'overall_score': (1 - avg_vehicle_error/100) * (1 - avg_speed_error/50) * congestion_accuracy
            }
        }
        
        # Save validation report
        validation_path = f"{self.test_results_dir}/ml_validation_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(validation_path, 'w') as f:
            json.dump(validation_report, f, indent=2)
        
        self.logger.info(f"ML validation complete. Overall score: {validation_report['model_performance']['overall_score']:.3f}")
        
        return validation_report