#!/usr/bin/env python3
"""
Simple ML Training Script
Trains traffic prediction models with real API data
"""

import asyncio
import json
import requests
import time
from datetime import datetime

def train_ml_models():
    """Train ML models using the backend API"""
    
    # Backend API URL
    BASE_URL = "http://localhost:8000"
    
    print("🚦 Urban Flow Visor - ML Training")
    print("=" * 50)
    
    # Check if backend is running
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        if response.status_code == 200:
            print("✅ Backend server is running")
        else:
            print("❌ Backend server is not responding properly")
            return False
    except requests.exceptions.RequestException:
        print("❌ Backend server is not running. Please start it first.")
        print("   Run: cd backend && python run.py")
        return False
    
    # Step 1: Collect training data
    print("\n📊 Step 1: Collecting training data...")
    try:
        response = requests.post(f"{BASE_URL}/api/ml/collect-data", json={"days": 7})
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Collected {result.get('data_points_collected', 0)} data points")
        else:
            print(f"❌ Data collection failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Data collection error: {e}")
    
    # Step 2: Train ML models
    print("\n🧠 Step 2: Training ML models...")
    try:
        response = requests.post(f"{BASE_URL}/api/ml/train", json={"epochs": 50})
        if response.status_code == 200:
            result = response.json()
            print("✅ ML training started successfully")
            print(f"   Training ID: {result.get('training_id', 'N/A')}")
            print(f"   Estimated time: {result.get('estimated_time_minutes', 'N/A')} minutes")
        else:
            print(f"❌ ML training failed: {response.status_code}")
    except Exception as e:
        print(f"❌ ML training error: {e}")
    
    # Step 3: Check training status
    print("\n📈 Step 3: Monitoring training progress...")
    for i in range(10):  # Check for up to 5 minutes
        try:
            response = requests.get(f"{BASE_URL}/api/ml/model-status")
            if response.status_code == 200:
                result = response.json()
                status = result.get('training_status', 'unknown')
                print(f"   Status: {status}")
                
                if status == 'completed':
                    print("✅ Training completed successfully!")
                    print(f"   Model accuracy: {result.get('model_accuracy', 'N/A')}")
                    print(f"   Validation loss: {result.get('validation_loss', 'N/A')}")
                    break
                elif status == 'failed':
                    print("❌ Training failed")
                    break
                else:
                    print("   ⏳ Training in progress...")
                    
        except Exception as e:
            print(f"   Status check error: {e}")
        
        time.sleep(30)  # Wait 30 seconds between checks
    
    # Step 4: Validate with SUMO (optional)
    print("\n🧪 Step 4: Validating models with SUMO...")
    try:
        response = requests.post(f"{BASE_URL}/api/testing/validate-ml-model")
        if response.status_code == 200:
            result = response.json()
            validation = result.get('validation_report', {})
            print("✅ Model validation completed")
            print(f"   Overall score: {validation.get('model_performance', {}).get('overall_score', 0) * 100:.1f}%")
        else:
            print(f"❌ Validation failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Validation error: {e}")
    
    print("\n🎯 Training process completed!")
    print("🌐 Access the dashboard at: http://localhost:8082")
    print("📊 View ML training results in the ML Training Dashboard")
    
    return True

if __name__ == "__main__":
    train_ml_models()