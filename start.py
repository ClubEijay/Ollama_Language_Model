#!/usr/bin/env python3
"""
Startup script for the Fire Department AI Analysis Service
"""

import subprocess
import sys
import time
import requests
import json

def check_ollama():
    """Check if Ollama is running and accessible"""
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        if response.status_code == 200:
            models = response.json().get("models", [])
            print(f"✓ Ollama is running with {len(models)} model(s)")
            if models:
                print(f"  Available models: {', '.join([m['name'] for m in models])}")
            return True
    except Exception as e:
        print(f"✗ Ollama is not accessible: {e}")
        return False

def install_requirements():
    """Install Python requirements"""
    print("Installing Python requirements...")
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], 
                      check=True, capture_output=True, text=True)
        print("✓ Requirements installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ Failed to install requirements: {e}")
        return False

def start_service():
    """Start the FastAPI service"""
    print("Starting Fire Department AI Analysis Service...")
    try:
        subprocess.run([sys.executable, "main.py"], check=True)
    except KeyboardInterrupt:
        print("\nService stopped by user")
    except Exception as e:
        print(f"✗ Failed to start service: {e}")

def main():
    """Main startup function"""
    print("Fire Department AI Analysis Service - Startup")
    print("=" * 50)
    
    # Check if Ollama is running
    if not check_ollama():
        print("\nPlease start Ollama first:")
        print("1. Install Ollama from https://ollama.ai")
        print("2. Run: ollama serve")
        print("3. Pull a model: ollama pull llama2")
        print("\nThen run this script again.")
        return
    
    # Install requirements
    if not install_requirements():
        print("Failed to install requirements. Please check your Python environment.")
        return
    
    # Start the service
    print("\nStarting service...")
    start_service()

if __name__ == "__main__":
    main()

