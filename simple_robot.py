#!/usr/bin/env python3
"""
Simplified Autonomous Robot Navigation
Version 1: Basic navigation with simple obstacle avoidance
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
        self.step_size = 6.0
        self.max_attempts = 50

    def reset_simulation(self):
        """Reset the simulation"""
        print("🔄 Resetting simulation...")
        try:
            response = requests.post(f"{self.server_url}/reset")
            if response.status_code == 200:
                self.collision_count = 0
                self.current_position = {"x": 0, "y": 0, "z": 0}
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
        """Get current collision count"""
        try:
            response = requests.get(f"{self.server_url}/collisions")
            if response.status_code == 200:
                return response.json()["count"]
            return 0
        except:
            return 0

    def move_towards_goal(self, avoid_obstacle=False):
        """Move towards the goal with simple obstacle avoidance"""
        if not self.goal_position:
            return False

        # Calculate direction to goal
        dx = self.goal_position["x"] - self.current_position["x"]
        dz = self.goal_position["z"] - self.current_position["z"]
        distance_to_goal = math.sqrt(dx * dx + dz * dz)

        if distance_to_goal < 3.0:
            # Close to goal, make final approach
            print(f"   🎯 Making final approach (distance: {distance_to_goal:.1f})")
            return self.move_robot(x=self.goal_position["x"], z=self.goal_position["z"])

        # If avoiding obstacle, add some randomness
        if avoid_obstacle:
            angle_offset = random.randint(-60, 60)
            angle_to_goal = math.degrees(math.atan2(dx, dz)) + angle_offset
        else:
            angle_to_goal = math.degrees(math.atan2(dx, dz))

        # Move in the direction of goal
        move_distance = min(self.step_size, distance_to_goal)

        print(
            f"   🚶 Moving towards goal (distance: {distance_to_goal:.1f}, angle: {angle_to_goal:.1f}°)"
        )
        return self.move_robot(turn=angle_to_goal, distance=move_distance)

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
                return True
            else:
                print(f"   ❌ Movement failed: {response.status_code}")
                return False

        except Exception as e:
            print(f"   ❌ Movement error: {e}")
            return False

    def capture_and_wait(self):
        """Capture image and update position"""
        try:
            requests.post(f"{self.server_url}/capture")
            time.sleep(1)  # Wait for capture
            return True
        except:
            return False

    def navigate_to_goal(self):
        """Navigate to goal using simple strategy"""
        print(f"🚀 Starting navigation to goal: {self.goal_position}")

        attempts = 0
        last_collision_count = 0
        stuck_counter = 0

        while attempts < self.max_attempts:
            attempts += 1
            print(f"\n--- Attempt {attempts} ---")

            # Update position by capturing image
            self.capture_and_wait()

            # Check collision count
            current_collisions = self.get_collision_count()
            if current_collisions > last_collision_count:
                print(f"   💥 Collision detected! Total: {current_collisions}")
                stuck_counter += 1
                last_collision_count = current_collisions

                # If stuck, try different approach
                if stuck_counter > 3:
                    print("   🔄 Trying evasive maneuver...")
                    # Random turn to get unstuck
                    random_turn = random.randint(45, 135)
                    self.move_robot(turn=random_turn, distance=self.step_size)
                    time.sleep(3)
                    stuck_counter = 0
                    continue

                # Back up and try different angle
                print("   ⬅️ Backing up and trying different approach...")
                self.move_robot(turn=180, distance=2)
                time.sleep(2)
                avoid_obstacle = True
            else:
                stuck_counter = 0
                avoid_obstacle = False

            # Move towards goal
            if self.move_towards_goal(avoid_obstacle):
                print("   ✅ Movement command sent")
                time.sleep(3)  # Wait for movement to complete

                # Check if we're close to goal
                dx = self.goal_position["x"] - self.current_position["x"]
                dz = self.goal_position["z"] - self.current_position["z"]
                distance = math.sqrt(dx * dx + dz * dz)

                if distance < 5.0:
                    print(f"   🎉 Close to goal! Distance: {distance:.1f}")
                    # Try final approach
                    time.sleep(2)
                    break
            else:
                print("   ❌ Movement failed")

        final_collisions = self.get_collision_count()
        print(f"\n🏁 Navigation completed in {attempts} attempts")
        print(f"   Total collisions: {final_collisions}")

        return final_collisions

    def run_four_corner_test(self):
        """Run navigation test for all four corners"""
        corners = ["NE", "NW", "SE", "SW"]
        results = {}

        print("🤖 AUTONOMOUS ROBOT NAVIGATION TEST")
        print("=" * 50)

        for i, corner in enumerate(corners):
            print(f"\n🎯 TEST {i+1}/4: Navigating to {corner} corner")
            print("-" * 30)

            # Reset simulation
            if not self.reset_simulation():
                print(f"Failed to reset for {corner}, skipping...")
                continue

            time.sleep(2)

            # Set goal
            if not self.set_goal(corner):
                print(f"Failed to set goal {corner}, skipping...")
                continue

            time.sleep(1)

            # Navigate
            start_time = time.time()
            collisions = self.navigate_to_goal()
            end_time = time.time()

            duration = end_time - start_time
            results[corner] = {"collisions": collisions, "duration": duration}

            print(f"✅ {corner} completed: {collisions} collisions in {duration:.1f}s")
            time.sleep(3)

        # Display results
        print("\n" + "=" * 50)
        print("🏆 FINAL RESULTS")
        print("=" * 50)

        total_collisions = 0
        for corner, result in results.items():
            print(
                f"{corner}: {result['collisions']} collisions ({result['duration']:.1f}s)"
            )
            total_collisions += result["collisions"]

        avg_collisions = total_collisions / len(results) if results else 0
        print(f"\nTotal collisions: {total_collisions}")
        print(f"Average collisions per run: {avg_collisions:.1f}")

        return results


def main():
    """Main function"""
    print("🚀 Starting Simple Autonomous Robot")

    # Wait a moment for server to be ready
    print("Waiting for server...")
    time.sleep(2)

    robot = SimpleAutonomousRobot()

    # Test single navigation first
    print("\n🧪 Testing single navigation to NE...")
    robot.reset_simulation()
    time.sleep(1)
    robot.set_goal("NE")
    time.sleep(1)
    collisions = robot.navigate_to_goal()
    print(f"Test completed with {collisions} collisions")

    # Ask user if they want to run full test
    print("\n" + "=" * 50)
    print("Single test completed!")
    print("To run the full 4-corner test, uncomment the line below:")
    print("# robot.run_four_corner_test()")
    print("=" * 50)

    # Uncomment this line to run full test:
    # robot.run_four_corner_test()


if __name__ == "__main__":
    main()
