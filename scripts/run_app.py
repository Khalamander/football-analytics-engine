#!/usr/bin/env python3
"""
Football Analytics Engine - Application Launcher
Run this script to start the Streamlit application.
"""
import os
import subprocess
import sys
from pathlib import Path

def main():
    """Launch the Streamlit application."""
    # Get the project root directory (parent of scripts)
    project_root = Path(__file__).parent.parent
    app_file = project_root / "src" / "app.py"
    
    if not app_file.exists():
        print(f"Error: Application file not found at {app_file}")
        sys.exit(1)
    
    print("⚽ Starting Football Analytics Engine...")
    print("📊 Opening Streamlit application...")
    print("🌐 The app will open in your default web browser")
    print("🛑 Press Ctrl+C to stop the application")
    print("-" * 50)
    
    try:
        # Change to project root directory
        os.chdir(project_root)
        
        # Run streamlit
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", 
            str(app_file),
            "--server.port", "8501",
            "--server.address", "localhost"
        ])
    except KeyboardInterrupt:
        print("\n🛑 Application stopped by user")
    except Exception as e:
        print(f"❌ Error starting application: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
