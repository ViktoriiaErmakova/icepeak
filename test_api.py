#!/usr/bin/env python3
"""
Simple test script for IT Connect API
"""

import requests
import json
import time
import subprocess
import sys
import os
from threading import Thread

def start_server():
    """Start the Flask server in the background"""
    os.chdir('/Users/leonid/Desktop/itconnect/it-connect')
    subprocess.run(['source', 'venv/bin/activate', '&&', 'python', 'app.py'], 
                   shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def test_api():
    """Test the API endpoints"""
    base_url = "http://127.0.0.1:5000"
    
    print("🧪 Testing IT Connect API...")
    
    # Test 1: Root endpoint
    try:
        response = requests.get(f"{base_url}/", timeout=5)
        if response.status_code == 200:
            print("✅ Root endpoint working")
            print(f"   Response: {response.json()}")
        else:
            print(f"❌ Root endpoint failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Root endpoint error: {e}")
    
    # Test 2: Events endpoint
    try:
        response = requests.get(f"{base_url}/event/", timeout=5)
        if response.status_code == 200:
            print("✅ Events GET endpoint working")
            print(f"   Response: {response.json()}")
        else:
            print(f"❌ Events GET endpoint failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Events GET endpoint error: {e}")
    
    # Test 3: Create event
    try:
        data = {"title": "Test Event"}
        response = requests.post(f"{base_url}/event/", data=data, timeout=5)
        if response.status_code == 201:
            print("✅ Events POST endpoint working")
            print(f"   Response: {response.json()}")
        else:
            print(f"❌ Events POST endpoint failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Events POST endpoint error: {e}")
    
    # Test 4: Auth endpoint
    try:
        data = {"name": "Test User"}
        response = requests.post(f"{base_url}/auth/login", data=data, timeout=5)
        if response.status_code in [200, 404]:  # 404 is expected if user doesn't exist
            print("✅ Auth login endpoint working")
            print(f"   Response: {response.json()}")
        else:
            print(f"❌ Auth login endpoint failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Auth login endpoint error: {e}")
    
    # Test 5: Swagger documentation
    try:
        response = requests.get(f"{base_url}/apidocs/", timeout=5)
        if response.status_code == 200:
            print("✅ Swagger documentation accessible")
        else:
            print(f"❌ Swagger documentation failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Swagger documentation error: {e}")

if __name__ == "__main__":
    print("🚀 Starting IT Connect API test...")
    
    # Start server in background
    server_thread = Thread(target=start_server, daemon=True)
    server_thread.start()
    
    # Wait for server to start
    print("⏳ Waiting for server to start...")
    time.sleep(3)
    
    # Test the API
    test_api()
    
    print("\n🎉 API testing completed!")
    print("\nTo manually test the API:")
    print("1. Start the server: cd it-connect && source venv/bin/activate && python app.py")
    print("2. Visit http://127.0.0.1:5000/apidocs/ for Swagger documentation")
    print("3. Test endpoints using curl or Postman")
