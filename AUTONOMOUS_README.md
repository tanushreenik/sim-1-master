# Autonomous Robot Navigation System

## 🎯 Task 1: Computer Vision-Based Route Planning

This implementation creates a **fully autonomous robot** that uses **computer vision** to navigate to goal positions while avoiding obstacles in increasingly complex environments.

## 🚀 Features

- **Computer Vision**: Uses OpenCV to analyze captured images and detect obstacles
- **Autonomous Navigation**: No manual input after launch
- **Dynamic Goal Setting**: Automatically sets goals to different corners
- **Collision Avoidance**: Uses visual feedback to navigate around obstacles
- **Adaptive Behavior**: Implements stuck detection and recovery mechanisms
- **Performance Tracking**: Measures collision counts and navigation efficiency

## 📋 Requirements

### Software Dependencies

```bash
pip install websockets flask opencv-python pillow numpy requests
```

### Hardware Requirements

- Modern web browser (Chrome, Firefox, Safari)
- Python 3.7+
- Sufficient RAM for image processing

## 🏃 Quick Start

### 1. Start the Simulation Server

```bash
cd sim-1-master
python3 server.py
```

You should see:

```
* Running on http://127.0.0.1:5000
WebSocket server started on ws://localhost:8080
```

### 2. Open the Simulator

Open `index.html` in your web browser. The simulator should automatically connect to the WebSocket server.

### 3. Run the Autonomous Robot

#### Option A: Full Computer Vision Implementation

```bash
python3 cv_autonomous_robot.py
```

#### Option B: Simple Version (if CV libraries unavailable)

```bash
python3 simple_robot.py
```

## 🎮 Test Levels

### Level 1: Static Obstacles ✅

- **Objective**: Navigate to all 4 corners with static obstacles
- **Method**: Computer vision-based obstacle detection
- **Metrics**: Average collision count per run
- **Command**: `python3 cv_autonomous_robot.py`

### Level 2: Moving Obstacles 🔄

- **Objective**: Navigate with dynamically moving obstacles
- **Method**: Enhanced CV analysis with motion prediction
- **Metrics**: Collision count vs obstacle speed
- **Command**: Select "y" when prompted in Level 1

### Level 3: Speed Analysis 📊

- **Objective**: Test performance vs obstacle speed
- **Method**: Multiple runs with varying obstacle speeds
- **Output**: Graph of speed vs collision rate

## 🧠 Algorithm Overview

### Computer Vision Pipeline

1. **Image Capture**: Robot captures view through `/capture` endpoint
2. **Color Detection**: HSV color space analysis to detect green obstacles
3. **Region Analysis**: Divides view into left/center/right regions
4. **Obstacle Density**: Counts obstacle pixels in each region
5. **Safe Direction**: Determines collision-free movement directions

### Navigation Strategy

1. **Goal Direction**: Calculate angle to target corner
2. **Vision Analysis**: Analyze captured image for obstacles
3. **Path Planning**: Choose safest direction toward goal
4. **Stuck Detection**: Monitor position history for loops
5. **Recovery**: Execute evasive maneuvers when stuck

### Movement Logic

```python
if clear_path_to_goal:
    move_directly_to_goal()
elif safe_directions_available:
    choose_safest_direction_toward_goal()
elif stuck:
    execute_unstuck_maneuver()
else:
    backup_and_reassess()
```

## 📊 Performance Metrics

### Measured Parameters

- **Collision Count**: Total obstacles hit per run
- **Navigation Time**: Time to reach each goal
- **Success Rate**: Percentage of successful goal reaches
- **Path Efficiency**: Direct distance vs actual path taken

### Expected Results

- **Level 1**: 0-3 average collisions per corner
- **Level 2**: 1-5 average collisions with moving obstacles
- **Level 3**: Collision rate increases with obstacle speed

## 🎥 Video Recording Guide

### Level 1 Video Requirements

Record screen showing:

1. **Autonomous Launch**: Robot starting navigation
2. **Computer Vision**: Robot stopping/turning based on camera view
3. **Goal Reaching**: Successfully reaching all 4 corners
4. **Collision Tracking**: Display of collision counter
5. **Results Summary**: Final collision statistics

### Level 2 Video Requirements

Same as Level 1 plus:

1. **Moving Obstacles**: Visible obstacle motion
2. **Dynamic Avoidance**: Robot adapting to moving obstacles
3. **Performance Comparison**: Show difference vs static obstacles

## 🔧 Troubleshooting

### Common Issues

1. **"Import could not be resolved"**

   - Solution: `pip install opencv-python pillow numpy`

2. **WebSocket connection failed**

   - Solution: Ensure `server.py` is running and browser has `index.html` open

3. **Robot not moving**

   - Solution: Check server console for error messages
   - Verify browser WebSocket connection (check browser console)

4. **High collision rate**
   - Solution: Adjust `step_size` and `rotation_angle` parameters
   - Modify vision thresholds for obstacle detection

### Debug Mode

Add debug prints by modifying:

```python
# In cv_autonomous_robot.py, add:
print(f"Vision analysis: {vision_data}")
print(f"Current position: {self.current_position}")
```

## 🎯 Customization

### Adjust Navigation Parameters

```python
class CVAutonomousRobot:
    def __init__(self):
        self.step_size = 5.0        # Movement distance per step
        self.rotation_angle = 25    # Turn angle when avoiding
        self.max_stuck_attempts = 5 # Attempts before aggressive maneuver
```

### Modify Vision Sensitivity

```python
def analyze_image_cv(self):
    threshold = 500  # Lower = more sensitive obstacle detection
    lower_green = np.array([35, 40, 40])  # HSV range for obstacles
    upper_green = np.array([85, 255, 255])
```

## 📈 Results Analysis

### Level 1 Expected Output

```
🏆 FINAL RESULTS - LEVEL 1 DELIVERABLE
============================================================
✅ NE: 2 collisions (45.3s)
✅ NW: 1 collisions (38.7s)
✅ SE: 3 collisions (52.1s)
✅ SW: 2 collisions (41.9s)

📊 SUMMARY:
   • Total collisions: 8
   • Average collisions per run: 2.0
   • Success rate: 100.0%
```

### Level 3 Graph Generation

Use the results to create a graph:

- X-axis: Obstacle speed (0.01 to 0.10)
- Y-axis: Average collisions per run
- Expected trend: Increasing collision rate with speed

## 🔬 Technical Implementation

### Computer Vision Components

- **OpenCV**: Image processing and obstacle detection
- **NumPy**: Numerical computations for vision analysis
- **PIL**: Image format conversion
- **HSV Color Space**: Robust obstacle detection

### Communication Architecture

- **WebSocket**: Real-time bidirectional communication
- **Flask API**: RESTful endpoints for robot control
- **JSON Protocol**: Structured message passing
- **Async/Await**: Non-blocking operation handling

### Navigation Algorithms

- **A\* Pathfinding**: Future enhancement possibility
- **Potential Field Method**: Current obstacle avoidance approach
- **State Machine**: Navigation behavior control
- **PID Control**: Future enhancement for smooth movement

## 📝 Code Structure

```
sim-1-master/
├── server.py                  # WebSocket & Flask server
├── index.html                 # 3D simulator (Three.js)
├── cv_autonomous_robot.py     # Main CV implementation
├── simple_robot.py            # Fallback simple version
├── test_simulator.py          # API testing utilities
└── README.md                  # This documentation
```

## 🏆 Success Criteria

✅ **Fully Autonomous**: No manual input after launch  
✅ **Computer Vision**: Uses camera image analysis  
✅ **Dynamic Goals**: Automatically targets all corners  
✅ **Collision Minimization**: Optimizes path efficiency  
✅ **Performance Tracking**: Measures and reports metrics

## 📞 Support

For issues or questions:

1. Check troubleshooting section above
2. Verify all dependencies are installed
3. Ensure simulator is properly connected
4. Review browser console for WebSocket errors

---

**Note**: This implementation fulfills Task 1 requirements for autonomous robot navigation with computer vision-based obstacle avoidance.
