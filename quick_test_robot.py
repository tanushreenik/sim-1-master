#!/usr/bin/env python3
"""
Quick Autonomous Robot Test
Simple test version that runs automatically without user input
"""

import requests
import time
import json
import math
import random


class QuickTestRobot:
    def __init__(self, server_url="http://localhost:5000"):
        self.server_url = server_url
        self.current_position = {"x": 0, "y": 0, "z": 0}
        self.goal_position = None
        self.collision_count = 0
        self.step_size = 8.0

    def reset_simulation(self):
        """Reset the simulation and position"""
        print("🔄 Resetting simulation...")
        try:
            response = requests.post(f"{self.server_url}/reset", timeout=5)
            if response.status_code == 200:
                self.collision_count = 0
                self.current_position = {"x": 0, "y": 0, "z": 0}
                time.sleep(2)
                print("   ✅ Reset successful")
                return True
            print(f"   ❌ Reset failed: {response.status_code}")
            return False
        except Exception as e:
            print(f"   ❌ Reset error: {e}")
            return False

    def set_goal(self, corner):
        """Set goal position"""
        print(f"🎯 Setting goal to {corner}")
        try:
            response = requests.post(
                f"{self.server_url}/goal",
                json={"corner": corner},
                headers={"Content-Type": "application/json"},
                timeout=5,
            )
            if response.status_code == 200:
                result = response.json()
                self.goal_position = result["goal"]
                print(f"   Goal: {self.goal_position}")
                return True
            else:
                print(f"   ❌ Goal failed: {response.status_code} - {response.text}")
                return False
        except Exception as e:
            print(f"   ❌ Goal error: {e}")
            return False

    def move_robot(self, x=None, z=None, turn=None, distance=None):
        """Move robot and update position"""
        try:
            if x is not None and z is not None:
                # Absolute movement
                response = requests.post(
                    f"{self.server_url}/move",
                    json={"x": x, "z": z},
                    headers={"Content-Type": "application/json"},
                    timeout=10,
                )
                if response.status_code == 200:
                    time.sleep(2)
                    self.current_position["x"] = x
                    self.current_position["z"] = z
                    return True

            elif turn is not None and distance is not None:
                # Relative movement
                response = requests.post(
                    f"{self.server_url}/move_rel",
                    json={"turn": turn, "distance": distance},
                    headers={"Content-Type": "application/json"},
                    timeout=10,
                )
                if response.status_code == 200:
                    time.sleep(2)
                    # Update position estimate
                    angle_rad = math.radians(turn)
                    dx = distance * math.sin(angle_rad)
                    dz = distance * math.cos(angle_rad)
                    self.current_position["x"] += dx
                    self.current_position["z"] += dz
                    return True

            return False
        except Exception as e:
            print(f"   ❌ Movement error: {e}")
            return False

    def get_collision_count(self):
        """Get current collision count"""
        try:
            response = requests.get(f"{self.server_url}/collisions", timeout=5)
            if response.status_code == 200:
                return response.json()["count"]
            return self.collision_count
        except:
            return self.collision_count

    def calculate_distance_to_goal(self):
        """Calculate distance to goal"""
        if not self.goal_position:
            return float("inf")

        dx = self.goal_position["x"] - self.current_position["x"]
        dz = self.goal_position["z"] - self.current_position["z"]

        return math.sqrt(dx * dx + dz * dz)

    def calculate_angle_to_goal(self):
        """Calculate angle to goal"""
        if not self.goal_position:
            return 0

        dx = self.goal_position["x"] - self.current_position["x"]
        dz = self.goal_position["z"] - self.current_position["z"]

        return math.degrees(math.atan2(dx, dz))

    def navigate_to_goal(self, max_steps=15):
        """Navigate to goal using simple logic"""
        print("🚀 Starting autonomous navigation...")

        for step in range(max_steps):
            distance = self.calculate_distance_to_goal()

            print(f"\n--- Step {step+1} ---")
            print(
                f"Position: ({self.current_position['x']:.1f}, {self.current_position['z']:.1f})"
            )
            print(f"Distance to goal: {distance:.1f}")

            # Check if goal is reached
            if distance < 5.0:
                print("🎯 Close to goal, making final approach...")
                if self.move_robot(
                    x=self.goal_position["x"], z=self.goal_position["z"]
                ):
                    time.sleep(1)
                    final_distance = self.calculate_distance_to_goal()
                    if final_distance < 8.0:
                        print(f"🎉 Goal reached! Final distance: {final_distance:.1f}")
                        break

            # Check for collisions
            current_collisions = self.get_collision_count()
            if current_collisions > self.collision_count:
                print(f"💥 Collision detected! Total: {current_collisions}")
                self.collision_count = current_collisions

                # Back up and try different approach
                print("⬅️ Backing up...")
                self.move_robot(turn=180, distance=4.0)
                continue

            # Move toward goal
            angle_to_goal = self.calculate_angle_to_goal()
            print(f"Goal angle: {angle_to_goal:.1f}°")

            # Add some randomness to avoid getting stuck
            angle_variation = random.randint(-15, 15)
            target_angle = angle_to_goal + angle_variation

            self.move_robot(turn=target_angle, distance=self.step_size)

        return self.get_collision_count()


def main():
    """Main function"""
    print("🤖 QUICK AUTONOMOUS ROBOT TEST")
    print("=" * 50)

    robot = QuickTestRobot()

    # Test connection first
    try:
        response = requests.get("http://localhost:5000/collisions", timeout=5)
        if response.status_code != 200:
            print("❌ Server not responding properly")
            return
    except:
        print("❌ Cannot connect to server at http://localhost:5000")
        print("   Make sure the server is running with: python3 server.py")
        return

    print("✅ Connected to server")

    # Quick test to NE corner
    print("\n🎯 Testing autonomous navigation to NE corner...")

    if not robot.reset_simulation():
        print("❌ Failed to reset")
        return

    if not robot.set_goal("NE"):
        print("❌ Failed to set goal")
        return

    time.sleep(1)

    # Navigate
    start_time = time.time()
    collisions = robot.navigate_to_goal()
    end_time = time.time()

    duration = end_time - start_time
    final_distance = robot.calculate_distance_to_goal()

    print(f"\n🏁 Navigation completed!")
    print(f"   Time: {duration:.1f} seconds")
    print(f"   Final distance: {final_distance:.1f}")
    print(f"   Total collisions: {collisions}")

    if final_distance < 10.0:
        print("   ✅ SUCCESS - Goal reached!")
    else:
        print("   ⚠️ Partial success - Close to goal")

    print("\n✨ Autonomous robot test completed!")


if __name__ == "__main__":
    main()
