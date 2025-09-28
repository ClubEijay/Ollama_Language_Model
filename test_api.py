#!/usr/bin/env python3
"""
Test script for the Fire Department AI Analysis Service
"""

import requests
import json
import time

# Configuration
API_BASE_URL = "http://localhost:8000"

def test_health():
    """Test the health check endpoint"""
    print("Testing health check...")
    try:
        response = requests.get(f"{API_BASE_URL}/health")
        print(f"Health check status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"Health check failed: {e}")
        return False

def test_analyze_single():
    """Test single message analysis"""
    print("\nTesting single message analysis...")
    
    test_messages = [
        {
            "message": "Fire reported at 123 Main Street, 3 houses affected, no high-rise buildings",
            "sender": "Station 1"
        },
        {
            "message": "Large fire spreading rapidly, affecting 8 houses and a 15-story apartment building",
            "sender": "Command Center"
        },
        {
            "message": "Fire contained to single house, no other structures threatened",
            "sender": "Responder Alpha"
        },
        {
            "message": "Massive wildfire spreading across the entire district, major evacuation needed",
            "sender": "Command Center"
        }
    ]
    
    for i, test_msg in enumerate(test_messages, 1):
        print(f"\nTest {i}: {test_msg['message'][:50]}...")
        try:
            response = requests.post(
                f"{API_BASE_URL}/analyze",
                json=test_msg
            )
            print(f"Status: {response.status_code}")
            if response.status_code == 200:
                result = response.json()
                print(f"Result: {json.dumps(result, indent=2)}")
            else:
                print(f"Error: {response.text}")
        except Exception as e:
            print(f"Request failed: {e}")

def test_analyze_batch():
    """Test batch message analysis"""
    print("\nTesting batch message analysis...")
    
    batch_messages = [
        {"message": "Small fire at 456 Oak Street, 2 houses affected", "sender": "Station 2"},
        {"message": "Fire spreading to 6 houses, need additional units", "sender": "Responder Beta"},
        {"message": "High-rise building on fire, 20+ floors affected", "sender": "Command Center"}
    ]
    
    try:
        response = requests.post(
            f"{API_BASE_URL}/analyze-batch",
            json=batch_messages
        )
        print(f"Batch analysis status: {response.status_code}")
        if response.status_code == 200:
            results = response.json()
            for i, result in enumerate(results, 1):
                print(f"Batch result {i}: {json.dumps(result, indent=2)}")
        else:
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"Batch request failed: {e}")

def main():
    """Run all tests"""
    print("Fire Department AI Analysis Service - Test Suite")
    print("=" * 50)
    
    # Wait a moment for service to be ready
    print("Waiting for service to be ready...")
    time.sleep(2)
    
    # Test health check
    if not test_health():
        print("Service is not healthy. Please check if Ollama is running and the service is started.")
        return
    
    # Test single message analysis
    test_analyze_single()
    
    # Test batch analysis
    test_analyze_batch()
    
    print("\n" + "=" * 50)
    print("Test suite completed!")

if __name__ == "__main__":
    main()

