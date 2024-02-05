#!/usr/bin/env python3
"""
Startup Script for Overhauled Football Analytics Engine
Starts the completely self-sufficient system.
"""
import os
import sys
import subprocess
import time
import signal
import threading
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

def print_banner():
    """Print startup banner."""
    print("=" * 70)
    print("⚽ FOOTBALL ANALYTICS ENGINE - OVERHAULED VERSION ⚽")
    print("=" * 70)
    print("🚀 Starting Self-Sufficient AI System!")
    print("📊 API Server: http://localhost:8000")
    print("🌐 Streamlit App: http://localhost:8501")
    print("📚 API Docs: http://localhost:8000/docs")
    print("=" * 70)
    print("✨ Features:")
    print("  • 🤖 Self-Sufficient AI (No manual data loading)")
    print("  • 📊 Automatic Visualization Generation")
    print("  • 🔄 Dynamic Data Fetching")
    print("  • 📈 Real-time Data Quality Monitoring")
    print("  • 🎯 Intelligent Query Processing")
    print("=" * 70)

def check_dependencies():
    """Check if all required dependencies are available."""
    print("🔍 Checking dependencies...")
    
    required_packages = [
        'streamlit', 'fastapi', 'uvicorn', 'pandas', 'plotly',
        'google.generativeai', 'requests', 'sqlite3'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            if package == 'sqlite3':
                import sqlite3
            else:
                __import__(package)
            print(f"  ✅ {package}")
        except ImportError:
            print(f"  ❌ {package}")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\n❌ Missing packages: {', '.join(missing_packages)}")
        print("Please install them with: pip install <package_name>")
        return False
    
    print("✅ All dependencies found")
    return True

def check_api_key():
    """Check if GEMINI_API_KEY is set."""
    api_key = os.getenv('GEMINI_API_KEY')
    if api_key:
        print("✅ GEMINI_API_KEY found - AI features enabled")
        return True
    else:
        print("⚠️  WARNING: GEMINI_API_KEY not set!")
        print("   AI features will be disabled.")
        print("   Set it with: export GEMINI_API_KEY=your_key_here")
        return False

def check_database():
    """Check if database exists and has data."""
    db_path = "data/football_analytics.db"
    
    if not os.path.exists(db_path):
        print("⚠️  Database not found - will be created automatically")
        return False
    
    try:
        import sqlite3
        with sqlite3.connect(db_path) as conn:
            cursor = conn.execute("SELECT COUNT(*) FROM players")
            player_count = cursor.fetchone()[0]
            
            if player_count > 0:
                print(f"✅ Database found - {player_count} players loaded")
                return True
            else:
                print("⚠️  Database exists but is empty")
                return False
    except Exception as e:
        print(f"⚠️  Database error: {e}")
        return False

def start_api_server():
    """Start the FastAPI server."""
    print("🔧 Starting API server...")
    
    try:
        # Start API server in background
        api_process = subprocess.Popen([
            sys.executable, "-m", "uvicorn", 
            "src.core.api:app", 
            "--host", "0.0.0.0", 
            "--port", "8000",
            "--reload"
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        # Wait for API to be ready
        print("⏳ Waiting for API server to be ready...")
        time.sleep(5)
        
        # Test API health
        import requests
        try:
            response = requests.get("http://localhost:8000/health", timeout=5)
            if response.status_code == 200:
                print("✅ API server is ready!")
                return api_process
            else:
                print("❌ API server health check failed")
                return None
        except requests.exceptions.RequestException:
            print("❌ API server not responding")
            return None
            
    except Exception as e:
        print(f"❌ Failed to start API server: {e}")
        return None

def start_streamlit_app():
    """Start the Streamlit app."""
    print("🌐 Starting Streamlit app...")
    
    try:
        # Start Streamlit app
        streamlit_process = subprocess.Popen([
            sys.executable, "-m", "streamlit", "run", 
            "src/app_overhauled.py",
            "--server.port", "8501",
            "--server.headless", "true"
        ])
        
        print("✅ Streamlit app started!")
        print("🌐 The app will open in your default web browser")
        return streamlit_process
        
    except Exception as e:
        print(f"❌ Failed to start Streamlit app: {e}")
        return None

def signal_handler(signum, frame):
    """Handle shutdown signals."""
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
        print("\n❌ Dependency check failed!")
        return False
    
    # Check API key
    check_api_key()
    
    # Check database
    database_ready = check_database()
    
    if not database_ready:
        print("\n📊 Database needs to be loaded with data.")
        print("Run: python scripts/load_fresh_data.py")
        print("Or the AI will attempt to fetch data dynamically.")
    
    print("\n🚀 Starting services...")
    print("   Press Ctrl+C to stop all services")
    print("   The app will open in your browser automatically")
    
    # Start API server
    api_process = start_api_server()
    if not api_process:
        print("❌ Failed to start API server")
        return False
    
    # Start Streamlit app
    streamlit_process = start_streamlit_app()
    if not streamlit_process:
        print("❌ Failed to start Streamlit app")
        api_process.terminate()
        return False
    
    print("\n🎉 Football Analytics Engine is running!")
    print("📊 API Server: http://localhost:8000")
    print("🌐 Streamlit App: http://localhost:8501")
    print("📚 API Documentation: http://localhost:8000/docs")
    
    try:
        # Wait for processes
        while True:
            time.sleep(1)
            
            # Check if processes are still running
            if api_process.poll() is not None:
                print("❌ API server stopped unexpectedly")
                break
            
            if streamlit_process.poll() is not None:
                print("❌ Streamlit app stopped unexpectedly")
                break
                
    except KeyboardInterrupt:
        print("\n🛑 Stopping services...")
    
    finally:
        # Cleanup
        if api_process:
            api_process.terminate()
        if streamlit_process:
            streamlit_process.terminate()
        
        print("👋 Football Analytics Engine stopped.")
        print("   Thanks for using the Football Analytics Engine! ⚽")

if __name__ == "__main__":
    success = main()
    if not success:
        sys.exit(1)
