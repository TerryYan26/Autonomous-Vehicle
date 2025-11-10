# Autonomous Rally Car 🏎️

An advanced autonomous driving system for a 1/8-scale rally car using computer vision, machine learning, and embedded control systems. This project implements lane detection, traffic light recognition, and vehicle control for autonomous navigation.

## 📋 Table of Contents

- [Overview](#overview)
- [Hardware Requirements](#hardware-requirements)
- [Software Dependencies](#software-dependencies)
- [Installation](#installation)
- [Project Structure](#project-structure)
- [Usage](#usage)
- [Features](#features)
- [API Documentation](#api-documentation)
- [Configuration](#configuration)
- [Testing](#testing)
- [Contributing](#contributing)
- [Troubleshooting](#troubleshooting)
- [License](#license)

## 🎯 Overview

This autonomous rally car project combines cutting-edge computer vision algorithms with real-time vehicle control to create a fully autonomous driving system. The car can:

- **Navigate lanes** using computer vision and edge detection
- **Detect and respond to traffic lights** (red, yellow, green)
- **Stop at stop lines** and wait for traffic signals
- **Control steering and throttle** through VESC motor controller
- **Process real-time camera feed** from Oak-D Lite depth camera

### System Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Oak-D Camera  │───▶│  Vision Pipeline │───▶│ Vehicle Control │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                │                        │
                                ▼                        ▼
                       ┌──────────────────┐    ┌─────────────────┐
                       │ Lane Detection   │    │ VESC Controller │
                       │ Traffic Lights   │    │ Motor & Servo   │
                       └──────────────────┘    └─────────────────┘
```

## 🔧 Hardware Requirements

### Core Components

| Component | Model/Specification | Purpose |
|-----------|-------------------|---------|
| **Vehicle Platform** | 1/8 Scale Rally Car | Base vehicle chassis |
| **Main Computer** | NVIDIA Jetson Nano | Edge computing and control |
| **Camera** | Oak-D Lite | Depth and RGB vision |
| **Motor Controller** | VESC (Vedder Electronic Speed Controller) | Motor and servo control |
| **Lidar** | RP Lidar A1/A2 | Obstacle detection and mapping |
| **Power Supply** | LiPo Battery (3S-4S) | Vehicle power |

### Recommended Specifications

- **Processing**: ARM Cortex-A57 quad-core (Jetson Nano) or better
- **Memory**: 4GB RAM minimum
- **Storage**: 32GB+ microSD card (Class 10 or better)
- **Connectivity**: USB 3.0, GPIO, I2C, Serial

## 🛠️ Software Dependencies

### Core Libraries

```bash
# Computer Vision
opencv-python>=4.5.0
numpy>=1.19.0

# Camera Interface  
depthai>=2.15.0

# Motor Control
pyvesc>=0.1.0

# System Libraries
pyserial>=3.5
time
sys
os
```

### Development Tools

```bash
# Testing and Development
pytest>=6.0.0
black>=21.0.0
flake8>=3.8.0
```

## 📦 Installation

### 1. Clone Repository

```bash
git clone https://github.com/yourusername/Autonomous-Vehicle.git
cd Autonomous-Vehicle
```

### 2. Install Dependencies

```bash
# Install Python dependencies
pip install -r requirements.txt

# Install PyVESC for motor control
pip install git+https://github.com/LiamBindle/PyVESC.git@master

# Install DepthAI for Oak-D camera
python3 -m pip install depthai
```

### 3. Hardware Setup

1. **Connect VESC Controller**
   ```bash
   # Give permission to serial port (Linux/Jetson)
   sudo chmod a+rw /dev/ttyACM0
   ```

2. **Connect Oak-D Camera**
   - USB 3.0 connection for optimal performance
   - Ensure proper mounting and calibration

3. **Power Configuration**
   - Connect LiPo battery to VESC
   - Ensure proper voltage levels (11.1V - 14.8V)

### 4. Configuration

```bash
# Copy default configuration
cp config/default_config.py config/config.py

# Edit configuration for your setup
nano config/config.py
```

## 📁 Project Structure

```
Autonomous-Vehicle/
│
├── src/                          # Source code
│   ├── core/                     # Core utilities
│   │   ├── __init__.py
│   │   └── camera_utils.py       # Camera interface and utilities
│   │
│   ├── vision/                   # Computer vision modules
│   │   ├── __init__.py
│   │   ├── lane_detection.py     # Lane detection algorithms
│   │   └── traffic_light_detection.py # Traffic light recognition
│   │
│   ├── control/                  # Vehicle control
│   │   ├── __init__.py
│   │   └── vehicle_control.py    # VESC motor control
│   │
│   ├── __init__.py
│   └── main_controller.py        # Main system controller
│
├── demos/                        # Demonstration scripts
│   ├── demo_stop_detection.py    # Stop line detection demo
│   └── demo_traffic_light.py     # Traffic light demo
│
├── tests/                        # Test suite
│   ├── test_lane_detection.py    # Lane detection tests
│   └── test_vehicle_control.py   # Vehicle control tests
│
├── config/                       # Configuration files
│   ├── default_config.py         # Default settings
│   └── config.py                 # User configuration
│
├── docs/                         # Documentation
│   ├── API.md                    # API documentation
│   └── SETUP.md                  # Detailed setup guide
│
├── requirements.txt              # Python dependencies
├── setup.py                     # Package setup
└── README.md                    # This file
```

## 🚀 Usage

### Basic Usage

#### 1. Run Full Autonomous System

```bash
# Run with live camera
cd src
python main_controller.py

# Run with test video
python main_controller.py ../test_videos/track_video.mp4
```

#### 2. Run Individual Demos

```bash
# Lane detection demo
python demos/demo_stop_detection.py

# Traffic light detection demo  
python demos/demo_traffic_light.py
```

### Advanced Usage

#### Custom Configuration

```python
# config/config.py
config = {
    'frame_width': 650,
    'frame_height': 400,
    'enable_vehicle_control': True,
    'enable_visualization': True,
    'vesc_port': '/dev/ttyACM0',
    'max_speed': 0.2,
    'lane_detection': {
        'canny_low': 50,
        'canny_high': 200,
        'hough_threshold': 20
    },
    'traffic_lights': {
        'red_threshold': 50,
        'green_threshold': 100,
        'yellow_threshold': 50
    }
}
```

#### Programming Interface

```python
from src.main_controller import AutonomousVehicleController

# Initialize with custom config
controller = AutonomousVehicleController(config)

# Run autonomous mode
controller.run()

# Or run with video file for testing
controller.run(video_file="test.mp4")
```

## ✨ Features

### 🛣️ Lane Detection

- **Edge Detection**: Canny edge detection for lane boundary identification
- **ROI Filtering**: Region of interest masking for focused processing
- **Line Detection**: Hough Transform for line detection and averaging
- **Steering Commands**: Real-time steering angle calculation

**Technical Details:**
- HSV color filtering for blue lane markings
- Polynomial fitting for smooth lane line estimation
- Slope analysis for turning direction determination

### 🚦 Traffic Light Detection

- **Color Classification**: HSV-based color segmentation
- **Circle Detection**: Hough Circle Transform for traffic light detection
- **Multi-Color Support**: Red, yellow, and green light recognition
- **Validation**: Pixel intensity validation for robust detection

**Detection Pipeline:**
1. Convert to HSV color space
2. Create color masks for each traffic light color
3. Apply Hough Circle Transform
4. Validate detections using pixel analysis
5. Generate control commands

### 🎮 Vehicle Control

- **VESC Integration**: Direct motor controller interface
- **Servo Control**: Precise steering angle control  
- **Speed Management**: Adaptive speed control based on conditions
- **Safety Features**: Emergency stop and gradual deceleration

**Control Commands:**
- `go_straight(speed)` - Drive forward
- `turn_left(speed, angle)` - Turn left while moving
- `turn_right(speed, angle)` - Turn right while moving
- `gradual_stop()` - Smooth deceleration
- `emergency_stop()` - Immediate stop

### 📹 Camera System

- **Oak-D Integration**: Depth and RGB camera support
- **Real-time Processing**: 30+ FPS processing capability
- **Video Fallback**: Support for video file testing
- **Frame Management**: Automatic resizing and format conversion

## 📚 API Documentation

### Core Classes

#### `AutonomousVehicleController`

Main controller class that coordinates all subsystems.

```python
class AutonomousVehicleController:
    def __init__(self, config: Dict)
    def initialize_camera(self, use_video_file: Optional[str] = None) -> bool
    def process_frame(self, frame: np.ndarray) -> Tuple[str, np.ndarray]
    def execute_command(self, command: str)
    def run(self, video_file: Optional[str] = None)
    def emergency_stop()
    def shutdown()
```

#### `LaneDetector`

Computer vision module for lane detection.

```python
class LaneDetector:
    def __init__(self, frame_width=650, frame_height=400)
    def process_frame(self, frame: np.ndarray, visualize: bool = False) -> Tuple[str, np.ndarray]
    def find_canny_edges(self, img: np.ndarray) -> np.ndarray
    def region_of_interest(self, image: np.ndarray) -> np.ndarray
    def compute_average_lines(self, img: np.ndarray, lines: np.ndarray) -> Tuple[List, str]
```

#### `TrafficLightDetector`

Traffic light detection and classification.

```python
class TrafficLightDetector:
    def __init__(self)
    def detect_traffic_lights(self, image: np.ndarray, visualize: bool = False) -> Tuple[str, np.ndarray, Dict]
    def create_color_masks(self, hsv_image: np.ndarray) -> Dict[str, np.ndarray]
    def detect_circles(self, mask: np.ndarray, color: str) -> Optional[np.ndarray]
```

#### `VehicleController`

High-level vehicle control interface.

```python
class VehicleController:
    def __init__(self, vesc_port='/dev/ttyACM0', max_speed=0.2)
    def start()
    def stop()
    def go_straight(self, speed=0.15)
    def turn_left(self, speed=0.15, steering_angle=0.3)
    def turn_right(self, speed=0.15, steering_angle=0.7)
    def gradual_stop(self, steps=5, delay=0.1)
```

## ⚙️ Configuration

### Basic Settings

```python
# Frame processing
'frame_width': 650          # Camera frame width
'frame_height': 400         # Camera frame height
'enable_visualization': True # Show processing windows

# Vehicle control
'enable_vehicle_control': True # Enable motor control
'vesc_port': '/dev/ttyACM0'   # VESC serial port
'max_speed': 0.2              # Maximum speed (0.0-1.0)

# Vision processing
'canny_low': 50              # Canny edge detection low threshold
'canny_high': 200            # Canny edge detection high threshold
'hough_threshold': 20        # Hough transform threshold
```

### Advanced Settings

```python
# Lane detection fine-tuning
'lane_detection': {
    'roi_vertices': [[0, 400], [0, 380], [160, 310], [490, 310], [650, 380], [650, 400]],
    'blue_lower': [90, 50, 70],
    'blue_upper': [128, 255, 255],
    'slope_threshold': 0.15
}

# Traffic light detection
'traffic_lights': {
    'red_lower1': [0, 100, 100],
    'red_upper1': [10, 255, 255],
    'red_lower2': [160, 100, 100], 
    'red_upper2': [180, 255, 255],
    'green_lower': [40, 50, 50],
    'green_upper': [90, 255, 255]
}
```

## 🧪 Testing

### Unit Tests

```bash
# Run all tests
python -m pytest tests/

# Run specific test file
python -m pytest tests/test_lane_detection.py

# Run with coverage
python -m pytest --cov=src tests/
```

### Integration Tests

```bash
# Test lane detection with video
cd tests
python test_lane_detection.py

# Test vehicle control (simulation mode)
python test_vehicle_control.py
```

### Manual Testing

```bash
# Test camera connection
python -c "from src.core.camera_utils import OakDCamera; cam = OakDCamera(); print(cam.initialize_camera())"

# Test VESC connection  
python -c "from src.control.vehicle_control import VESC; vesc = VESC('/dev/ttyACM0'); print('VESC connected')"
```

## 🤝 Contributing

### Development Setup

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Install development dependencies: `pip install -r requirements-dev.txt`
4. Make changes and add tests
5. Run tests: `pytest`
6. Format code: `black src/`
7. Check linting: `flake8 src/`
8. Commit changes: `git commit -am 'Add feature'`
9. Push to branch: `git push origin feature-name`
10. Submit Pull Request

### Code Standards

- Follow PEP 8 style guidelines
- Add docstrings to all functions and classes
- Include type hints where appropriate
- Write unit tests for new functionality
- Update documentation for API changes

## 🔧 Troubleshooting

### Common Issues

#### Camera Connection Issues

```bash
# Check USB connection
lsusb | grep -i oak

# Test camera initialization
python -c "import depthai as dai; print(dai.Device().getConnectedCameras())"
```

#### VESC Connection Issues

```bash
# Check serial port permissions
ls -la /dev/ttyACM*

# Fix permissions
sudo chmod a+rw /dev/ttyACM0

# Test VESC communication
python -c "import pyvesc; print('PyVESC installed correctly')"
```

#### Performance Issues

- **Low FPS**: Reduce frame resolution or disable visualization
- **High CPU Usage**: Optimize ROI settings or reduce processing frequency
- **Memory Issues**: Increase swap space or reduce batch processing

#### Lane Detection Issues

- **Poor Lane Detection**: Adjust HSV color ranges for your track
- **False Positives**: Modify ROI mask or Canny thresholds
- **Steering Oscillation**: Tune slope thresholds and steering gains

### Debug Mode

```bash
# Run with debug output
PYTHONPATH=src python -m main_controller --debug

# Enable OpenCV debug windows
python main_controller.py --visualize --debug
```



## 🔗 Quick Links

- **Documentation**: [docs/](docs/)
- **API Reference**: [docs/API.md](docs/API.md)
- **Setup Guide**: [docs/SETUP.md](docs/SETUP.md)
- **Contributing**: [CONTRIBUTING.md](CONTRIBUTING.md)
- **Changelog**: [CHANGELOG.md](CHANGELOG.md)

---