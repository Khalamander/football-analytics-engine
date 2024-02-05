#!/usr/bin/env python3
"""
Football Analytics Engine - Simple Consolidated Startup Script
Starts both the API server and Streamlit app using multiprocessing.
"""
import os
import sys
import time
import signal
import multiprocessing
from pathlib import Path

def print_banner():
    """Print the startup banner."""
    print("=" * 60)
    print("⚽ FOOTBALL ANALYTICS ENGINE - SIMPLE STARTUP ⚽")
    print("=" * 60)
    print("🚀 Starting all services...")
    print("📊 API Server: http://localhost:8000")
    print("🌐 Streamlit App: http://localhost:8501")
    print("📚 API Docs: http://localhost:8000/docs")
    print("=" * 60)

def check_dependencies():
    """Check if all required dependencies are installed."""
    required_packages = [
        'streamlit', 'fastapi', 'uvicorn', 'pandas', 'plotly',
        'google-generativeai', 'soccerdata', 'sqlalchemy'
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            if package == 'google-generativeai':
                __import__('google.generativeai')
            else:
                __import__(package.replace('-', '_'))
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print("❌ Missing required packages:")
        for package in missing_packages:
            print(f"   - {package}")
        print("\n💡 Install missing packages with:")
        print(f"   pip install {' '.join(missing_packages)}")
        return False
    
    print("✅ All dependencies found")
    return True

def check_api_key():
    """Check if GEMINI_API_KEY is set."""
    api_key = os.getenv('GEMINI_API_KEY')
    if not api_key:
        print("⚠️  WARNING: GEMINI_API_KEY not set!")
        print("   AI features will be disabled.")
        print("   Set it with: export GEMINI_API_KEY=your_key_here")
        return False
    else:
        print("✅ GEMINI_API_KEY found - AI features enabled")
        return True

def start_api_server():
    """Start the FastAPI server."""
    try:
        print("🔧 Starting API server...")
        os.chdir(Path(__file__).parent)
        os.system(f"{sys.executable} run_api.py")
    except KeyboardInterrupt:
        print("🛑 API server stopped")

def start_streamlit_app():
    """Start the Streamlit app."""
    try:
        print("🌐 Starting Streamlit app...")
        os.chdir(Path(__file__).parent)
        os.system(f"{sys.executable} run_app.py")
    except KeyboardInterrupt:
        print("🛑 Streamlit app stopped")

def signal_handler(signum, frame):
    """Handle shutdown signals gracefully."""
    print("\n🛑 Shutting down Football Analytics Engine...")
    sys.exit(0)

def main():
    """Main startup function."""
    # Set up signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Print banner
    print_banner()
    
    # Check dependencies
    if not check_dependencies():
        print("\n❌ Please install missing dependencies and try again.")
        sys.exit(1)
    
    # Check API key
    check_api_key()
    
    print("\n🚀 Starting services...")
    print("   Press Ctrl+C to stop all services")
    
    try:
        # Start API server in background
        api_process = multiprocessing.Process(target=start_api_server)
        api_process.start()
        
        # Wait a moment for API to start
        time.sleep(3)
        
        # Start Streamlit app (this will block)
        start_streamlit_app()
        
    except KeyboardInterrupt:
        print("\n🛑 Shutting down...")
        if 'api_process' in locals():
            api_process.terminate()
            api_process.join()
    finally:
        print("👋 Football Analytics Engine stopped.")

if __name__ == "__main__":
    main()
