#!/usr/bin/env python3
"""
Level 3: Speed vs Collision Analysis
Tests robot navigation performance against varying obstacle speeds
"""

import asyncio
import json
import math
import time
import threading
import requests
import matplotlib.pyplot as plt
import numpy as np
from cv_autonomous_robot import CVAutonomousRobot


class SpeedAnalysisRobot(CVAutonomousRobot):
    """Extended robot for speed analysis testing"""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.test_results = {}

    def set_obstacle_speed(self, speed):
        """Set obstacle movement speed"""
        try:
            response = requests.post(
                f"{self.server_url}/obstacles/motion",
                json={
                    "enabled": True,
                    "speed": speed,
                    "bounce": True,
                    "bounds": {"minX": -45, "maxX": 45, "minZ": -45, "maxZ": 45},
                },
                headers={"Content-Type": "application/json"},
            )
            return response.status_code == 200
        except Exception as e:
            print(f"Error setting obstacle speed: {e}")
            return False

    def disable_obstacle_motion(self):
        """Disable obstacle movement"""
        try:
            response = requests.post(
                f"{self.server_url}/obstacles/motion",
                json={"enabled": False},
                headers={"Content-Type": "application/json"},
            )
            return response.status_code == 200
        except:
            return False

    def test_single_speed(self, speed, runs_per_speed=4):
        """Test navigation at a specific obstacle speed"""
        print(f"\n🏁 Testing obstacle speed: {speed:.3f}")
        print("-" * 40)

        corners = ["NE", "NW", "SE", "SW"]
        speed_results = []

        # Set obstacle speed
        if not self.set_obstacle_speed(speed):
            print(f"❌ Failed to set speed {speed}")
            return []

        for i, corner in enumerate(corners[:runs_per_speed]):
            print(f"   Run {i+1}/{runs_per_speed}: → {corner}")

            # Reset simulation
            self.reset_simulation()
            time.sleep(2)

            # Set goal
            self.set_goal(corner)
            time.sleep(1)

            # Navigate and measure
            start_time = time.time()
            start_collisions = self.collision_count

            self.navigate_to_goal()

            end_time = time.time()
            duration = end_time - start_time
            final_collisions = self.collision_count

            result = {
                "corner": corner,
                "collisions": final_collisions,
                "duration": duration,
                "speed": speed,
            }

            speed_results.append(result)
            print(f"      {final_collisions} collisions, {duration:.1f}s")

            time.sleep(2)

        return speed_results

    def run_speed_analysis(self, speed_range=None, runs_per_speed=4):
        """Run complete speed analysis"""
        if speed_range is None:
            speed_range = [0.0, 0.02, 0.04, 0.06, 0.08, 0.10]  # Static to fast

        print("🎯 LEVEL 3: SPEED vs COLLISION ANALYSIS")
        print("=" * 60)
        print(f"Testing {len(speed_range)} different obstacle speeds")
        print(f"Runs per speed: {runs_per_speed}")
        print("=" * 60)

        all_results = []
        speed_averages = []

        for speed in speed_range:
            speed_results = self.test_single_speed(speed, runs_per_speed)
            all_results.extend(speed_results)

            if speed_results:
                avg_collisions = sum(r["collisions"] for r in speed_results) / len(
                    speed_results
                )
                avg_duration = sum(r["duration"] for r in speed_results) / len(
                    speed_results
                )

                speed_averages.append(
                    {
                        "speed": speed,
                        "avg_collisions": avg_collisions,
                        "avg_duration": avg_duration,
                        "runs": len(speed_results),
                    }
                )

                print(
                    f"   📊 Average: {avg_collisions:.1f} collisions, {avg_duration:.1f}s"
                )

        # Disable obstacle motion
        self.disable_obstacle_motion()

        # Display results
        self.display_analysis_results(speed_averages, all_results)

        # Generate graph
        self.generate_speed_collision_graph(speed_averages)

        return speed_averages, all_results

    def display_analysis_results(self, speed_averages, all_results):
        """Display comprehensive analysis results"""
        print("\n" + "=" * 60)
        print("📊 SPEED vs COLLISION ANALYSIS RESULTS")
        print("=" * 60)

        print("Speed (units/frame) | Avg Collisions | Avg Time (s) | Runs")
        print("-" * 60)

        for result in speed_averages:
            print(
                f"{result['speed']:15.3f} | "
                f"{result['avg_collisions']:13.1f} | "
                f"{result['avg_duration']:11.1f} | "
                f"{result['runs']:4d}"
            )

        print("-" * 60)

        # Calculate correlation
        speeds = [r["speed"] for r in speed_averages]
        collisions = [r["avg_collisions"] for r in speed_averages]

        if len(speeds) > 1:
            correlation = np.corrcoef(speeds, collisions)[0, 1]
            print(f"📈 Correlation (speed vs collisions): {correlation:.3f}")

            if correlation > 0.5:
                print("   Strong positive correlation - collisions increase with speed")
            elif correlation > 0.2:
                print("   Moderate positive correlation")
            elif correlation < -0.2:
                print("   Negative correlation - unexpected result!")
            else:
                print("   Weak correlation")

        # Find optimal speed
        min_collision_result = min(speed_averages, key=lambda x: x["avg_collisions"])
        print(
            f"🏆 Best performance: Speed {min_collision_result['speed']:.3f} "
            f"({min_collision_result['avg_collisions']:.1f} avg collisions)"
        )

    def generate_speed_collision_graph(self, speed_averages):
        """Generate and save the speed vs collision graph"""
        print("\n📈 Generating speed vs collision graph...")

        try:
            speeds = [r["speed"] for r in speed_averages]
            collisions = [r["avg_collisions"] for r in speed_averages]
            durations = [r["avg_duration"] for r in speed_averages]

            # Create figure with two subplots
            fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))

            # Plot 1: Speed vs Collisions
            ax1.plot(speeds, collisions, "bo-", linewidth=2, markersize=8)
            ax1.set_xlabel("Obstacle Speed (units/frame)")
            ax1.set_ylabel("Average Collisions per Run")
            ax1.set_title("Robot Navigation Performance vs Obstacle Speed")
            ax1.grid(True, alpha=0.3)

            # Add trend line
            if len(speeds) > 2:
                z = np.polyfit(speeds, collisions, 1)
                p = np.poly1d(z)
                ax1.plot(speeds, p(speeds), "r--", alpha=0.8, label=f"Trend line")
                ax1.legend()

            # Plot 2: Speed vs Duration
            ax2.plot(speeds, durations, "go-", linewidth=2, markersize=8)
            ax2.set_xlabel("Obstacle Speed (units/frame)")
            ax2.set_ylabel("Average Navigation Time (seconds)")
            ax2.set_title("Navigation Time vs Obstacle Speed")
            ax2.grid(True, alpha=0.3)

            plt.tight_layout()

            # Save graph
            filename = f"speed_analysis_{int(time.time())}.png"
            plt.savefig(filename, dpi=300, bbox_inches="tight")
            print(f"   ✅ Graph saved as: {filename}")

            # Show graph
            plt.show()

        except ImportError:
            print("   ⚠️  matplotlib not available, skipping graph generation")
            print("   💡 Install with: pip install matplotlib")
        except Exception as e:
            print(f"   ❌ Error generating graph: {e}")


def main():
    """Main function for Level 3 testing"""
    print("🚀 AUTONOMOUS ROBOT - LEVEL 3 ANALYSIS")
    print("📊 Speed vs Collision Performance Testing")
    print("=" * 60)

    # Initialize robot
    robot = SpeedAnalysisRobot()
    robot.setup_websocket_sync()

    print("⚙️  Configuration:")
    print("   • Speed range: 0.0 to 0.10 (6 levels)")
    print("   • Runs per speed: 4 (one per corner)")
    print("   • Total tests: 24 navigation runs")
    print("   • Computer vision obstacle detection")

    # Confirm start
    start = (
        input(
            "\n🤔 Start Level 3 analysis? This will take ~15-20 minutes (y/n): "
        ).lower()
        == "y"
    )
    if not start:
        print("👋 Analysis cancelled")
        return

    # Run analysis
    speed_averages, all_results = robot.run_speed_analysis()

    # Save results to file
    results_filename = f"level3_results_{int(time.time())}.json"
    try:
        with open(results_filename, "w") as f:
            json.dump(
                {
                    "speed_averages": speed_averages,
                    "all_results": all_results,
                    "timestamp": time.time(),
                    "test_type": "Level 3 Speed Analysis",
                },
                f,
                indent=2,
            )
        print(f"📁 Detailed results saved to: {results_filename}")
    except Exception as e:
        print(f"⚠️  Could not save results file: {e}")

    print("\n" + "=" * 60)
    print("🎉 LEVEL 3 ANALYSIS COMPLETED!")
    print("=" * 60)
    print("📋 Deliverables generated:")
    print("   ✅ Speed vs collision correlation data")
    print("   ✅ Performance graph (PNG)")
    print("   ✅ Detailed results (JSON)")
    print("   ✅ Statistical analysis")

    # Summary for report
    if speed_averages:
        min_speed = min(r["speed"] for r in speed_averages)
        max_speed = max(r["speed"] for r in speed_averages)
        min_collisions = min(r["avg_collisions"] for r in speed_averages)
        max_collisions = max(r["avg_collisions"] for r in speed_averages)

        print(f"\n📈 Performance Summary:")
        print(f"   • Speed range tested: {min_speed:.3f} to {max_speed:.3f}")
        print(f"   • Collision range: {min_collisions:.1f} to {max_collisions:.1f}")
        print(
            f"   • Performance variation: {max_collisions - min_collisions:.1f} collisions"
        )


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n⏹️  Analysis stopped by user")
    except Exception as e:
        print(f"❌ Error: {e}")
