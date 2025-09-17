# 🚦 Urban Flow Visor - AI Traffic Management System

## Overview

Urban Flow Visor is an intelligent traffic management system that uses computer vision, machine learning, and reinforcement learning to optimize traffic signal timings and reduce congestion in urban areas.

## Features

### 🤖 AI-Powered Traffic Management
- **Computer Vision**: Real-time traffic analysis using OpenCV and deep learning
- **Traffic Prediction**: LSTM-based neural networks for traffic forecasting
- **Signal Optimization**: Reinforcement learning for adaptive traffic light control
- **Anomaly Detection**: AI-powered incident detection and alerts

### 🌐 Real-World Data Integration
- **Multiple Traffic APIs**: TomTom, Mapbox, OpenRouteService integration
- **OpenStreetMap**: Static traffic infrastructure data
- **Historical Simulation**: Time-based traffic pattern generation
- **Data Pipeline**: Automated collection and preprocessing

### 🧪 SUMO Simulation Testing
- **Comprehensive Testing**: 5+ pre-defined traffic scenarios
- **Traffic Light Optimization**: AI-powered signal timing optimization
- **City Network Simulation**: Multi-intersection coordination
- **Model Validation**: ML model performance validation
- **Performance Metrics**: Detailed analytics and reporting

### 📊 Smart Dashboard
- **Real-time Monitoring**: Live traffic data and analytics
- **Interactive Map**: Traffic density visualization with heat maps
- **Traffic Light Control**: Manual and AI-optimized signal timing
- **Camera Feeds**: Live camera monitoring with analysis
- **Predictive Analytics**: 24-hour traffic forecasting
- **Performance Metrics**: System efficiency and congestion reduction tracking

### 🔧 Technical Components
- **Backend**: FastAPI with Python for ML and CV processing
- **Frontend**: React with TypeScript and modern UI components
- **Machine Learning**: TensorFlow/Keras for traffic prediction
- **Computer Vision**: OpenCV for vehicle detection and analysis
- **Simulation**: Realistic traffic pattern simulation
- **Data Collection**: Multi-source traffic API integration
- **SUMO Integration**: Professional traffic simulation testing
- **Testing Framework**: Comprehensive validation and benchmarking

## Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │   Backend API   │    │   ML/CV Engine  │
│   (React)       │◄──►│   (FastAPI)     │◄──►│   (Python)      │
│                 │    │                 │    │                 │
│ • Dashboard     │    │ • REST API      │    │ • Traffic       │
│ • Real-time UI  │    │ • Data Processing│    │   Prediction    │
│ • Controls      │    │ • Integration   │    │ • Computer      │
│ • Analytics     │    │ • WebSocket     │    │   Vision        │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         │                       │                       │
         └───────────────────────┼───────────────────────┘
                                 │
                    ┌─────────────────┐
                    │   Simulation    │
                    │   Engine        │
                    │                 │
                    │ • Traffic       │
                    │   Patterns      │
                    │ • Incident      │
                    │   Generation   │
                    └─────────────────┘
```

## Quick Start

### Prerequisites
- Python 3.8+
- Node.js 16+
- npm or yarn

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd urban-flow-visor
   ```

2. **Run setup script**
   - **Windows**: `setup.bat`
   - **Linux/Mac**: `setup.sh`

3. **Start the backend**
   ```bash
   cd backend
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   python run.py
   ```

4. **Start the frontend**
   ```bash
   npm run dev
   ```

5. **Access the application**
   - Frontend: http://localhost:5173
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

## API Endpoints

### Traffic Data
- `GET /api/traffic/data` - Get real-time traffic data
- `GET /api/traffic/lights` - Get traffic light status
- `PUT /api/traffic/lights/{id}` - Update traffic light timing

### Analytics
- `GET /api/analytics` - Get system analytics
- `GET /api/predictions/{intersection_id}` - Get traffic predictions

### Computer Vision
- `POST /api/vision/analyze` - Analyze traffic image
- `POST /api/vision/analyze-upload` - Upload and analyze image

### Camera Feeds
- `GET /api/cameras` - Get camera feed status

### Machine Learning
- `POST /api/ml/train` - Train ML models with traffic data
- `POST /api/ml/collect-data` - Collect training data
- `GET /api/ml/model-status` - Get model training status

### SUMO Simulation
- `POST /api/sumo/create-network` - Create SUMO network
- `POST /api/sumo/run-simulation` - Run SUMO simulation
- `POST /api/sumo/optimize-timing` - Optimize traffic light timing

### Testing Framework
- `POST /api/testing/run-all-tests` - Run comprehensive test suite
- `POST /api/testing/run-single-test` - Run specific test scenario
- `POST /api/testing/validate-ml-model` - Validate ML with SUMO
- `GET /api/testing/test-scenarios` - Get available test scenarios
- `GET /api/testing/test-results` - Get test results

### Data Collection
- `POST /api/data/collect-real-time` - Collect real-time traffic data
- `GET /api/data/api-status` - Check API key status

### System
- `GET /api/health` - Health check

## Key Components

### 1. Traffic Prediction Engine (`backend/ml/traffic_predictor.py`)
- LSTM neural network for traffic forecasting
- Reinforcement learning for signal optimization
- Pattern recognition and anomaly detection

### 2. Computer Vision Module (`backend/cv/traffic_analyzer.py`)
- Vehicle detection and counting
- Speed estimation
- Congestion level analysis
- Incident detection

### 3. Traffic Simulator (`backend/simulation/traffic_simulator.py`)
- Realistic traffic pattern generation
- Time-based traffic simulation
- Incident simulation
- City-wide metrics calculation

### 4. Dashboard Components
- **MainDashboard**: Overview with real-time metrics
- **TrafficMap**: Interactive heat map visualization
- **TrafficLights**: Signal control interface
- **TrafficPrediction**: AI forecasting display
- **VisionAnalysis**: Computer vision interface
- **CameraFeed**: Live camera monitoring
- **MLTrainingDashboard**: ML model training interface
- **SUMOTestingDashboard**: SUMO simulation testing interface

### 5. Data Collection (`backend/data_collection/traffic_collector.py`)
- **Multi-API Integration**: TomTom, Mapbox, OpenRouteService
- **Real-time Data**: Live traffic data collection
- **Historical Simulation**: Time-based pattern generation
- **Data Preprocessing**: Feature engineering and normalization

### 6. SUMO Integration (`backend/sumo_integration/sumo_interface.py`)
- **Network Generation**: Automatic SUMO network creation
- **Traffic Simulation**: Realistic traffic flow simulation
- **Signal Optimization**: AI-powered timing optimization
- **Result Analysis**: Performance metrics calculation

### 7. Training Pipeline (`backend/ml/training_pipeline.py`)
- **Data Collection**: Automated data gathering
- **Model Training**: LSTM and Random Forest training
- **SUMO Validation**: Model performance testing
- **Performance Metrics**: Comprehensive evaluation

### 8. Testing Framework (`backend/testing/sumo_test_framework.py`)
- **Test Scenarios**: Pre-defined traffic situations
- **Automated Testing**: Comprehensive test execution
- **Model Validation**: ML model performance validation
- **Reporting**: Detailed test results and analytics

## Configuration

### Environment Variables
- `VITE_API_URL`: Backend API URL (default: http://localhost:8000)

### Backend Configuration
- Model paths in `traffic_predictor.py`
- Camera feed URLs in configuration files
- Simulation parameters in `traffic_simulator.py`

## Expected Outcomes

The system is designed to achieve:
- **10% reduction** in average commute time
- **Real-time traffic monitoring** across all intersections
- **AI-optimized signal timing** for better traffic flow
- **Incident detection** with automatic alerts
- **Comprehensive analytics** for traffic authorities

## Technical Feasibility

The system uses proven technologies:
- **Computer Vision**: OpenCV with pre-trained models
- **Machine Learning**: TensorFlow/Keras with LSTM networks
- **Backend**: FastAPI for high-performance API
- **Frontend**: React with modern UI frameworks
- **Integration**: RESTful APIs with WebSocket support

## Development

### Adding New Features
1. Backend: Add new endpoints in `main.py`
2. ML: Extend models in `ml/` directory
3. CV: Add new analysis in `cv/` directory
4. Frontend: Create new components in `src/components/`

### Testing
- Frontend: `npm run test`
- Backend: `python -m pytest`
- Build: `npm run build`

## Project Information

**Problem Statement ID**: 25050  
**Title**: Smart Traffic Management System for Urban Congestion  
**Organization**: Government of Odisha - Electronics & IT Department  

**Description**: Design an AI-based traffic management system to optimize signal timings and reduce congestion in urban areas. The system should analyze real-time traffic data from cameras and IoT sensors to predict and mitigate bottlenecks.

**Expected Outcome**: A software prototype reducing average commute time by 10% in a simulated urban environment, with a dashboard for traffic authorities to monitor and control signals.

**Technical Feasibility**: Uses computer vision (e.g., OpenCV) and reinforcement learning for traffic prediction, integrated with existing traffic camera networks.

## License

This project is part of the Government of Odisha - Electronics & IT Department initiative for smart traffic management.

## Support

For technical support or feature requests, please refer to the project documentation or contact the development team.

---

**Note**: This is a prototype system designed for demonstration purposes. In a production environment, additional security measures, scalability considerations, and real-world integration would be required.