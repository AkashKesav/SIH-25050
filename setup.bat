@echo off
echo 🚦 Urban Flow Visor - AI Traffic Management System
echo ================================================

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is required but not installed.
    pause
    exit /b 1
)

REM Check if Node.js is installed
node --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Node.js is required but not installed.
    pause
    exit /b 1
)

echo ✅ Python and Node.js are installed

REM Create models directory if it doesn't exist
if not exist "backend\models" mkdir backend\models

REM Install backend dependencies
echo 📦 Installing backend dependencies...
cd backend
if not exist "venv" (
    python -m venv venv
)
call venv\Scripts\activate
pip install -r requirements.txt

REM Install frontend dependencies
echo 📦 Installing frontend dependencies...
cd ..
npm install

echo 🎯 Setup complete!
echo.
echo To start the system:
echo 1. Backend: cd backend && venv\Scripts\activate && python run.py
echo 2. Frontend: npm run dev
echo.
echo 🌐 Frontend will be available at: http://localhost:5173
echo 🔧 Backend API will be available at: http://localhost:8000
echo 📖 API documentation: http://localhost:8000/docs
pause