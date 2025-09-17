#!/bin/bash

echo "🚦 Urban Flow Visor - AI Traffic Management System"
echo "================================================"

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not installed."
    exit 1
fi

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is required but not installed."
    exit 1
fi

echo "✅ Python and Node.js are installed"

# Create models directory if it doesn't exist
mkdir -p backend/models

# Install backend dependencies
echo "📦 Installing backend dependencies..."
cd backend
if [ ! -d "venv" ]; then
    python3 -m venv venv
fi
source venv/bin/activate
pip install -r requirements.txt

# Install frontend dependencies
echo "📦 Installing frontend dependencies..."
cd ..
npm install

echo "🎯 Setup complete!"
echo ""
echo "To start the system:"
echo "1. Backend: cd backend && source venv/bin/activate && python run.py"
echo "2. Frontend: npm run dev"
echo ""
echo "🌐 Frontend will be available at: http://localhost:5173"
echo "🔧 Backend API will be available at: http://localhost:8000"
echo "📖 API documentation: http://localhost:8000/docs"