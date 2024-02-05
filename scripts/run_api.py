#!/usr/bin/env python3
"""
Football Analytics Engine - API Server Launcher
Run this script to start the FastAPI server.
"""
import os
import subprocess
import sys
from pathlib import Path

def main():
    """Launch the FastAPI server."""
    # Get the project root directory (parent of scripts)
    project_root = Path(__file__).parent.parent
    api_file = project_root / "src" / "core" / "api.py"
    
    if not api_file.exists():
        print(f"Error: API file not found at {api_file}")
        sys.exit(1)
    
    print("⚽ Starting Football Analytics Engine API...")
    print("🚀 FastAPI server starting...")
    print("📊 API documentation available at: http://localhost:8000/docs")
    print("🔍 Alternative docs at: http://localhost:8000/redoc")
    print("🛑 Press Ctrl+C to stop the server")
    print("-" * 50)
    
    try:
        # Change to project root directory
        os.chdir(project_root)
        
        # Run uvicorn
        subprocess.run([
            sys.executable, "-m", "uvicorn", 
            "src.core.api:app",
            "--host", "0.0.0.0",
            "--port", "8000",
            "--reload"  # Enable auto-reload for development
        ])
    except KeyboardInterrupt:
        print("\n🛑 API server stopped by user")
    except Exception as e:
        print(f"❌ Error starting API server: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
