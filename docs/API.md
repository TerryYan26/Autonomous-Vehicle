# API Documentation

## Overview

This document provides detailed API documentation for the Autonomous Vehicle System modules.

## Core Modules

### `src.main_controller`

#### `AutonomousVehicleController`

Main system controller that coordinates all subsystems.

**Constructor:**
```python
def __init__(self, config: Dict)
```

**Methods:**

##### `initialize_camera(use_video_file: Optional[str] = None) -> bool`
Initialize camera system with optional video file for testing.

**Parameters:**
- `use_video_file` (Optional[str]): Path to video file, None for live camera

**Returns:**
- `bool`: True if successful

##### `process_frame(frame: np.ndarray) -> Tuple[str, np.ndarray]`
Process camera frame through vision pipeline.

**Parameters:**  
- `frame` (np.ndarray): Input camera frame

**Returns:**
- `Tuple[str, np.ndarray]`: (control_command, processed_frame)

##### `execute_command(command: str)`
Execute vehicle control command.

**Parameters:**
- `command` (str): Control command ('straight', 'turn_left', 'turn_right', 'stop', etc.)

##### `run(video_file: Optional[str] = None)`
Main execution loop for autonomous driving.

**Parameters:**
- `video_file` (Optional[str]): Video file for testing

---

### `src.vision.lane_detection`

#### `LaneDetector`

Computer vision module for lane detection and steering command generation.

**Constructor:**
```python
def __init__(self, frame_width=650, frame_height=400)
```

**Methods:**

##### `process_frame(frame: np.ndarray, visualize: bool = False) -> Tuple[str, np.ndarray]`
Process frame for lane detection.

**Returns:**
- Steering commands: 'straight', 'turn_left', 'turn_right', 'stop_line'

##### `find_canny_edges(img: np.ndarray) -> np.ndarray`
Apply Canny edge detection.

##### `region_of_interest(image: np.ndarray) -> np.ndarray`
Apply ROI mask for lane area.

##### `filter_blue_lanes(img: np.ndarray) -> Tuple[np.ndarray, np.ndarray]`
Filter for blue lane markings.

---

### `src.vision.traffic_light_detection`

#### `TrafficLightDetector`

Traffic light detection and classification system.

**Constructor:**
```python  
def __init__(self)
```

**Methods:**

##### `detect_traffic_lights(image: np.ndarray, visualize: bool = False) -> Tuple[str, np.ndarray, Dict]`
Detect and classify traffic lights.

**Returns:**
- Traffic commands: 'stop', 'go', 'caution', 'no_light'

##### `create_color_masks(hsv_image: np.ndarray) -> Dict[str, np.ndarray]`
Create HSV color masks for traffic lights.

##### `detect_circles(mask: np.ndarray, color: str) -> Optional[np.ndarray]`
Detect circular shapes using Hough Transform.

---

### `src.control.vehicle_control`

#### `VESC`

Low-level VESC motor controller interface.

**Constructor:**
```python
def __init__(self, serial_port, percent=0.2, has_sensor=False, 
             start_heartbeat=True, baudrate=115200, timeout=0.05, 
             steering_scale=1.0, steering_offset=0.0)
```

**Methods:**

##### `run(angle: float, throttle: float)`
Control steering and throttle.

**Parameters:**
- `angle` (float): Steering angle (-1.0 to 1.0, 0.5 is center)
- `throttle` (float): Throttle value (-1.0 to 1.0)

##### `stop()`
Emergency stop - set throttle to zero.

##### `calibrate_steering(center_value=0.5)`
Calibrate steering center position.

#### `VehicleController`

High-level vehicle control with safety features.

**Constructor:**
```python
def __init__(self, vesc_port='/dev/ttyACM0', max_speed=0.2)
```

**Methods:**

##### `go_straight(speed=0.15)`
Drive straight forward.

##### `turn_left(speed=0.15, steering_angle=0.3)`
Turn left while moving.

##### `turn_right(speed=0.15, steering_angle=0.7)`  
Turn right while moving.

##### `gradual_stop(steps=5, delay=0.1)`
Gradually reduce speed to zero.

---

### `src.core.camera_utils`

#### `OakDCamera`

Oak-D Lite camera interface.

**Constructor:**
```python
def __init__(self, frame_width=650, frame_height=400)
```

**Methods:**

##### `initialize_camera() -> bool`
Initialize camera pipeline.

##### `capture_frame() -> Optional[np.ndarray]`
Capture single frame.

##### `capture_stream() -> Generator[np.ndarray, None, None]`
Generate continuous frame stream.

##### `disconnect()`
Cleanup camera resources.

#### `VideoFileCamera`

Video file interface for testing.

**Constructor:**
```python
def __init__(self, video_path: str, frame_width=650, frame_height=400)
```

Same interface as `OakDCamera` but reads from video file.

#### `CameraUtils`

Static utility methods for image operations.

**Methods:**

##### `show_image(window_name: str, image: np.ndarray, wait_time: int = 0)`
Display image in window.

##### `save_image(image: np.ndarray, filename: str) -> bool`
Save image to file.

##### `resize_image(image: np.ndarray, width: int, height: int) -> np.ndarray`
Resize image to specified dimensions.

## Configuration

### Config Dictionary Structure

```python
config = {
    # Basic settings
    'frame_width': 650,
    'frame_height': 400,
    'enable_vehicle_control': True,
    'enable_visualization': True,
    'vesc_port': '/dev/ttyACM0',
    'max_speed': 0.2,
    
    # Lane detection
    'lane_detection': {
        'canny_low': 50,
        'canny_high': 200,
        'hough_threshold': 20,
        'roi_vertices': [...],
        'blue_lower': [90, 50, 70],
        'blue_upper': [128, 255, 255]
    },
    
    # Traffic lights
    'traffic_lights': {
        'red_threshold': 50,
        'green_threshold': 100,
        'yellow_threshold': 50,
        'colors': {...},
        'circle_params': {...}
    },
    
    # Control parameters
    'control': {
        'straight_speed': 0.15,
        'turn_speed': 0.15,
        'center_steering': 0.5,
        'left_steering': 0.3,
        'right_steering': 0.7
    }
}
```

## Error Handling

All modules include comprehensive error handling:

- **Camera Errors**: Graceful handling of disconnections and initialization failures
- **VESC Errors**: Serial communication error recovery and emergency stops
- **Vision Errors**: Fallback behaviors when detection fails
- **System Errors**: Automatic shutdown and resource cleanup

## Example Usage

### Basic Autonomous Driving

```python
from src.main_controller import AutonomousVehicleController
from config.default_config import DEFAULT_CONFIG

# Initialize controller
controller = AutonomousVehicleController(DEFAULT_CONFIG)

# Run autonomous driving
controller.run()
```

### Custom Configuration

```python
# Custom config
custom_config = DEFAULT_CONFIG.copy()
custom_config.update({
    'enable_vehicle_control': False,  # Testing mode
    'max_speed': 0.1,                # Slower speed
    'enable_visualization': True     # Show windows
})

controller = AutonomousVehicleController(custom_config)
controller.run(video_file="test_video.mp4")
```

### Individual Module Usage

```python
from src.vision.lane_detection import LaneDetector
from src.core.camera_utils import VideoFileCamera
import cv2

# Initialize components
detector = LaneDetector()
camera = VideoFileCamera("test.mp4")
camera.initialize_camera()

# Process frames
for frame in camera.capture_stream():
    command, processed = detector.process_frame(frame, visualize=True)
    print(f"Steering command: {command}")
    cv2.imshow("Lane Detection", processed)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break
```