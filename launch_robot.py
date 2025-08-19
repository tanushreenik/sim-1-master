#!/usr/bin/env python3
"""
Autonomous Robot Launcher
Easy-to-use script to launch and test the autonomous robot navigation system
"""

import os
import sys
import time
import subprocess
import webbrowser
from pathlib import Path


def check_dependencies():
    """Check if required Python packages are installed"""
    print("🔍 Checking dependencies...")

    required_packages = [
        ("requests", "requests"),
        ("websockets", "websockets"),
        ("cv2", "opencv-python"),
        ("numpy", "numpy"),
        ("PIL", "pillow"),
        ("flask", "flask"),
    ]

    missing_packages = []

    for package_name, pip_name in required_packages:
        try:
            __import__(package_name)
            print(f"   ✅ {package_name}")
        except ImportError:
            print(f"   ❌ {package_name} (install with: pip install {pip_name})")
            missing_packages.append(pip_name)

    if missing_packages:
        print(f"\n⚠️  Missing packages: {', '.join(missing_packages)}")
        install = (
            input("Install missing packages automatically? (y/n): ").lower() == "y"
        )

        if install:
            try:
                subprocess.check_call(
                    [sys.executable, "-m", "pip", "install"] + missing_packages
                )
                print("✅ Packages installed successfully!")
                return True
            except subprocess.CalledProcessError:
                print("❌ Failed to install packages. Please install manually.")
                return False
        else:
            print("Please install missing packages manually before continuing.")
            return False

    print("✅ All dependencies satisfied!")
    return True


def start_server():
    """Start the simulation server"""
    print("🚀 Starting simulation server...")

    try:
        # Start server in background
        server_process = subprocess.Popen(
            [sys.executable, "server.py"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )

        # Wait for server to start
        time.sleep(3)

        # Check if server is running
        if server_process.poll() is None:
            print("   ✅ Server started successfully")
            print("   🌐 Flask API: http://localhost:5000")
            print("   🔌 WebSocket: ws://localhost:8080")
            return server_process
        else:
            stdout, stderr = server_process.communicate()
            print(f"   ❌ Server failed to start")
            print(f"   Error: {stderr}")
            return None

    except Exception as e:
        print(f"   ❌ Failed to start server: {e}")
        return None


def open_simulator():
    """Open the simulator in default browser"""
    print("🌐 Opening simulator in browser...")

    index_path = Path("index.html").absolute()
    if index_path.exists():
        try:
            webbrowser.open(f"file://{index_path}")
            print("   ✅ Simulator opened in browser")
            print(
                "   💡 Make sure the simulator shows 'WebSocket connected' in console"
            )
            return True
        except Exception as e:
            print(f"   ⚠️  Could not auto-open browser: {e}")
            print(f"   📁 Manually open: {index_path}")
            return False
    else:
        print("   ❌ index.html not found")
        return False


def run_autonomous_robot():
    """Run the autonomous robot navigation"""
    print("🤖 Launching Autonomous Robot Navigation System")
    print("=" * 60)

    # Check which version to run
    cv_robot_path = Path("cv_autonomous_robot.py")
    simple_robot_path = Path("simple_robot.py")

    if cv_robot_path.exists():
        script_to_run = "cv_autonomous_robot.py"
        print("🔬 Using Computer Vision implementation")
    elif simple_robot_path.exists():
        script_to_run = "simple_robot.py"
        print("🔧 Using Simple implementation")
    else:
        print("❌ No robot script found!")
        return False

    try:
        print(f"▶️  Running {script_to_run}...")
        print("\n" + "=" * 60)

        # Run the robot script
        result = subprocess.run([sys.executable, script_to_run], check=True)

        print("\n" + "=" * 60)
        print("✅ Robot navigation completed!")
        return True

    except subprocess.CalledProcessError as e:
        print(f"\n❌ Robot script failed with error code {e.returncode}")
        return False
    except KeyboardInterrupt:
        print("\n⏹️  Robot navigation stopped by user")
        return False


def show_menu():
    """Show the main menu"""
    print("\n🤖 AUTONOMOUS ROBOT LAUNCHER")
    print("=" * 40)
    print("1. Run Complete Test (Level 1)")
    print("2. Run with Moving Obstacles (Level 2)")
    print("3. Check Dependencies Only")
    print("4. Start Server Only")
    print("5. Open Simulator Only")
    print("0. Exit")
    print("=" * 40)

    choice = input("Select option (0-5): ").strip()
    return choice


def main():
    """Main launcher function"""
    print("🚀 AUTONOMOUS ROBOT NAVIGATION SYSTEM LAUNCHER")
    print("🔬 Computer Vision-Based Route Planning")
    print("=" * 60)

    # Change to script directory
    script_dir = Path(__file__).parent
    os.chdir(script_dir)

    server_process = None

    try:
        while True:
            choice = show_menu()

            if choice == "1":
                # Complete test
                print("\n🎯 LEVEL 1: Complete Autonomous Navigation Test")
                print("-" * 50)

                if not check_dependencies():
                    continue

                server_process = start_server()
                if not server_process:
                    continue

                time.sleep(2)
                open_simulator()

                input("\n⏸️  Press Enter when simulator is loaded and connected...")

                run_autonomous_robot()

            elif choice == "2":
                print("\n🎯 LEVEL 2: Moving Obstacles Test")
                print("⚠️  This feature requires manual activation in the script")
                print("📝 Edit cv_autonomous_robot.py and uncomment Level 2 test")

            elif choice == "3":
                check_dependencies()

            elif choice == "4":
                server_process = start_server()
                if server_process:
                    input("Press Enter to stop server...")

            elif choice == "5":
                open_simulator()

            elif choice == "0":
                print("👋 Goodbye!")
                break

            else:
                print("❌ Invalid choice. Please select 0-5.")

    except KeyboardInterrupt:
        print("\n\n⏹️  Launcher stopped by user")

    finally:
        # Clean up server process
        if server_process and server_process.poll() is None:
            print("🛑 Stopping server...")
            server_process.terminate()
            server_process.wait()
            print("   ✅ Server stopped")


if __name__ == "__main__":
    main()
