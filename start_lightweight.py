#!/usr/bin/env python3
"""
Lightweight startup script for the recipe chatbot.
This version uses rule-based matching instead of heavy ML models.
"""

import os
import sys
import subprocess
import json
from pathlib import Path

def check_system_resources():
    """Check if system has enough resources for ML model."""
    try:
        import psutil
        # Check available RAM (in GB)
        available_ram = psutil.virtual_memory().available / (1024**3)
        return available_ram > 4  # Need at least 4GB for ML model
    except ImportError:
        # If psutil not available, assume limited resources
        return False

def install_requirements():
    """Install appropriate requirements based on system capabilities."""
    print("🔍 Checking system capabilities...")
    
    if check_system_resources():
        print(" System has sufficient resources for ML model")
        requirements_file = "requirements.txt"
    else:
        print("⚠️ Limited resources detected, using lightweight version")
        requirements_file = "requirements-lightweight.txt"
    
    print(f" Installing requirements from {requirements_file}...")
    
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", requirements_file], 
                      check=True)
        print(" Requirements installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f" Error installing requirements: {e}")
        return False

def prepare_data():
    """Prepare recipe data."""
    print(" Preparing recipe data...")
    
    try:
        # Change to backend/data directory
        data_dir = Path(__file__).parent / "backend" / "data"
        os.chdir(data_dir)
        
        # Run data preparation
        subprocess.run([sys.executable, "prepare_data.py"], check=True)
        
        # Change back to project root
        os.chdir(Path(__file__).parent)
        
        print(" Data prepared successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f" Error preparing data: {e}")
        return False

def start_server():
    """Start the FastAPI server."""
    print(" Starting recipe chatbot server...")
    
    try:
        # Change to backend directory
        backend_dir = Path(__file__).parent / "backend"
        os.chdir(backend_dir)
        
        # Start the server
        subprocess.run([sys.executable, "main.py"], check=True)
    except KeyboardInterrupt:
        print("\n Server stopped by user")
    except subprocess.CalledProcessError as e:
        print(f" Error starting server: {e}")

def main():
    """Main function."""
    print("🍳 Recipe Chatbot - Lightweight Startup")
    print("=" * 40)
    
    # Check if we're in the right directory
    if not Path("backend").exists():
        print(" Please run this script from the recipe-chatbot directory")
        sys.exit(1)
    
    # Install requirements
    if not install_requirements():
        print(" Failed to install requirements")
        sys.exit(1)
    
    # Prepare data
    if not prepare_data():
        print(" Failed to prepare data")
        sys.exit(1)
    
    print("\n Setup complete!")
    print("The server will start automatically...")
    print("Open your browser to: http://localhost:8000")
    print("Press Ctrl+C to stop the server")
    print()
    
    # Start server
    start_server()

if __name__ == "__main__":
    main()
