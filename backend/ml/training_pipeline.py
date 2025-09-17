import asyncio
import pandas as pd
import numpy as np
import tensorflow as tf
from sklearn.preprocessing import StandardScaler, MinMaxScaler
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
import joblib
import os
from datetime import datetime, timedelta
from typing import Dict, List, Any, Tuple
import logging
import matplotlib.pyplot as plt
import seaborn as sns

from ..data_collection.traffic_collector import TrafficDataCollector, TrafficDataPoint
from ..sumo_integration.sumo_interface import SUMOSimulator

class TrafficMLTrainer:
    """ML model training pipeline for traffic prediction"""
    
    def __init__(self):
        self.data_collector = TrafficDataCollector()
        self.sumo_simulator = SUMOSimulator()
        self.models_dir = "models"
        self.data_dir = "data"
        self.plots_dir = "plots"
        
        # Create directories
        for dir_path in [self.models_dir, self.data_dir, self.plots_dir]:
            os.makedirs(dir_path, exist_ok=True)
        
        # Setup logging
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
        
        # Initialize models
        self.traffic_predictor = None
        self.scaler = StandardScaler()
        self.is_trained = False
    
    async def collect_training_data(self, days: int = 30) -> pd.DataFrame:
        """Collect training data from multiple sources"""
        self.logger.info(f"Collecting training data for {days} days...")
        
        intersections = [
            {'id': 'INT001', 'latitude': 12.9716, 'longitude': 77.5946},
            {'id': 'INT002', 'latitude': 12.9352, 'longitude': 77.6245},
            {'id': 'INT003', 'latitude': 12.9083, 'longitude': 77.6510},
            {'id': 'INT004', 'latitude': 12.9279, 'longitude': 77.6271},
        ]
        
        # Collect from APIs
        all_data = []
        for day in range(days):
            day_data = []
            
            for intersection in intersections:
                # Get data from multiple sources
                api_data = await self.data_collector.collect_all_traffic_data([intersection])
                day_data.extend(api_data)
            
            all_data.extend(day_data)
            
            # Log progress
            if (day + 1) % 5 == 0:
                self.logger.info(f"Collected {len(day_data)} data points for day {day + 1}")
        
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
            'month': point.timestamp.month,
            'is_weekend': point.timestamp.weekday() >= 5,
            'is_rush_hour': self._is_rush_hour(point.timestamp.hour, point.timestamp.weekday())
        } for point in all_data])
        
        # Save raw data
        raw_data_path = f"{self.data_dir}/raw_traffic_data_{datetime.now().strftime('%Y%m%d')}.csv"
        df.to_csv(raw_data_path, index=False)
        self.logger.info(f"Saved raw data to {raw_data_path}")
        
        return df
    
    def _is_rush_hour(self, hour: int, day_of_week: int) -> bool:
        """Check if current time is rush hour"""
        if day_of_week >= 5:  # Weekend
            return False
        return (7 <= hour <= 9) or (17 <= hour <= 19)
    
    def preprocess_data(self, df: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """Preprocess data for ML training"""
        self.logger.info("Preprocessing data...")
        
        # Sort by timestamp
        df = df.sort_values('timestamp')
        
        # Feature engineering
        df['hour_sin'] = np.sin(2 * np.pi * df['hour'] / 24)
        df['hour_cos'] = np.cos(2 * np.pi * df['hour'] / 24)
        df['day_sin'] = np.sin(2 * np.pi * df['day_of_week'] / 7)
        df['day_cos'] = np.cos(2 * np.pi * df['day_of_week'] / 7)
        
        # Create lag features
        for lag in [1, 2, 3, 6, 12]:
            df[f'vehicle_count_lag_{lag}'] = df.groupby('intersection_id')['vehicle_count'].shift(lag)
            df[f'average_speed_lag_{lag}'] = df.groupby('intersection_id')['average_speed'].shift(lag)
        
        # Create rolling features
        df['vehicle_count_rolling_mean_3h'] = df.groupby('intersection_id')['vehicle_count'].rolling(window=3, min_periods=1).mean().reset_index(drop=True)
        df['average_speed_rolling_mean_3h'] = df.groupby('intersection_id')['average_speed'].rolling(window=3, min_periods=1).mean().reset_index(drop=True)
        
        # Drop rows with NaN values
        df = df.dropna()
        
        # Select features
        feature_columns = [
            'hour', 'day_of_week', 'month', 'is_weekend', 'is_rush_hour',
            'hour_sin', 'hour_cos', 'day_sin', 'day_cos',
            'vehicle_count_lag_1', 'vehicle_count_lag_2', 'vehicle_count_lag_3',
            'vehicle_count_lag_6', 'vehicle_count_lag_12',
            'average_speed_lag_1', 'average_speed_lag_2', 'average_speed_lag_3',
            'average_speed_lag_6', 'average_speed_lag_12',
            'vehicle_count_rolling_mean_3h', 'average_speed_rolling_mean_3h',
            'latitude', 'longitude'
        ]
        
        # Target variables
        target_columns = ['vehicle_count', 'average_speed']
        
        X = df[feature_columns].values
        y = df[target_columns].values
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X_scaled, y, test_size=0.2, random_state=42, shuffle=False
        )
        
        # Create sequences for LSTM
        X_train_seq, y_train_seq = self._create_sequences(X_train, y_train, sequence_length=24)
        X_test_seq, y_test_seq = self._create_sequences(X_test, y_test, sequence_length=24)
        
        self.logger.info(f"Data preprocessing complete. Train shape: {X_train_seq.shape}, Test shape: {X_test_seq.shape}")
        
        return X_train_seq, X_test_seq, y_train_seq, y_test_seq
    
    def _create_sequences(self, X: np.ndarray, y: np.ndarray, sequence_length: int) -> Tuple[np.ndarray, np.ndarray]:
        """Create sequences for LSTM training"""
        X_seq = []
        y_seq = []
        
        for i in range(len(X) - sequence_length):
            X_seq.append(X[i:i + sequence_length])
            y_seq.append(y[i + sequence_length])
        
        return np.array(X_seq), np.array(y_seq)
    
    def build_lstm_model(self, input_shape: Tuple[int, int]) -> tf.keras.Model:
        """Build LSTM model for traffic prediction"""
        self.logger.info("Building LSTM model...")
        
        model = tf.keras.Sequential([
            tf.keras.layers.LSTM(128, return_sequences=True, input_shape=input_shape),
            tf.keras.layers.Dropout(0.2),
            tf.keras.layers.LSTM(64, return_sequences=True),
            tf.keras.layers.Dropout(0.2),
            tf.keras.layers.LSTM(32, return_sequences=False),
            tf.keras.layers.Dropout(0.2),
            tf.keras.layers.Dense(64, activation='relu'),
            tf.keras.layers.Dense(32, activation='relu'),
            tf.keras.layers.Dense(2)  # vehicle_count and average_speed
        ])
        
        model.compile(
            optimizer='adam',
            loss='mse',
            metrics=['mae']
        )
        
        return model
    
    def train_lstm_model(self, X_train: np.ndarray, X_test: np.ndarray, 
                        y_train: np.ndarray, y_test: np.ndarray) -> Dict[str, Any]:
        """Train LSTM model"""
        self.logger.info("Training LSTM model...")
        
        # Build model
        model = self.build_lstm_model(X_train.shape[1:])
        
        # Callbacks
        callbacks = [
            tf.keras.callbacks.EarlyStopping(patience=10, restore_best_weights=True),
            tf.keras.callbacks.ReduceLROnPlateau(patience=5, factor=0.5)
        ]
        
        # Train model
        history = model.fit(
            X_train, y_train,
            validation_data=(X_test, y_test),
            epochs=100,
            batch_size=32,
            callbacks=callbacks,
            verbose=1
        )
        
        # Evaluate model
        train_loss = model.evaluate(X_train, y_train, verbose=0)
        test_loss = model.evaluate(X_test, y_test, verbose=0)
        
        self.logger.info(f"Train Loss: {train_loss}, Test Loss: {test_loss}")
        
        # Save model
        model_path = f"{self.models_dir}/traffic_lstm_model.h5"
        model.save(model_path)
        self.logger.info(f"Model saved to {model_path}")
        
        # Save scaler
        scaler_path = f"{self.models_dir}/feature_scaler.pkl"
        joblib.dump(self.scaler, scaler_path)
        
        # Plot training history
        self._plot_training_history(history)
        
        self.traffic_predictor = model
        self.is_trained = True
        
        return {
            'model': model,
            'train_loss': train_loss,
            'test_loss': test_loss,
            'history': history.history
        }
    
    def _plot_training_history(self, history: tf.keras.callbacks.History):
        """Plot training history"""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4))
        
        # Plot loss
        ax1.plot(history.history['loss'], label='Training Loss')
        ax1.plot(history.history['val_loss'], label='Validation Loss')
        ax1.set_title('Model Loss')
        ax1.set_xlabel('Epoch')
        ax1.set_ylabel('Loss')
        ax1.legend()
        
        # Plot MAE
        ax2.plot(history.history['mae'], label='Training MAE')
        ax2.plot(history.history['val_mae'], label='Validation MAE')
        ax2.set_title('Model MAE')
        ax2.set_xlabel('Epoch')
        ax2.set_ylabel('MAE')
        ax2.legend()
        
        plt.tight_layout()
        plt.savefig(f"{self.plots_dir}/training_history.png")
        plt.close()
    
    def train_random_forest_model(self, X_train: np.ndarray, X_test: np.ndarray,
                                 y_train: np.ndarray, y_test: np.ndarray) -> Dict[str, Any]:
        """Train Random Forest model for comparison"""
        self.logger.info("Training Random Forest model...")
        
        # Flatten sequences for Random Forest
        X_train_flat = X_train.reshape(X_train.shape[0], -1)
        X_test_flat = X_test.reshape(X_test.shape[0], -1)
        
        # Train separate models for each target
        models = {}
        scores = {}
        
        for i, target in enumerate(['vehicle_count', 'average_speed']):
            rf_model = RandomForestRegressor(
                n_estimators=100,
                max_depth=10,
                random_state=42
            )
            
            rf_model.fit(X_train_flat, y_train[:, i])
            
            # Evaluate
            train_score = rf_model.score(X_train_flat, y_train[:, i])
            test_score = rf_model.score(X_test_flat, y_test[:, i])
            
            models[target] = rf_model
            scores[target] = {'train_score': train_score, 'test_score': test_score}
            
            self.logger.info(f"Random Forest {target} - Train R²: {train_score:.3f}, Test R²: {test_score:.3f}")
        
        # Save models
        rf_path = f"{self.models_dir}/traffic_rf_model.pkl"
        joblib.dump(models, rf_path)
        
        return {
            'models': models,
            'scores': scores
        }
    
    async def validate_with_sumo(self, intersection_id: str) -> Dict[str, Any]:
        """Validate model predictions with SUMO simulations"""
        self.logger.info(f"Validating model with SUMO for intersection {intersection_id}")
        
        # Create SUMO network
        intersection = {
            'id': intersection_id,
            'latitude': 12.9716,
            'longitude': 77.5946
        }
        
        network_file = self.sumo_simulator.create_intersection_network(
            intersection_id, intersection['coordinates']
        )
        
        # Test different traffic scenarios
        scenarios = [
            {'vehicle_count': 50, 'name': 'light_traffic'},
            {'vehicle_count': 100, 'name': 'moderate_traffic'},
            {'vehicle_count': 200, 'name': 'heavy_traffic'},
            {'vehicle_count': 300, 'name': 'congested_traffic'}
        ]
        
        results = []
        
        for scenario in scenarios:
            self.logger.info(f"Testing scenario: {scenario['name']}")
            
            # Generate routes
            route_file = self.sumo_simulator.generate_traffic_routes(
                intersection_id, scenario['vehicle_count'], simulation_time=3600
            )
            
            # Run simulation
            sim_result = self.sumo_simulator.run_simulation(intersection_id, simulation_time=3600)
            
            if sim_result:
                # Get model prediction
                model_prediction = await self.predict_traffic_scenario(intersection_id, scenario)
                
                # Compare results
                comparison = {
                    'scenario': scenario['name'],
                    'actual_vehicles': sim_result['total_vehicles'],
                    'actual_speed': sim_result['average_speed'],
                    'predicted_vehicles': model_prediction['predicted_vehicles'],
                    'predicted_speed': model_prediction['predicted_speed'],
                    'vehicle_error': abs(sim_result['total_vehicles'] - model_prediction['predicted_vehicles']),
                    'speed_error': abs(sim_result['average_speed'] - model_prediction['predicted_speed']),
                    'congestion_match': sim_result['congestion_level'] == model_prediction['congestion_level']
                }
                
                results.append(comparison)
        
        # Calculate overall accuracy
        avg_vehicle_error = np.mean([r['vehicle_error'] for r in results])
        avg_speed_error = np.mean([r['speed_error'] for r in results])
        congestion_accuracy = np.mean([r['congestion_match'] for r in results])
        
        validation_results = {
            'intersection_id': intersection_id,
            'scenarios': results,
            'avg_vehicle_error': avg_vehicle_error,
            'avg_speed_error': avg_speed_error,
            'congestion_accuracy': congestion_accuracy,
            'model_performance': {
                'vehicle_mae': avg_vehicle_error,
                'speed_mae': avg_speed_error,
                'congestion_accuracy': congestion_accuracy
            }
        }
        
        # Save validation results
        validation_path = f"{self.data_dir}/sumo_validation_{intersection_id}.json"
        with open(validation_path, 'w') as f:
            json.dump(validation_results, f, indent=2)
        
        self.logger.info(f"SUMO validation complete. Vehicle MAE: {avg_vehicle_error:.2f}, Speed MAE: {avg_speed_error:.2f}")
        
        return validation_results
    
    async def predict_traffic_scenario(self, intersection_id: str, scenario: Dict) -> Dict[str, Any]:
        """Predict traffic for a given scenario"""
        if not self.is_trained:
            # Return mock prediction
            return {
                'predicted_vehicles': scenario['vehicle_count'] + np.random.randint(-20, 20),
                'predicted_speed': max(10, 50 - scenario['vehicle_count'] * 0.1 + np.random.randint(-10, 10)),
                'congestion_level': 'low' if scenario['vehicle_count'] < 100 else 'medium' if scenario['vehicle_count'] < 200 else 'high'
            }
        
        # Create input features
        current_hour = datetime.now().hour
        current_day = datetime.now().weekday()
        
        # Simplified feature vector (would need more sophisticated feature engineering)
        features = np.array([[
            current_hour, current_day, datetime.now().month,
            int(current_day >= 5),  # is_weekend
            int(self._is_rush_hour(current_hour, current_day)),  # is_rush_hour
            np.sin(2 * np.pi * current_hour / 24),  # hour_sin
            np.cos(2 * np.pi * current_hour / 24),  # hour_cos
            np.sin(2 * np.pi * current_day / 7),   # day_sin
            np.cos(2 * np.pi * current_day / 7),   # day_cos
            scenario['vehicle_count'],  # vehicle_count_lag_1
            50,  # average_speed_lag_1 (placeholder)
            scenario['vehicle_count'],  # vehicle_count_lag_2
            50,  # average_speed_lag_2 (placeholder)
            scenario['vehicle_count'],  # vehicle_count_lag_3
            50,  # average_speed_lag_3 (placeholder)
            scenario['vehicle_count'],  # vehicle_count_lag_6
            50,  # average_speed_lag_6 (placeholder)
            scenario['vehicle_count'],  # vehicle_count_lag_12
            50,  # average_speed_lag_12 (placeholder)
            scenario['vehicle_count'],  # vehicle_count_rolling_mean_3h
            50,  # average_speed_rolling_mean_3h
            12.9716,  # latitude
            77.5946   # longitude
        ]])
        
        # Scale features
        features_scaled = self.scaler.transform(features)
        
        # Create sequence (simplified)
        sequence = np.array([features_scaled] * 24)  # Repeat for sequence length
        
        # Make prediction
        prediction = self.traffic_predictor.predict(sequence.reshape(1, 24, 22))
        
        return {
            'predicted_vehicles': int(max(0, prediction[0][0])),
            'predicted_speed': max(5, prediction[0][1]),
            'congestion_level': self._calculate_congestion_level(prediction[0][1])
        }
    
    def _calculate_congestion_level(self, speed: float) -> str:
        """Calculate congestion level from speed"""
        if speed > 40:
            return 'low'
        elif speed > 25:
            return 'medium'
        else:
            return 'high'
    
    async def full_training_pipeline(self, days: int = 30) -> Dict[str, Any]:
        """Complete training pipeline"""
        self.logger.info("Starting full training pipeline...")
        
        # Step 1: Collect data
        raw_data = await self.collect_training_data(days)
        
        # Step 2: Preprocess data
        X_train, X_test, y_train, y_test = self.preprocess_data(raw_data)
        
        # Step 3: Train LSTM model
        lstm_results = self.train_lstm_model(X_train, X_test, y_train, y_test)
        
        # Step 4: Train Random Forest model
        rf_results = self.train_random_forest_model(X_train, X_test, y_train, y_test)
        
        # Step 5: Validate with SUMO
        sumo_results = await self.validate_with_sumo('INT001')
        
        # Step 6: Generate training report
        report = {
            'training_date': datetime.now().isoformat(),
            'data_points': len(raw_data),
            'training_period': f"{days} days",
            'lstm_results': {
                'train_loss': float(lstm_results['train_loss'][0]),
                'test_loss': float(lstm_results['test_loss'][0])
            },
            'random_forest_results': rf_results['scores'],
            'sumo_validation': sumo_results['model_performance'],
            'model_paths': {
                'lstm_model': f"{self.models_dir}/traffic_lstm_model.h5",
                'rf_model': f"{self.models_dir}/traffic_rf_model.pkl",
                'scaler': f"{self.models_dir}/feature_scaler.pkl"
            }
        }
        
        # Save report
        report_path = f"{self.data_dir}/training_report.json"
        with open(report_path, 'w') as f:
            json.dump(report, f, indent=2)
        
        self.logger.info("Training pipeline completed successfully!")
        
        return report