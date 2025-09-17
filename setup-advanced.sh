#!/bin/bash

echo "🚦 Urban Flow Visor - AI Traffic Management System with SUMO Integration"
echo "============================================================================"

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not installed."
    echo "Please install Python 3.8+ from https://www.python.org/"
    exit 1
fi

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is required but not installed."
    echo "Please install Node.js 16+ from https://nodejs.org/"
    exit 1
fi

# Check if SUMO is installed
if ! command -v sumo &> /dev/null; then
    echo "⚠️  SUMO is not installed. SUMO is required for traffic simulation testing."
    echo "Please install SUMO from https://sumo.dlr.de/docs/Downloads.php"
    echo "After installation, set the SUMO_HOME environment variable."
    echo ""
    read -p "Do you want to continue without SUMO? (y/n): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

echo "✅ Python and Node.js are installed"

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p backend/models
mkdir -p backend/data
mkdir -p backend/plots
mkdir -p backend/sumo_simulations/networks
mkdir -p backend/sumo_simulations/routes
mkdir -p backend/sumo_simulations/output
mkdir -p backend/test_results
mkdir -p backend/test_scenarios

# Install backend dependencies
echo "📦 Installing backend dependencies..."
cd backend
if [ ! -d "venv" ]; then
    python3 -m venv venv
fi
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip

# Install Python dependencies
pip install -r requirements.txt

# Check for optional API keys
echo "🔑 Checking for API keys..."
if [ -z "$TOMTOM_API_KEY" ]; then
    echo "⚠️  TOMTOM_API_KEY not set. TomTom traffic data will not be available."
    echo "Get a free API key from https://developer.tomtom.com/"
fi

if [ -z "$MAPBOX_API_KEY" ]; then
    echo "⚠️  MAPBOX_API_KEY not set. Mapbox traffic data will not be available."
    echo "Get a free API key from https://www.mapbox.com/"
fi

if [ -z "$ORS_API_KEY" ]; then
    echo "⚠️  ORS_API_KEY not set. OpenRouteService data will not be available."
    echo "Get a free API key from https://openrouteservice.org/"
fi

# Install frontend dependencies
echo "📦 Installing frontend dependencies..."
cd ..
npm install

# Create environment file if it doesn't exist
if [ ! -f ".env" ]; then
    echo "📝 Creating environment configuration..."
    cat > .env << EOF
VITE_API_URL=http://localhost:8000
# Optional: Add your API keys here
# TOMTOM_API_KEY=your_tomtom_api_key
# MAPBOX_API_KEY=your_mapbox_api_key
# ORS_API_KEY=your_ors_api_key
# SUMO_HOME=/path/to/sumo
EOF
fi

echo "🎯 Setup complete!"
echo ""
echo "🚀 Quick Start Guide:"
echo "1. Backend: cd backend && source venv/bin/activate && python run.py"
echo "2. Frontend: npm run dev"
echo ""
echo "🌐 Access Points:"
echo "• Frontend Dashboard: http://localhost:5173"
echo "• Backend API: http://localhost:8000"
echo "• API Documentation: http://localhost:8000/docs"
echo ""
echo "🧪 Testing Features:"
echo "• ML Training: Use the ML Training Dashboard"
echo "• SUMO Testing: Use the SUMO Testing Dashboard"
echo "• Real Data: Collect data from traffic APIs"
echo ""
echo "📚 Documentation:"
echo "• See README.md for detailed usage instructions"
echo "• Check API docs at /docs endpoint"
echo ""
echo "🔧 Optional Configuration:"
echo "• Set API keys in .env file for real traffic data"
echo "• Install SUMO for advanced traffic simulation"
echo "• Configure model parameters in backend/ml/"
echo ""
echo "✨ Happy traffic optimizing!"