#!/usr/bin/env python3
"""
Enhanced Visualization Demo
Shows how to use the enhanced Three.js simulator for autonomous robot navigation
"""

import requests
import time
import json


def test_enhanced_visualization():
    """Test the enhanced visualization features"""

    print("🎨 ENHANCED VISUALIZATION DEMO")
    print("🤖 Autonomous Robot Navigation with Computer Vision")
    print("=" * 60)

    server_url = "http://localhost:5000"

    print("🔧 Testing enhanced simulator features...")

    # Test sequence to demonstrate all visualization features
    tests = [
        {
            "name": "Reset Simulation",
            "action": lambda: requests.post(f"{server_url}/reset"),
            "description": "Clears metrics and resets robot position",
        },
        {
            "name": "Set Goal to NE Corner",
            "action": lambda: requests.post(
                f"{server_url}/goal",
                json={"corner": "NE"},
                headers={"Content-Type": "application/json"},
            ),
            "description": "Sets goal post in northeast corner",
        },
        {
            "name": "Capture Robot Vision",
            "action": lambda: requests.post(f"{server_url}/capture"),
            "description": "Captures image from robot's camera view",
        },
        {
            "name": "Move Robot Forward",
            "action": lambda: requests.post(
                f"{server_url}/move",
                json={"x": 10, "z": 0},
                headers={"Content-Type": "application/json"},
            ),
            "description": "Moves robot toward obstacles",
        },
        {
            "name": "Check Collision Count",
            "action": lambda: requests.get(f"{server_url}/collisions"),
            "description": "Gets current collision statistics",
        },
    ]

    for i, test in enumerate(tests, 1):
        print(f"\n📋 Test {i}/{len(tests)}: {test['name']}")
        print(f"   {test['description']}")

        try:
            response = test["action"]()
            if response.status_code == 200:
                print(f"   ✅ Success: {response.json()}")
            else:
                print(f"   ❌ Failed: Status {response.status_code}")
        except Exception as e:
            print(f"   ❌ Error: {e}")

        time.sleep(2)  # Pause to see effects in simulator

    print("\n" + "=" * 60)
    print("🎨 ENHANCED VISUALIZATION FEATURES")
    print("=" * 60)

    features = [
        "🤖 Robot Status Panel - Shows autonomous mode, position, goal",
        "📊 Performance Metrics - Real-time collision count, distance, time",
        "🧠 AI Navigation Status - Shows obstacle detection, path planning",
        "📷 Robot Vision Panel - Displays captured camera images",
        "🎯 Goal Tracking - Visual feedback for current target corner",
        "⚡ Real-time Updates - Live position and status information",
        "🎮 Demo Controls - One-click autonomous navigation start",
    ]

    for feature in features:
        print(f"   ✅ {feature}")

    print("\n" + "=" * 60)
    print("📱 USER INTERFACE PANELS")
    print("=" * 60)

    panels = {
        "Top Left - Robot Info": [
            "WebSocket connection status",
            "Autonomous mode indicator",
            "Current robot position",
            "Current goal coordinates",
        ],
        "Top Center - Navigation Status": [
            "Current goal corner (NE/NW/SE/SW)",
            "Navigation phase (Standby/Navigating/etc)",
            "Computer vision status",
        ],
        "Top Right - Controls": [
            "Camera rotation control",
            "Start autonomous demo button",
        ],
        "Bottom Left - Performance": [
            "Real-time collision counter",
            "Total distance traveled",
            "Navigation time elapsed",
        ],
        "Bottom Right - AI Status": [
            "Obstacle detection results",
            "Path planning decisions",
            "Safe movement directions",
        ],
        "Bottom Left - Vision": [
            "Robot's camera view preview",
            "Visual analysis overlay",
            "Last capture timestamp",
        ],
    }

    for panel_name, features in panels.items():
        print(f"\n📱 {panel_name}:")
        for feature in features:
            print(f"   • {feature}")

    print("\n" + "=" * 60)
    print("🚀 HOW TO USE THE ENHANCED VISUALIZATION")
    print("=" * 60)

    instructions = [
        "1. 🌐 Open index.html in your browser (already done)",
        "2. 🔌 Verify WebSocket shows 'Connected' status",
        "3. 🤖 Click 'Start Auto Demo' button to prepare robot",
        "4. 🐍 Run: python3 cv_autonomous_robot.py",
        "5. 📹 Watch autonomous navigation with real-time feedback",
        "6. 📊 Monitor performance metrics during navigation",
        "7. 🎥 Record video showing all visualization features",
    ]

    for instruction in instructions:
        print(f"   {instruction}")

    print("\n" + "=" * 60)
    print("🎬 VIDEO RECORDING CHECKLIST")
    print("=" * 60)

    checklist = [
        "✅ Show enhanced UI panels with live data",
        "✅ Demonstrate WebSocket connection status",
        "✅ Display robot vision camera preview",
        "✅ Show obstacle detection in real-time",
        "✅ Capture collision counter incrementing",
        "✅ Show goal tracking for all 4 corners",
        "✅ Display AI decision making process",
        "✅ Record final performance statistics",
    ]

    for item in checklist:
        print(f"   {item}")

    print("\n🎉 Enhanced visualization is ready!")
    print("🎯 Perfect for demonstrating autonomous robot navigation!")

    return True


def show_browser_instructions():
    """Show instructions for using the browser interface"""

    print("\n" + "=" * 60)
    print("🌐 BROWSER INTERFACE GUIDE")
    print("=" * 60)

    print("📍 What you should see in the browser:")
    print("   • 3D robot simulator with enhanced UI panels")
    print("   • Green cubes (obstacles) scattered around")
    print("   • Red humanoid robot at center")
    print("   • Multiple status panels with live data")
    print("   • 'Start Auto Demo' button in top-right")

    print("\n🔴 If you see issues:")
    print("   • Red WebSocket status = Server not running")
    print("   • Missing panels = Browser cache issue (refresh)")
    print("   • No robot movement = Python script not running")

    print("\n✅ Success indicators:")
    print("   • Green WebSocket status dot")
    print("   • 'Connected' text in robot info panel")
    print("   • All UI panels visible and updating")
    print("   • Robot responds to demo button click")


if __name__ == "__main__":
    try:
        test_enhanced_visualization()
        show_browser_instructions()

        print("\n🚀 Ready to run autonomous navigation!")
        print("Execute: python3 cv_autonomous_robot.py")

    except KeyboardInterrupt:
        print("\n⏹️ Demo interrupted by user")
    except Exception as e:
        print(f"\n❌ Demo error: {e}")
        print("Make sure the server is running: python3 server.py")
