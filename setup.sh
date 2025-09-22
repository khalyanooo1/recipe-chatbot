#!/bin/bash

# Recipe Chatbot Setup Script
# This script sets up the complete recipe chatbot environment

set -e  # Exit on any error

echo "🍳 Recipe Chatbot Setup Script"
echo "================================"

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo " Python 3 is required but not installed. Please install Python 3.8 or higher."
    exit 1
fi

# Check Python version
PYTHON_VERSION=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
REQUIRED_VERSION="3.8"

if [ "$(printf '%s\n' "$REQUIRED_VERSION" "$PYTHON_VERSION" | sort -V | head -n1)" != "$REQUIRED_VERSION" ]; then
    echo " Python $REQUIRED_VERSION or higher is required. Found: $PYTHON_VERSION"
    exit 1
fi

echo " Python $PYTHON_VERSION found"

# Create virtual environment
echo " Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo " Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo " Upgrading pip..."
pip install --upgrade pip

# Install requirements
echo " Installing Python dependencies..."
pip install -r requirements.txt

# Prepare data
echo " Preparing training data..."
cd backend/data
python prepare_data.py
cd ../..

# Check if we should do quick setup or full fine-tuning
echo ""
echo " Model Setup Options:"
echo "1. Quick setup (use base model without fine-tuning) - Recommended for testing"
echo "2. Full fine-tuning (train model on recipe data) - Takes longer but better results"
echo ""
read -p "Choose option (1 or 2): " choice

case $choice in
    1)
        echo " Starting quick setup..."
        python backend/fine_tuning.py --quick
        ;;
    2)
        echo " Starting full fine-tuning..."
        echo "⚠️ This may take 10-30 minutes depending on your hardware..."
        python backend/fine_tuning.py
        ;;
    *)
        echo " Invalid choice. Using quick setup..."
        python backend/fine_tuning.py --quick
        ;;
esac

# Create a simple test script
echo " Creating test script..."
cat > test_chatbot.py << 'EOF'
#!/usr/bin/env python3
"""
Simple test script for the recipe chatbot.
Run this to test the API without the web interface.
"""

import requests
import json
import time

def test_chatbot():
    base_url = "http://localhost:8000/api"
    
    print(" Testing Recipe Chatbot API")
    print("=" * 40)
    
    # Test health endpoint
    try:
        response = requests.get(f"{base_url}/health")
        health = response.json()
        print(f" Health check: {health['status']}")
        print(f"   Model initialized: {health['model_initialized']}")
    except Exception as e:
        print(f" Health check failed: {e}")
        return
    
    # Test chat endpoint
    test_messages = [
        "I have eggs and onions. What can I make?",
        "What can I cook with chicken and rice?",
        "I need a vegetarian dish with tomatoes and basil"
    ]
    
    for message in test_messages:
        print(f"\n Testing: '{message}'")
        try:
            response = requests.post(f"{base_url}/chat", 
                                   json={"message": message},
                                   timeout=30)
            result = response.json()
            print(f" Response: {result['response'][:200]}...")
            if result.get('recipe'):
                print(f" Recipe: {result['recipe']['name']}")
        except Exception as e:
            print(f" Error: {e}")

if __name__ == "__main__":
    test_chatbot()
EOF

chmod +x test_chatbot.py

echo ""
echo " Setup Complete!"
echo "=================="
echo ""
echo "To start the chatbot:"
echo "1. Activate the virtual environment: source venv/bin/activate"
echo "2. Start the server: python backend/main.py"
echo "3. Open your browser to: http://localhost:8000"
echo ""
echo "To test the API:"
echo "python test_chatbot.py"
echo ""
echo "For more information, see README.md"
echo ""
echo "Happy cooking! "
