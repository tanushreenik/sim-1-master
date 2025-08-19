#!/usr/bin/env python3
"""
Fixed Autonomous Robot Navigation
Synchronous version that properly tracks position and avoids getting stuck
"""

import requests
import time
import json
import math
import random


class SimpleAutonomousRobot:
    def __init__(self, server_url="http://localhost:5000"):
        self.server_url = server_url
        self.current_position = {"x": 0, "y": 0, "z": 0}
        self.goal_position = None
        self.collision_count = 0
        self.step_size = 8.0
        self.max_attempts = 30
        self.stuck_threshold = 3

    def reset_simulation(self):
        """Reset the simulation"""
        print("🔄 Resetting simulation...")
        try:
            response = requests.post(f"{self.server_url}/reset")
            if response.status_code == 200:
                self.collision_count = 0
                # Don't reset position here - let it be updated by movement
                time.sleep(2)  # Wait for reset to complete
                print("   ✅ Reset successful")
                return True
            else:
                print(f"   ❌ Reset failed: {response.status_code}")
                return False
        except Exception as e:
            print(f"   ❌ Reset error: {e}")
            return False

    def set_goal(self, corner):
        """Set goal position to a corner"""
        print(f"🎯 Setting goal to {corner} corner...")
        try:
            response = requests.post(
                f"{self.server_url}/goal",
                json={"corner": corner},
                headers={"Content-Type": "application/json"},
            )
            if response.status_code == 200:
                result = response.json()
                self.goal_position = result["goal"]
                print(f"   ✅ Goal set: {self.goal_position}")
                return True
            else:
                print(f"   ❌ Goal setting failed: {response.status_code}")
                return False
        except Exception as e:
            print(f"   ❌ Goal setting error: {e}")
            return False

    def get_collision_count(self):
        """Get current collision count from server"""
        try:
            response = requests.get(f"{self.server_url}/collisions")
            if response.status_code == 200:
                return response.json()["count"]
            return 0
        except:
            return 0

    def move_robot_absolute(self, x, z):
        """Move robot to absolute position and wait for completion"""
        print(f"   🚶 Moving to ({x:.1f}, {z:.1f})")
        try:
            response = requests.post(
                f"{self.server_url}/move",
                json={"x": x, "z": z},
                headers={"Content-Type": "application/json"},
            )
            if response.status_code == 200:
                # Wait for movement to complete
                time.sleep(4)
                # Update our position estimate
                self.current_position["x"] = x
                self.current_position["z"] = z
                return True
            else:
                print(f"      ❌ Movement failed: {response.status_code}")
                return False
        except Exception as e:
            print(f"      ❌ Movement error: {e}")
            return False

    def move_robot_relative(self, distance, angle=0):
        """Move robot relative to current position"""
        print(f"   🔄 Relative move: {distance:.1f}m at {angle:.1f}°")
        try:
            response = requests.post(
                f"{self.server_url}/move_rel",
                json={"turn": angle, "distance": distance},
                headers={"Content-Type": "application/json"},
            )
            if response.status_code == 200:
                # Wait for movement to complete
                time.sleep(3)
                # Estimate new position
                angle_rad = math.radians(angle)
                dx = distance * math.sin(angle_rad)
                dz = distance * math.cos(angle_rad)
                self.current_position["x"] += dx
                self.current_position["z"] += dz
                return True
            else:
                print(f"      ❌ Relative movement failed: {response.status_code}")
                return False
        except Exception as e:
            print(f"      ❌ Relative movement error: {e}")
            return False

    def calculate_distance_to_goal(self):
        """Calculate distance to goal"""
        if not self.goal_position:
            return float("inf")

        dx = self.goal_position["x"] - self.current_position["x"]
        dz = self.goal_position["z"] - self.current_position["z"]

        return math.sqrt(dx * dx + dz * dz)

    def calculate_angle_to_goal(self):
        """Calculate angle to goal in degrees"""
        if not self.goal_position:
            return 0

        dx = self.goal_position["x"] - self.current_position["x"]
        dz = self.goal_position["z"] - self.current_position["z"]

        return math.degrees(math.atan2(dx, dz))

    def navigate_to_goal_simple(self):
        """Simple navigation strategy - move in steps toward goal"""
        print(f"🚀 Starting simple navigation to goal: {self.goal_position}")

        attempts = 0
        last_collision_count = self.get_collision_count()
        stuck_count = 0
        last_distance = float("inf")

        while attempts < self.max_attempts:
            attempts += 1
            distance = self.calculate_distance_to_goal()

            print(f"\n--- Step {attempts} ---")
            print(
                f"Current position: ({self.current_position['x']:.1f}, {self.current_position['z']:.1f})"
            )
            print(f"Distance to goal: {distance:.1f}")

            # Check if we reached the goal
            if distance < 5.0:
                print(f"   🎉 Goal reached! Final distance: {distance:.1f}")
                break

            # Check if we're stuck (distance not decreasing)
            if abs(distance - last_distance) < 1.0:
                stuck_count += 1
                print(f"   ⚠️ Stuck counter: {stuck_count}")

                if stuck_count >= self.stuck_threshold:
                    print("   🔄 Breaking out of stuck situation...")
                    # Try a random direction to get unstuck
                    random_angle = random.randint(-90, 90)
                    if self.move_robot_relative(self.step_size, random_angle):
                        stuck_count = 0
                        last_distance = self.calculate_distance_to_goal()
                        continue
            else:
                stuck_count = 0

            last_distance = distance

            # Check for new collisions
            current_collisions = self.get_collision_count()
            if current_collisions > last_collision_count:
                print(f"   💥 Collision detected! Total: {current_collisions}")
                last_collision_count = current_collisions

                # Back up and try different approach
                print("   ⬅️ Backing up...")
                if self.move_robot_relative(3.0, 180):  # Move backward
                    # Try moving at an angle
                    angle_offset = random.choice([-45, 45, -90, 90])
                    angle_to_goal = self.calculate_angle_to_goal() + angle_offset
                    print(f"   🔄 Trying angle: {angle_to_goal:.1f}°")
                    self.move_robot_relative(self.step_size, angle_to_goal)
                continue

            # Normal movement toward goal
            angle_to_goal = self.calculate_angle_to_goal()
            move_distance = min(self.step_size, distance - 2.0)  # Stop short of goal

            if move_distance > 1.0:
                success = self.move_robot_relative(move_distance, angle_to_goal)
                if not success:
                    print("   ❌ Movement failed, trying alternative...")
                    # Try direct absolute movement
                    target_x = self.current_position["x"] + 0.5 * (
                        self.goal_position["x"] - self.current_position["x"]
                    )
                    target_z = self.current_position["z"] + 0.5 * (
                        self.goal_position["z"] - self.current_position["z"]
                    )
                    self.move_robot_absolute(target_x, target_z)
            else:
                # Close to goal, make final approach
                print("   🎯 Making final approach...")
                self.move_robot_absolute(
                    self.goal_position["x"], self.goal_position["z"]
                )
                break

        final_collisions = self.get_collision_count()
        print(f"\n🏁 Navigation completed in {attempts} steps")
        print(f"   Final distance: {self.calculate_distance_to_goal():.1f}")
        print(f"   Total collisions: {final_collisions}")

        return final_collisions

    def run_four_corner_test(self):
        """Run navigation test for all four corners"""
        corners = ["NE", "NW", "SE", "SW"]
        results = {}

        print("🤖 SIMPLE AUTONOMOUS ROBOT NAVIGATION TEST")
        print("=" * 60)

        for i, corner in enumerate(corners):
            print(f"\n🎯 TEST {i+1}/4: Navigating to {corner} corner")
            print("-" * 40)

            # Reset simulation
            if not self.reset_simulation():
                print(f"Failed to reset for {corner}, skipping...")
                continue

            # Reset position estimate to origin
            self.current_position = {"x": 0, "y": 0, "z": 0}

            # Set goal
            if not self.set_goal(corner):
                print(f"Failed to set goal {corner}, skipping...")
                continue

            time.sleep(2)

            # Navigate
            start_time = time.time()
            collisions = self.navigate_to_goal_simple()
            end_time = time.time()

            duration = end_time - start_time
            final_distance = self.calculate_distance_to_goal()

            results[corner] = {
                "collisions": collisions,
                "duration": duration,
                "final_distance": final_distance,
                "success": final_distance < 10.0,
            }

            status = "✅" if results[corner]["success"] else "❌"
            print(
                f"{status} {corner}: {collisions} collisions, {duration:.1f}s, {final_distance:.1f}m from goal"
            )

            time.sleep(3)

        # Display final results
        print("\n" + "=" * 60)
        print("🏆 FINAL RESULTS")
        print("=" * 60)

        total_collisions = 0
        successful_runs = 0

        for corner, result in results.items():
            status = "✅" if result["success"] else "❌"
            print(
                f"{status} {corner}: {result['collisions']} collisions ({result['duration']:.1f}s, {result['final_distance']:.1f}m)"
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


def main():
    """Main function"""
    print("🚀 SIMPLE AUTONOMOUS ROBOT")
    print("🔧 Fixed version - no WebSocket dependency")
    print("=" * 50)

    robot = SimpleAutonomousRobot()

    # Test single navigation first
    print("🧪 Testing single navigation to NE...")
    robot.reset_simulation()
    robot.current_position = {"x": 0, "y": 0, "z": 0}  # Reset position
    time.sleep(2)

    if robot.set_goal("NE"):
        time.sleep(1)
        collisions = robot.navigate_to_goal_simple()
        print(f"✅ Test completed with {collisions} collisions")

        # Ask if user wants to continue with full test
        response = input("\nRun full 4-corner test? (y/n): ").lower().strip()
        if response == "y":
            robot.run_four_corner_test()
    else:
        print("❌ Failed to set goal for test")


if __name__ == "__main__":
    main()
