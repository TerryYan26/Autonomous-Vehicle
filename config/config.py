"""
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