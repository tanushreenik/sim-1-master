#!/usr/bin/env python3
"""
Autonomous Robot Navigation with Computer Vision
This script implements a self-driving robot that uses computer vision
to navigate to goal positions while avoiding obstacles.
"""

import asyncio
import base64
import cv2
import json
import numpy as np
import requests
import time
import websockets
from io import BytesIO
from PIL import Image
import math
import random


class AutonomousRobot:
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
        self.step_size = 8.0  # Smaller steps for better navigation
        self.rotation_angle = 30  # Degrees to rotate when stuck

    async def connect_websocket(self):
        """Connect to the WebSocket server"""
        try:
            self.websocket = await websockets.connect(self.ws_url)
            print("Connected to WebSocket server")

            # Listen for messages
            asyncio.create_task(self.listen_websocket())

        except Exception as e:
            print(f"Failed to connect to WebSocket: {e}")

    async def listen_websocket(self):
        """Listen for WebSocket messages"""
        try:
            async for message in self.websocket:
                data = json.loads(message)
                await self.handle_websocket_message(data)
        except Exception as e:
            print(f"WebSocket listener error: {e}")

    async def handle_websocket_message(self, data):
        """Handle incoming WebSocket messages"""
        if data.get("type") == "collision":
            self.collision_count += 1
            print(f"Collision detected! Total collisions: {self.collision_count}")
            self.is_moving = False

        elif data.get("type") == "confirmation":
            if "Arrived at target" in data.get("message", ""):
                self.is_moving = False
                self.current_position = data.get("position", self.current_position)
                print(f"Arrived at position: {self.current_position}")

        elif data.get("type") == "goal_reached":
            print(f"🎉 Goal reached! Position: {data.get('position')}")
            print(f"Total collisions: {self.collision_count}")
            return True  # Signal goal reached

        elif data.get("type") == "capture_image_response":
            self.last_image = data.get("image")
            self.current_position = data.get("position", self.current_position)

    def set_goal(self, corner):
        """Set goal position to a corner"""
        try:
            response = requests.post(
                f"{self.server_url}/goal",
                json={"corner": corner},
                headers={"Content-Type": "application/json"},
            )
            if response.status_code == 200:
                result = response.json()
                self.goal_position = result["goal"]
                print(f"Goal set to {corner}: {self.goal_position}")
                return True
            else:
                print(f"Failed to set goal: {response.text}")
                return False
        except Exception as e:
            print(f"Error setting goal: {e}")
            return False

    def reset_simulation(self):
        """Reset the simulation"""
        try:
            response = requests.post(f"{self.server_url}/reset")
            if response.status_code == 200:
                self.collision_count = 0
                self.current_position = {"x": 0, "y": 0, "z": 0}
                self.stuck_counter = 0
                self.previous_positions = []
                print("Simulation reset")
                return True
            else:
                print(f"Failed to reset: {response.text}")
                return False
        except Exception as e:
            print(f"Error resetting: {e}")
            return False

    def capture_image(self):
        """Capture image from robot's camera"""
        try:
            response = requests.post(f"{self.server_url}/capture")
            if response.status_code == 200:
                # Wait a moment for the image to be captured and sent via WebSocket
                time.sleep(0.5)
                return True
            else:
                print(f"Failed to capture image: {response.text}")
                return False
        except Exception as e:
            print(f"Error capturing image: {e}")
            return False

    def process_image(self, base64_image):
        """Process the captured image to detect obstacles and free space"""
        try:
            # Decode base64 image
            image_data = base64.b64decode(base64_image.split(",")[1])
            image = Image.open(BytesIO(image_data))

            # Convert to OpenCV format
            cv_image = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)

            # Convert to HSV for better color detection
            hsv = cv2.cvtColor(cv_image, cv2.COLOR_BGR2HSV)

            # Detect green obstacles (obstacles are green cubes)
            lower_green = np.array([40, 50, 50])
            upper_green = np.array([80, 255, 255])
            green_mask = cv2.inRange(hsv, lower_green, upper_green)

            # Detect floor (gray)
            gray = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)

            # Find contours of obstacles
            contours, _ = cv2.findContours(
                green_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
            )

            # Analyze the image to find safe directions
            height, width = cv_image.shape[:2]

            # Divide image into sectors to analyze
            sectors = {
                "left": green_mask[:, : width // 3].sum(),
                "center": green_mask[:, width // 3 : 2 * width // 3].sum(),
                "right": green_mask[:, 2 * width // 3 :].sum(),
                "top": green_mask[: height // 2, :].sum(),
                "bottom": green_mask[height // 2 :, :].sum(),
            }

            # Find the direction with least obstacles
            safe_directions = []
            threshold = 1000  # Adjust based on testing

            if sectors["left"] < threshold:
                safe_directions.append("left")
            if sectors["right"] < threshold:
                safe_directions.append("right")
            if sectors["center"] < threshold:
                safe_directions.append("forward")

            return {
                "safe_directions": safe_directions,
                "obstacle_density": sectors,
                "image_shape": (height, width),
                "obstacles_detected": len(contours) > 0,
            }

        except Exception as e:
            print(f"Error processing image: {e}")
            return {
                "safe_directions": ["forward"],
                "obstacle_density": {},
                "image_shape": (0, 0),
                "obstacles_detected": False,
            }

    def calculate_direction_to_goal(self):
        """Calculate the direction to the goal from current position"""
        if not self.goal_position:
            return 0

        dx = self.goal_position["x"] - self.current_position["x"]
        dz = self.goal_position["z"] - self.current_position["z"]

        # Calculate angle to goal (in degrees)
        angle_to_goal = math.degrees(math.atan2(dx, dz))

        return angle_to_goal

    def calculate_distance_to_goal(self):
        """Calculate distance to goal"""
        if not self.goal_position:
            return float("inf")

        dx = self.goal_position["x"] - self.current_position["x"]
        dz = self.goal_position["z"] - self.current_position["z"]

        return math.sqrt(dx * dx + dz * dz)

    def is_stuck(self):
        """Check if robot is stuck in the same area"""
        if len(self.previous_positions) < 3:
            return False

        # Check if robot has been in similar positions recently
        recent_positions = self.previous_positions[-3:]
        for pos in recent_positions:
            dist = math.sqrt(
                (pos["x"] - self.current_position["x"]) ** 2
                + (pos["z"] - self.current_position["z"]) ** 2
            )
            if dist < 2.0:  # If within 2 units of a recent position
                return True

        return False

    def move_robot(self, x=None, z=None, turn=None, distance=None):
        """Move the robot using absolute or relative movement"""
        try:
            if x is not None and z is not None:
                # Absolute movement
                response = requests.post(
                    f"{self.server_url}/move",
                    json={"x": x, "z": z},
                    headers={"Content-Type": "application/json"},
                )
            elif turn is not None and distance is not None:
                # Relative movement
                response = requests.post(
                    f"{self.server_url}/move_rel",
                    json={"turn": turn, "distance": distance},
                    headers={"Content-Type": "application/json"},
                )
            else:
                print("Invalid movement parameters")
                return False

            if response.status_code == 200:
                self.is_moving = True
                # Store current position for stuck detection
                self.previous_positions.append(self.current_position.copy())
                if len(self.previous_positions) > 10:
                    self.previous_positions.pop(0)
                return True
            else:
                print(f"Failed to move robot: {response.text}")
                return False

        except Exception as e:
            print(f"Error moving robot: {e}")
            return False

    async def navigate_to_goal(self):
        """Main navigation logic using computer vision"""
        print("Starting navigation to goal...")

        while True:
            # Check if we reached the goal
            distance_to_goal = self.calculate_distance_to_goal()
            if distance_to_goal < 3.0:  # Close enough to goal
                print(f"Close to goal! Distance: {distance_to_goal:.2f}")
                # Make final approach
                self.move_robot(x=self.goal_position["x"], z=self.goal_position["z"])
                await asyncio.sleep(3)
                break

            # Capture and analyze current view
            if not self.capture_image():
                print("Failed to capture image, retrying...")
                await asyncio.sleep(1)
                continue

            # Wait for image to be received via WebSocket
            await asyncio.sleep(1)

            if not self.last_image:
                print("No image received, continuing...")
                await asyncio.sleep(1)
                continue

            # Process the image
            vision_data = self.process_image(self.last_image)

            # Calculate desired direction to goal
            angle_to_goal = self.calculate_direction_to_goal()

            print(f"Current position: {self.current_position}")
            print(f"Goal position: {self.goal_position}")
            print(f"Distance to goal: {distance_to_goal:.2f}")
            print(f"Angle to goal: {angle_to_goal:.1f}°")
            print(f"Safe directions: {vision_data['safe_directions']}")
            print(f"Obstacles detected: {vision_data['obstacles_detected']}")

            # Determine next move based on computer vision and goal direction
            if self.is_stuck():
                self.stuck_counter += 1
                print(f"Robot appears stuck! Attempt {self.stuck_counter}")

                if self.stuck_counter > self.max_stuck_attempts:
                    # Try a random direction to break free
                    random_angle = random.randint(-90, 90)
                    self.move_robot(turn=random_angle, distance=self.step_size)
                    self.stuck_counter = 0
                else:
                    # Try rotating to find a better path
                    self.move_robot(turn=self.rotation_angle, distance=0.1)

            elif (
                "forward" in vision_data["safe_directions"]
                and not vision_data["obstacles_detected"]
            ):
                # Path is clear, move toward goal
                # Use relative movement in the direction of the goal
                self.move_robot(turn=angle_to_goal, distance=self.step_size)

            elif vision_data["safe_directions"]:
                # Choose the safest direction that's closest to goal direction
                best_direction = None
                best_score = float("inf")

                for direction in vision_data["safe_directions"]:
                    if direction == "left":
                        dir_angle = angle_to_goal - 45
                    elif direction == "right":
                        dir_angle = angle_to_goal + 45
                    else:  # forward
                        dir_angle = angle_to_goal

                    # Score based on deviation from goal direction
                    angle_diff = abs(dir_angle - angle_to_goal)
                    if angle_diff < best_score:
                        best_score = angle_diff
                        best_direction = dir_angle

                if best_direction is not None:
                    self.move_robot(turn=best_direction, distance=self.step_size)
                else:
                    # No good direction, try to turn
                    self.move_robot(turn=45, distance=0.1)

            else:
                # No safe directions, need to back up and turn
                print("No safe directions, backing up and turning...")
                self.move_robot(turn=90, distance=2.0)

            # Wait for movement to complete
            await asyncio.sleep(3)

            # Wait for robot to stop moving
            while self.is_moving:
                await asyncio.sleep(0.5)

        print(f"Navigation complete! Total collisions: {self.collision_count}")
        return self.collision_count

    async def run_autonomous_navigation(self, goals=None):
        """Run autonomous navigation for multiple goals"""
        if goals is None:
            goals = ["NE", "NW", "SE", "SW"]  # All four corners

        results = {}

        print("🤖 Starting Autonomous Robot Navigation")
        print("=" * 50)

        for i, goal in enumerate(goals):
            print(f"\n🎯 Run {i+1}/4: Navigating to {goal} corner")
            print("-" * 30)

            # Reset simulation
            self.reset_simulation()
            await asyncio.sleep(2)

            # Set goal
            if not self.set_goal(goal):
                print(f"Failed to set goal {goal}, skipping...")
                continue

            await asyncio.sleep(1)

            # Start navigation
            start_time = time.time()
            collisions = await self.navigate_to_goal()
            end_time = time.time()

            duration = end_time - start_time
            results[goal] = {
                "collisions": collisions,
                "duration": duration,
                "success": True,
            }

            print(f"✅ Completed {goal}: {collisions} collisions in {duration:.1f}s")
            await asyncio.sleep(3)

        # Calculate and display results
        total_collisions = sum([r["collisions"] for r in results.values()])
        avg_collisions = total_collisions / len(results) if results else 0

        print("\n" + "=" * 50)
        print("🏆 NAVIGATION RESULTS")
        print("=" * 50)

        for goal, result in results.items():
            print(
                f"{goal}: {result['collisions']} collisions ({result['duration']:.1f}s)"
            )

        print(f"\nTotal collisions: {total_collisions}")
        print(f"Average collisions per run: {avg_collisions:.1f}")

        return results


async def main():
    """Main function to run the autonomous robot"""
    robot = AutonomousRobot()

    print("Connecting to robot simulator...")
    await robot.connect_websocket()
    await asyncio.sleep(2)

    # Run autonomous navigation for all four corners
    results = await robot.run_autonomous_navigation()

    return results


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nNavigation stopped by user")
    except Exception as e:
        print(f"Error: {e}")
