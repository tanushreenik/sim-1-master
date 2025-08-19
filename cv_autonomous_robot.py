#!/usr/bin/env python3
"""
Computer Vision-Based Autonomous Robot Navigation
This implements the complete solution for Task 1 with computer vision capabilities.
"""

import asyncio
import base64
import json
import math
import random
import time
import threading
from io import BytesIO

try:
    import cv2
    import numpy as np
    import requests
    import websockets
    from PIL import Image

    CV_AVAILABLE = True
except ImportError as e:
    print(f"Warning: Some libraries not available: {e}")
    CV_AVAILABLE = False


class CVAutonomousRobot:
    def __init__(
        self, server_url="http://localhost:5000", ws_url="ws://localhost:8080"
    ):
        self.server_url = server_url
        self.ws_url = ws_url
        self.websocket = None
        self.current_position = {"x": 0, "y": 0, "z": 0}
        self.goal_position = None
        self.collision_count = 0
        self.is_moving = False
        self.last_image = None
        self.stuck_counter = 0
        self.max_stuck_attempts = 5
        self.previous_positions = []
        self.step_size = 5.0
        self.rotation_angle = 25
        self.navigation_active = False
        self.goal_reached = False

    def setup_websocket_sync(self):
        """Setup WebSocket connection synchronously"""
        self.ws_thread = threading.Thread(target=self.run_websocket_loop, daemon=True)
        self.ws_thread.start()
        time.sleep(2)  # Wait for connection

    def run_websocket_loop(self):
        """Run WebSocket in its own event loop"""
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(self.websocket_handler())

    async def websocket_handler(self):
        """Handle WebSocket connection"""
        try:
            self.websocket = await websockets.connect(self.ws_url)
            print("🔌 Connected to WebSocket")

            async for message in self.websocket:
                data = json.loads(message)
                await self.handle_message(data)

        except Exception as e:
            print(f"WebSocket error: {e}")

    async def handle_message(self, data):
        """Handle incoming WebSocket messages"""
        msg_type = data.get("type", "")

        if msg_type == "collision":
            self.collision_count += 1
            self.is_moving = False
            print(f"💥 Collision #{self.collision_count}")

        elif msg_type == "confirmation":
            message = data.get("message", "")
            if "Arrived at target" in message:
                self.is_moving = False
                if "position" in data:
                    self.current_position = data["position"]

        elif msg_type == "goal_reached":
            print(f"🎉 GOAL REACHED! Position: {data.get('position')}")
            self.goal_reached = True
            self.navigation_active = False

        elif msg_type == "capture_image_response":
            self.last_image = data.get("image")
            if "position" in data:
                self.current_position = data["position"]

    def reset_simulation(self):
        """Reset the simulation"""
        print("🔄 Resetting simulation...")
        try:
            response = requests.post(f"{self.server_url}/reset")
            if response.status_code == 200:
                self.collision_count = 0
                self.current_position = {"x": 0, "y": 0, "z": 0}
                self.stuck_counter = 0
                self.previous_positions = []
                self.goal_reached = False
                time.sleep(1)
                return True
            return False
        except Exception as e:
            print(f"Reset error: {e}")
            return False

    def set_goal(self, corner):
        """Set goal position"""
        print(f"🎯 Setting goal to {corner}")
        try:
            response = requests.post(
                f"{self.server_url}/goal",
                json={"corner": corner},
                headers={"Content-Type": "application/json"},
            )
            if response.status_code == 200:
                result = response.json()
                self.goal_position = result["goal"]
                print(f"   Goal: {self.goal_position}")
                return True
            return False
        except Exception as e:
            print(f"Goal setting error: {e}")
            return False

    def capture_image(self):
        """Capture image from robot camera"""
        try:
            response = requests.post(f"{self.server_url}/capture")
            return response.status_code == 200
        except:
            return False

    def analyze_image_simple(self):
        """Simple image analysis without CV libraries"""
        if not self.last_image:
            return {"safe_directions": ["forward"], "obstacle_detected": False}

        try:
            # Decode base64 image
            image_data = base64.b64decode(self.last_image.split(",")[1])

            # Simple heuristic: if image data is large, assume obstacles present
            image_size = len(image_data)

            # Very basic obstacle detection based on image characteristics
            if image_size > 50000:  # Arbitrary threshold
                safe_directions = ["left", "right"]
                obstacle_detected = True
            else:
                safe_directions = ["forward", "left", "right"]
                obstacle_detected = False

            return {
                "safe_directions": safe_directions,
                "obstacle_detected": obstacle_detected,
            }

        except Exception as e:
            print(f"Image analysis error: {e}")
            return {"safe_directions": ["forward"], "obstacle_detected": False}

    def analyze_image_cv(self):
        """Advanced image analysis with computer vision"""
        if not self.last_image or not CV_AVAILABLE:
            return self.analyze_image_simple()

        try:
            # Decode base64 image
            image_data = base64.b64decode(self.last_image.split(",")[1])
            image = Image.open(BytesIO(image_data))
            cv_image = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)

            height, width = cv_image.shape[:2]

            # Convert to HSV for better color detection
            hsv = cv2.cvtColor(cv_image, cv2.COLOR_BGR2HSV)

            # Detect green obstacles (green cubes)
            lower_green = np.array([35, 40, 40])
            upper_green = np.array([85, 255, 255])
            green_mask = cv2.inRange(hsv, lower_green, upper_green)

            # Analyze different regions of the image
            left_region = green_mask[:, : width // 3]
            center_region = green_mask[:, width // 3 : 2 * width // 3]
            right_region = green_mask[:, 2 * width // 3 :]

            # Count obstacles in each region
            left_obstacles = np.sum(left_region > 0)
            center_obstacles = np.sum(center_region > 0)
            right_obstacles = np.sum(right_region > 0)

            threshold = 500  # Pixels threshold for obstacle detection

            safe_directions = []
            if left_obstacles < threshold:
                safe_directions.append("left")
            if center_obstacles < threshold:
                safe_directions.append("forward")
            if right_obstacles < threshold:
                safe_directions.append("right")

            if not safe_directions:
                safe_directions = ["backward"]

            obstacle_detected = (
                max(left_obstacles, center_obstacles, right_obstacles) > threshold
            )

            return {
                "safe_directions": safe_directions,
                "obstacle_detected": obstacle_detected,
                "obstacle_counts": {
                    "left": left_obstacles,
                    "center": center_obstacles,
                    "right": right_obstacles,
                },
            }

        except Exception as e:
            print(f"CV analysis error: {e}")
            return self.analyze_image_simple()

    def calculate_direction_to_goal(self):
        """Calculate angle to goal"""
        if not self.goal_position:
            return 0

        dx = self.goal_position["x"] - self.current_position["x"]
        dz = self.goal_position["z"] - self.current_position["z"]

        return math.degrees(math.atan2(dx, dz))

    def calculate_distance_to_goal(self):
        """Calculate distance to goal"""
        if not self.goal_position:
            return float("inf")

        dx = self.goal_position["x"] - self.current_position["x"]
        dz = self.goal_position["z"] - self.current_position["z"]

        return math.sqrt(dx * dx + dz * dz)

    def is_stuck(self):
        """Check if robot is stuck"""
        if len(self.previous_positions) < 3:
            return False

        for pos in self.previous_positions[-3:]:
            dist = math.sqrt(
                (pos["x"] - self.current_position["x"]) ** 2
                + (pos["z"] - self.current_position["z"]) ** 2
            )
            if dist < 2.0:
                return True
        return False

    def move_robot(self, x=None, z=None, turn=None, distance=None):
        """Move the robot"""
        try:
            if x is not None and z is not None:
                response = requests.post(
                    f"{self.server_url}/move",
                    json={"x": x, "z": z},
                    headers={"Content-Type": "application/json"},
                )
            elif turn is not None and distance is not None:
                response = requests.post(
                    f"{self.server_url}/move_rel",
                    json={"turn": turn, "distance": distance},
                    headers={"Content-Type": "application/json"},
                )
            else:
                return False

            if response.status_code == 200:
                self.is_moving = True
                self.previous_positions.append(self.current_position.copy())
                if len(self.previous_positions) > 10:
                    self.previous_positions.pop(0)
                return True
            return False

        except Exception as e:
            print(f"Movement error: {e}")
            return False

    def navigate_to_goal(self):
        """Main navigation logic with computer vision"""
        print("🚀 Starting autonomous navigation...")
        self.navigation_active = True
        self.goal_reached = False

        attempts = 0
        max_attempts = 100

        while (
            self.navigation_active and attempts < max_attempts and not self.goal_reached
        ):
            attempts += 1
            print(f"\n--- Step {attempts} ---")

            # Check distance to goal
            distance_to_goal = self.calculate_distance_to_goal()
            print(f"Distance to goal: {distance_to_goal:.1f}")

            if distance_to_goal < 4.0:
                print("🎯 Close to goal, making final approach...")
                self.move_robot(x=self.goal_position["x"], z=self.goal_position["z"])
                time.sleep(4)
                if distance_to_goal < 2.0:
                    break
                continue

            # Capture and analyze current view
            if self.capture_image():
                time.sleep(1)  # Wait for image

                if self.last_image:
                    # Analyze image for obstacles
                    vision_data = self.analyze_image_cv()
                    angle_to_goal = self.calculate_direction_to_goal()

                    print(f"Vision: {vision_data['safe_directions']}")
                    print(f"Goal angle: {angle_to_goal:.1f}°")

                    # Decide next move based on vision and goal
                    if self.is_stuck():
                        self.stuck_counter += 1
                        print(f"🔄 Stuck detection #{self.stuck_counter}")

                        if self.stuck_counter > self.max_stuck_attempts:
                            # Aggressive unstuck maneuver
                            random_angle = random.randint(-90, 90)
                            self.move_robot(
                                turn=random_angle, distance=self.step_size * 1.5
                            )
                            self.stuck_counter = 0
                        else:
                            # Gentle turn
                            self.move_robot(turn=45, distance=1.0)

                    elif (
                        "forward" in vision_data["safe_directions"]
                        and not vision_data["obstacle_detected"]
                    ):
                        # Clear path forward
                        self.move_robot(turn=angle_to_goal, distance=self.step_size)

                    elif vision_data["safe_directions"]:
                        # Choose best safe direction toward goal
                        best_angle = angle_to_goal

                        if (
                            "left" in vision_data["safe_directions"]
                            and "right" in vision_data["safe_directions"]
                        ):
                            # Both sides safe, choose closer to goal angle
                            left_angle = angle_to_goal - 45
                            right_angle = angle_to_goal + 45

                            if abs(left_angle) < abs(right_angle):
                                best_angle = left_angle
                            else:
                                best_angle = right_angle

                        elif "left" in vision_data["safe_directions"]:
                            best_angle = angle_to_goal - 45
                        elif "right" in vision_data["safe_directions"]:
                            best_angle = angle_to_goal + 45

                        self.move_robot(turn=best_angle, distance=self.step_size)

                    else:
                        # No safe directions, back up
                        print("⬅️ No safe path, backing up...")
                        self.move_robot(turn=180, distance=self.step_size * 0.5)

            # Wait for movement to complete
            time.sleep(3)
            while self.is_moving and attempts < max_attempts:
                time.sleep(0.5)
                attempts += 0.1

        print(f"🏁 Navigation completed in {attempts} steps")
        print(f"Total collisions: {self.collision_count}")
        return self.collision_count

    def run_four_corner_navigation(self):
        """Run navigation test for all four corners"""
        corners = ["NE", "NW", "SE", "SW"]
        results = {}

        print("🤖 AUTONOMOUS ROBOT NAVIGATION - 4 CORNER TEST")
        print("=" * 60)
        print("Using Computer Vision for Obstacle Detection")
        print("=" * 60)

        for i, corner in enumerate(corners):
            print(f"\n🎯 TEST {i+1}/4: Navigating to {corner} corner")
            print("-" * 40)

            # Reset and setup
            if not self.reset_simulation():
                print(f"❌ Failed to reset for {corner}")
                continue

            time.sleep(2)

            if not self.set_goal(corner):
                print(f"❌ Failed to set goal {corner}")
                continue

            time.sleep(1)

            # Navigate
            start_time = time.time()
            start_collisions = self.collision_count

            collisions = self.navigate_to_goal()

            end_time = time.time()
            duration = end_time - start_time

            results[corner] = {
                "collisions": collisions,
                "duration": duration,
                "success": self.goal_reached or self.calculate_distance_to_goal() < 5.0,
            }

            print(f"✅ {corner}: {collisions} collisions in {duration:.1f}s")
            time.sleep(2)

        # Calculate and display results
        print("\n" + "=" * 60)
        print("🏆 FINAL RESULTS - LEVEL 1 DELIVERABLE")
        print("=" * 60)

        total_collisions = 0
        successful_runs = 0

        for corner, result in results.items():
            status = "✅" if result["success"] else "❌"
            print(
                f"{status} {corner}: {result['collisions']} collisions ({result['duration']:.1f}s)"
            )
            total_collisions += result["collisions"]
            if result["success"]:
                successful_runs += 1

        avg_collisions = total_collisions / len(results) if results else 0
        success_rate = successful_runs / len(results) * 100 if results else 0

        print(f"\n📊 SUMMARY:")
        print(f"   • Total collisions: {total_collisions}")
        print(f"   • Average collisions per run: {avg_collisions:.1f}")
        print(f"   • Success rate: {success_rate:.1f}%")

        return results


def test_moving_obstacles():
    """Test Level 2: Navigation with moving obstacles"""
    print("\n🚀 LEVEL 2: Testing with Moving Obstacles")
    print("=" * 50)

    robot = CVAutonomousRobot()
    robot.setup_websocket_sync()

    # Enable moving obstacles
    try:
        response = requests.post(
            f"{robot.server_url}/obstacles/motion",
            json={
                "enabled": True,
                "speed": 0.03,  # Slow speed for testing
                "bounce": True,
            },
            headers={"Content-Type": "application/json"},
        )
        if response.status_code == 200:
            print("✅ Moving obstacles enabled")
        else:
            print("❌ Failed to enable moving obstacles")
            return
    except Exception as e:
        print(f"❌ Error enabling moving obstacles: {e}")
        return

    # Run navigation with moving obstacles
    results = robot.run_four_corner_navigation()

    # Disable moving obstacles
    try:
        requests.post(
            f"{robot.server_url}/obstacles/motion",
            json={"enabled": False},
            headers={"Content-Type": "application/json"},
        )
        print("Moving obstacles disabled")
    except:
        pass

    return results


def main():
    """Main function - Run Level 1 test"""
    print("🤖 AUTONOMOUS ROBOT NAVIGATION SYSTEM")
    print("🔬 Computer Vision-Based Obstacle Avoidance")
    print("=" * 50)

    # Initialize robot
    robot = CVAutonomousRobot()

    # Setup WebSocket connection
    print("🔌 Setting up WebSocket connection...")
    robot.setup_websocket_sync()

    print("🚀 Starting Level 1: Static Obstacles Test")

    # Run the four corner navigation test
    results = robot.run_four_corner_navigation()

    print("\n" + "=" * 50)
    print("📋 LEVEL 1 COMPLETED!")
    print("📹 Record a video of this run showing:")
    print("   • Robot moving autonomously")
    print("   • Reaching goals in all 4 corners")
    print("   • Using computer vision for navigation")
    print(
        f"   • Average collisions: {sum(r['collisions'] for r in results.values()) / len(results):.1f}"
    )

    # Optional: Run Level 2 test
    run_level_2 = (
        input("\n🤔 Run Level 2 test with moving obstacles? (y/n): ").lower() == "y"
    )
    if run_level_2:
        test_moving_obstacles()


if __name__ == "__main__":
    main()
