#!/usr/bin/env python3
"""
Football Analytics Engine - Consolidated Startup Script
Starts both the API server and Streamlit app in a single process.
"""
import os
import sys
import time
import signal
import subprocess
import threading
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent / 'src'))

def print_banner():
    """Print the startup banner."""
    print("=" * 60)
    print("⚽ FOOTBALL ANALYTICS ENGINE - CONSOLIDATED STARTUP ⚽")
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
    """Start the FastAPI server in a separate thread."""
    def run_api():
        try:
            print("🔧 Starting API server...")
            # Change to the project directory
            os.chdir(Path(__file__).parent)
            # Start the API server
            subprocess.run([
                sys.executable, 'run_api.py'
            ], check=True)
        except subprocess.CalledProcessError as e:
            print(f"❌ API server failed to start: {e}")
        except KeyboardInterrupt:
            print("🛑 API server stopped by user")
    
    api_thread = threading.Thread(target=run_api, daemon=True)
    api_thread.start()
    return api_thread

def start_streamlit_app():
    """Start the Streamlit app."""
    try:
        print("🌐 Starting Streamlit app...")
        # Change to the project directory
        os.chdir(Path(__file__).parent)
        # Start Streamlit
        subprocess.run([
            sys.executable, 'run_app.py'
        ], check=True)
    except subprocess.CalledProcessError as e:
        print(f"❌ Streamlit app failed to start: {e}")
    except KeyboardInterrupt:
        print("🛑 Streamlit app stopped by user")

def wait_for_api():
    """Wait for the API server to be ready."""
    import requests
    max_attempts = 30
    attempt = 0
    
    print("⏳ Waiting for API server to be ready...")
    while attempt < max_attempts:
        try:
            response = requests.get('http://localhost:8000/health', timeout=2)
            if response.status_code == 200:
                print("✅ API server is ready!")
                return True
        except requests.exceptions.RequestException:
            pass
        
        attempt += 1
        time.sleep(1)
        if attempt % 5 == 0:
            print(f"   Still waiting... ({attempt}/{max_attempts})")
    
    print("⚠️  API server may not be ready, but continuing...")
    return False

def signal_handler(signum, frame):
    """Handle shutdown signals gracefully."""
    print("\n🛑 Shutting down Football Analytics Engine...")
    print("   Press Ctrl+C again to force quit")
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
    has_api_key = check_api_key()
    
    print("\n🚀 Starting services...")
    
    # Start API server
    api_thread = start_api_server()
    
    # Wait for API to be ready
    wait_for_api()
    
    # Start Streamlit app
    try:
        start_streamlit_app()
    except KeyboardInterrupt:
        print("\n🛑 Shutting down...")
    finally:
        print("👋 Football Analytics Engine stopped.")

if __name__ == "__main__":
    main()
