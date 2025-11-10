"""
Default Configuration for Autonomous Vehicle System

This file contains the default configuration parameters for the autonomous rally car.
Copy this file to config.py and modify as needed for your specific setup.
"""

# Default configuration dictionary
DEFAULT_CONFIG = {
    # Camera Settings
    'frame_width': 650,
    'frame_height': 400,
    'camera_fps': 30,
    
    # System Settings  
    'enable_vehicle_control': True,    # Set to False for testing without hardware
    'enable_visualization': True,      # Show OpenCV windows
    'debug_mode': False,              # Enable debug output
    
    # Vehicle Control Settings
    'vesc_port': '/dev/ttyACM0',      # Serial port for VESC controller
    'max_speed': 0.2,                 # Maximum speed percentage (0.0-1.0)
    'steering_scale': 1.0,            # Steering scaling factor
    'steering_offset': 0.0,           # Steering offset calibration
    
    # Lane Detection Parameters
    'lane_detection': {
        'canny_low': 50,               # Canny edge detection low threshold
        'canny_high': 200,             # Canny edge detection high threshold
        'hough_threshold': 20,         # Hough transform threshold
        'hough_min_line_length': 20,   # Minimum line length
        'hough_max_line_gap': 2,       # Maximum line gap
        
        # Region of Interest (ROI) vertices
        'roi_vertices': [
            [0, 400], [0, 380], [160, 310], 
            [490, 310], [650, 380], [650, 400]
        ],
        
        # Blue lane color range (HSV)
        'blue_lower': [90, 50, 70],
        'blue_upper': [128, 255, 255],
        
        # Slope thresholds for steering decisions
        'slope_threshold_straight': 0.15,
        'slope_threshold_stop': 0.05,
    },
    
    # Traffic Light Detection Parameters
    'traffic_lights': {
        # Detection thresholds
        'red_threshold': 50,
        'green_threshold': 100, 
        'yellow_threshold': 50,
        
        # Crop region for traffic light detection [y1:y2, x1:x2]
        'crop_region': {
            'y_start': 120,
            'y_end': 280,
            'x_start': 150,
            'x_end': 500
        },
        
        # HSV color ranges
        'colors': {
            'red1': {'lower': [0, 100, 100], 'upper': [10, 255, 255]},
            'red2': {'lower': [160, 100, 100], 'upper': [180, 255, 255]},
            'green': {'lower': [40, 50, 50], 'upper': [90, 255, 255]},
            'yellow': {'lower': [15, 150, 150], 'upper': [35, 255, 255]}
        },
        
        # Circle detection parameters
        'circle_params': {
            'red': {'dp': 1, 'min_dist': 80, 'param1': 50, 'param2': 10, 'min_radius': 0, 'max_radius': 30},
            'green': {'dp': 1, 'min_dist': 60, 'param1': 50, 'param2': 10, 'min_radius': 0, 'max_radius': 30},
            'yellow': {'dp': 1, 'min_dist': 30, 'param1': 50, 'param2': 5, 'min_radius': 0, 'max_radius': 30}
        }
    },
    
    # Control Parameters
    'control': {
        'straight_speed': 0.15,        # Speed for straight driving
        'turn_speed': 0.15,            # Speed for turning
        'intersection_speed': 0.2,     # Speed through intersections
        
        # Steering angles
        'center_steering': 0.5,        # Center steering position
        'left_steering': 0.3,          # Left turn steering angle
        'right_steering': 0.7,         # Right turn steering angle
        
        # Stop parameters
        'gradual_stop_steps': 5,       # Number of deceleration steps
        'gradual_stop_delay': 0.1,     # Delay between deceleration steps
        
        # Intersection timing
        'intersection_clearance_frames': 150,  # Frames to clear intersection (~5s at 30fps)
    },
    
    # Performance Settings
    'performance': {
        'fps_display_interval': 1.0,   # FPS display update interval (seconds)
        'max_processing_time': 0.1,    # Maximum processing time per frame (seconds)
        'frame_skip_threshold': 3,     # Skip frames if processing is too slow
    }
}

def get_config():
    """
    Get the current configuration.
    
    This function first tries to load from config.py, 
    falling back to default configuration if not found.
    
    Returns:
        dict: Configuration dictionary
    """
    try:
        from .config import CONFIG
        # Merge user config with defaults
        config = DEFAULT_CONFIG.copy()
        config.update(CONFIG)
        return config
    except ImportError:
        print("User config not found, using default configuration")
        return DEFAULT_CONFIG.copy()

def save_config_template():
    """
    Save a template configuration file for user customization.
    """
    template_content = '''"""
User Configuration for Autonomous Vehicle System

Copy from default_config.py and modify as needed for your specific setup.
Only include settings you want to override from the defaults.
"""

# User configuration - modify as needed
CONFIG = {
    # Example: Enable/disable vehicle control for testing
    'enable_vehicle_control': False,  # Set to True when hardware is connected
    
    # Example: Adjust camera settings
    'frame_width': 650,
    'frame_height': 400,
    
    # Example: Customize VESC port
    'vesc_port': '/dev/ttyACM0',  # Change based on your system
    
    # Example: Tune lane detection for your track
    'lane_detection': {
        'canny_low': 50,
        'canny_high': 200,
        'blue_lower': [90, 50, 70],
        'blue_upper': [128, 255, 255],
    },
    
    # Example: Adjust control parameters
    'control': {
        'straight_speed': 0.15,
        'turn_speed': 0.12,
    }
    
    # Add more custom settings as needed...
}
'''
    
    with open('config.py', 'w') as f:
        f.write(template_content)
    
    print("Configuration template saved to config.py")
    print("Edit this file to customize your settings")

if __name__ == "__main__":
    # Generate config template when run directly
    save_config_template()