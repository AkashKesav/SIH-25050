@echo off
echo 🚦 Urban Flow Visor - AI Traffic Management System with SUMO Integration
echo ============================================================================

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is required but not installed.
    echo Please install Python 3.8+ from https://www.python.org/
    pause
    exit /b 1
)

REM Check if Node.js is installed
node --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Node.js is required but not installed.
    echo Please install Node.js 16+ from https://nodejs.org/
    pause
    exit /b 1
)

REM Check if SUMO is installed
sumo --version >nul 2>&1
if errorlevel 1 (
    echo ⚠️  SUMO is not installed. SUMO is required for traffic simulation testing.
    echo Please install SUMO from https://sumo.dlr.de/docs/Downloads.php
    echo After installation, set the SUMO_HOME environment variable.
    echo.
    set /p continue="Do you want to continue without SUMO? (y/n): "
    if /i "%continue%" neq "y" (
        pause
        exit /b 1
    )
)

echo ✅ Python and Node.js are installed

REM Create necessary directories
echo 📁 Creating directories...
if not exist "backend\models" mkdir backend\models
if not exist "backend\data" mkdir backend\data
if not exist "backend\plots" mkdir backend\plots
if not exist "backend\sumo_simulations\networks" mkdir backend\sumo_simulations\networks
if not exist "backend\sumo_simulations\routes" mkdir backend\sumo_simulations\routes
if not exist "backend\sumo_simulations\output" mkdir backend\sumo_simulations\output
if not exist "backend\test_results" mkdir backend\test_results
if not exist "backend\test_scenarios" mkdir backend\test_scenarios

REM Install backend dependencies
echo 📦 Installing backend dependencies...
cd backend
if not exist "venv" (
    python -m venv venv
)
call venv\Scripts\activate

REM Upgrade pip
python -m pip install --upgrade pip

REM Install Python dependencies
pip install -r requirements.txt

REM Check for optional API keys
echo 🔑 Checking for API keys...
if not defined TOMTOM_API_KEY (
    echo ⚠️  TOMTOM_API_KEY not set. TomTom traffic data will not be available.
    echo Get a free API key from https://developer.tomtom.com/
)

if not defined MAPBOX_API_KEY (
    echo ⚠️  MAPBOX_API_KEY not set. Mapbox traffic data will not be available.
    echo Get a free API key from https://www.mapbox.com/
)

if not defined ORS_API_KEY (
    echo ⚠️  ORS_API_KEY not set. OpenRouteService data will not be available.
    echo Get a free API key from https://openrouteservice.org/
)

REM Install frontend dependencies
echo 📦 Installing frontend dependencies...
cd ..
npm install

REM Create environment file if it doesn't exist
if not exist ".env" (
    echo 📝 Creating environment configuration...
    echo VITE_API_URL=http://localhost:8000> .env
    echo REM Optional: Add your API keys here>> .env
    echo REM TOMTOM_API_KEY=your_tomtom_api_key>> .env
    echo REM MAPBOX_API_KEY=your_mapbox_api_key>> .env
    echo REM ORS_API_KEY=your_ors_api_key>> .env
    echo REM SUMO_HOME=/path/to/sumo>> .env
)

echo 🎯 Setup complete!
echo.
echo 🚀 Quick Start Guide:
echo 1. Backend: cd backend ^&^& venv\Scripts\activate ^&^& python run.py
echo 2. Frontend: npm run dev
echo.
echo 🌐 Access Points:
echo • Frontend Dashboard: http://localhost:5173
echo • Backend API: http://localhost:8000
echo • API Documentation: http://localhost:8000/docs
echo.
echo 🧪 Testing Features:
echo • ML Training: Use the ML Training Dashboard
echo • SUMO Testing: Use the SUMO Testing Dashboard
echo • Real Data: Collect data from traffic APIs
echo.
echo 📚 Documentation:
echo • See README.md for detailed usage instructions
echo • Check API docs at /docs endpoint
echo.
echo 🔧 Optional Configuration:
echo • Set API keys in .env file for real traffic data
echo • Install SUMO for advanced traffic simulation
echo • Configure model parameters in backend/ml/
echo.
echo ✨ Happy traffic optimizing!
pause