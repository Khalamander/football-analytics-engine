#!/usr/bin/env python3
"""
Football Analytics Engine - Ultimate Startup Script
One command to rule them all! 🚀
"""
import os
import sys
import time
import signal
import subprocess
import multiprocessing
from pathlib import Path

def print_banner():
    """Print the startup banner."""
    print("=" * 70)
    print("⚽ FOOTBALL ANALYTICS ENGINE - ULTIMATE STARTUP ⚽")
    print("=" * 70)
    print("🚀 Starting all services with a single command!")
    print("📊 API Server: http://localhost:8000")
    print("🌐 Streamlit App: http://localhost:8501")
    print("📚 API Docs: http://localhost:8000/docs")
    print("=" * 70)

def check_dependencies():
    """Check if all required dependencies are installed."""
    required_packages = [
        'streamlit', 'fastapi', 'uvicorn', 'pandas', 'plotly',
        'google-generativeai', 'soccerdata', 'sqlalchemy', 'requests'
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

def check_data():
    """Check if data has been loaded."""
    db_path = Path("football_analytics.db")
    if db_path.exists():
        print("✅ Database found - data appears to be loaded")
        return True
    else:
        print("⚠️  WARNING: No database found!")
        print("   Run 'python src/data/data_pipeline.py' to load data first")
        return False

def start_api_server():
    """Start the FastAPI server."""
    try:
        print("🔧 Starting API server...")
        os.chdir(Path(__file__).parent)
        subprocess.run([sys.executable, 'run_api.py'], check=True)
    except subprocess.CalledProcessError as e:
        print(f"❌ API server failed: {e}")
    except KeyboardInterrupt:
        print("🛑 API server stopped")

def start_streamlit_app():
    """Start the Streamlit app."""
    try:
        print("🌐 Starting Streamlit app...")
        os.chdir(Path(__file__).parent)
        subprocess.run([sys.executable, 'run_app.py'], check=True)
    except subprocess.CalledProcessError as e:
        print(f"❌ Streamlit app failed: {e}")
    except KeyboardInterrupt:
        print("🛑 Streamlit app stopped")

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
        print("   Run: pip install -r requirements.txt")
        sys.exit(1)
    
    # Check API key
    has_api_key = check_api_key()
    
    # Check data
    has_data = check_data()
    
    if not has_data:
        print("\n⚠️  No data found. The app will work but with limited functionality.")
        print("   To load data, run: python src/data/data_pipeline.py")
        response = input("   Continue anyway? (y/N): ").lower()
        if response != 'y':
            print("   Exiting. Run 'python src/data/data_pipeline.py' first, then try again.")
            sys.exit(1)
    
    print("\n🚀 Starting services...")
    print("   Press Ctrl+C to stop all services")
    print("   The app will open in your browser automatically")
    
    try:
        # Start API server in background
        api_process = multiprocessing.Process(target=start_api_server)
        api_process.start()
        
        # Wait for API to be ready
        wait_for_api()
        
        # Start Streamlit app (this will block)
        start_streamlit_app()
        
    except KeyboardInterrupt:
        print("\n🛑 Shutting down...")
        if 'api_process' in locals():
            api_process.terminate()
            api_process.join()
    finally:
        print("👋 Football Analytics Engine stopped.")
        print("   Thanks for using the Football Analytics Engine! ⚽")

if __name__ == "__main__":
    main()
