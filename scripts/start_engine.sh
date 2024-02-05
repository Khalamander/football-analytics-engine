#!/bin/bash

# Football Analytics Engine - Shell Script Startup
# This script starts both the API server and Streamlit app

echo "============================================================"
echo "⚽ FOOTBALL ANALYTICS ENGINE - SHELL STARTUP ⚽"
echo "============================================================"
echo "🚀 Starting all services..."
echo "📊 API Server: http://localhost:8000"
echo "🌐 Streamlit App: http://localhost:8501"
echo "📚 API Docs: http://localhost:8000/docs"
echo "============================================================"

# Check if GEMINI_API_KEY is set
if [ -z "$GEMINI_API_KEY" ]; then
    echo "⚠️  WARNING: GEMINI_API_KEY not set!"
    echo "   AI features will be disabled."
    echo "   Set it with: export GEMINI_API_KEY=your_key_here"
else
    echo "✅ GEMINI_API_KEY found - AI features enabled"
fi

echo ""
echo "🚀 Starting services..."
echo "   Press Ctrl+C to stop all services"
echo ""

# Function to cleanup background processes
cleanup() {
    echo ""
    echo "🛑 Shutting down Football Analytics Engine..."
    kill $API_PID 2>/dev/null
    kill $STREAMLIT_PID 2>/dev/null
    exit 0
}

# Set up signal handlers
trap cleanup SIGINT SIGTERM

# Start API server in background
echo "🔧 Starting API server..."
python run_api.py &
API_PID=$!

# Wait for API to start
echo "⏳ Waiting for API server to be ready..."
sleep 5

# Start Streamlit app
echo "🌐 Starting Streamlit app..."
python run_app.py &
STREAMLIT_PID=$!

# Wait for both processes
wait
