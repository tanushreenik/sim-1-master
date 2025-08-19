#!/usr/bin/env python3
"""
Simple test script to verify the robot simulator API
"""

import requests
import time
import json


def test_simulator():
    """Test basic simulator functionality"""
    server_url = "http://localhost:5000"

    print("🤖 Testing Robot Simulator API")
    print("=" * 40)

    try:
        # Test 1: Reset simulation
        print("1. Resetting simulation...")
        response = requests.post(f"{server_url}/reset")
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            print(f"   Response: {response.json()}")

        time.sleep(2)

        # Test 2: Set goal to NE corner
        print("\n2. Setting goal to NE corner...")
        response = requests.post(
            f"{server_url}/goal",
            json={"corner": "NE"},
            headers={"Content-Type": "application/json"},
        )
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            print(f"   Goal set: {response.json()}")

        time.sleep(1)

        # Test 3: Capture image
        print("\n3. Capturing image...")
        response = requests.post(f"{server_url}/capture")
        print(f"   Status: {response.status_code}")

        time.sleep(2)

        # Test 4: Move robot
        print("\n4. Moving robot forward...")
        response = requests.post(
            f"{server_url}/move",
            json={"x": 5, "z": 0},
            headers={"Content-Type": "application/json"},
        )
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            print(f"   Move command sent: {response.json()}")

        time.sleep(3)

        # Test 5: Check collisions
        print("\n5. Checking collision count...")
        response = requests.get(f"{server_url}/collisions")
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            print(f"   Collisions: {response.json()}")

        print("\n✅ Basic API test completed!")
        print("\nInstructions:")
        print("1. Open index.html in your browser")
        print("2. The simulator should connect automatically")
        print("3. You should see the robot move and goal post")

        return True

    except Exception as e:
        print(f"❌ Error testing simulator: {e}")
        return False


if __name__ == "__main__":
    test_simulator()
