#!/bin/bash
# Quick start script for the interactive backend

echo "🚀 Starting Spanish Curriculum Interactive Backend"
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "⚠️  No .env file found. Creating from .env.example..."
    cp .env.example .env
    echo "✅ Created .env file. Please edit it with your API keys."
    echo ""
    echo "You need at least:"
    echo "  - ANTHROPIC_API_KEY (required for AI feedback)"
    echo ""
    read -p "Press Enter after you've added your API key to .env..."
fi

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 No virtual environment found. Creating one..."
    python3 -m venv venv
    echo "✅ Virtual environment created"
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📚 Installing dependencies..."
pip install -r requirements.txt -q

# Initialize database
echo "💾 Initializing database..."
python3 -c "from src.backend.database import init_db; init_db(); print('✅ Database initialized')"

# Start the server
echo ""
echo "🎉 Starting FastAPI server..."
echo "📍 API will be available at: http://localhost:8000"
echo "📖 API documentation at: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

cd src
python3 -m backend.api
