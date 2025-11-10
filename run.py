#!/usr/bin/env python3
"""
Quick Start Script for Autonomous Vehicle System

This script provides an easy way to launch the autonomous vehicle system
with different configurations and modes.
"""

import sys
import os
import argparse

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from main_controller import AutonomousVehicleController
from config.default_config import DEFAULT_CONFIG

def main():
    parser = argparse.ArgumentParser(description='Autonomous Vehicle System')
    parser.add_argument('--video', '-v', type=str, help='Video file path for testing')
    parser.add_argument('--no-control', action='store_true', help='Disable vehicle control (simulation mode)')
    parser.add_argument('--no-viz', action='store_true', help='Disable visualization')
    parser.add_argument('--debug', action='store_true', help='Enable debug mode')
    parser.add_argument('--config', '-c', type=str, help='Custom config file path')
    
    args = parser.parse_args()
    
    # Load configuration
    config = DEFAULT_CONFIG.copy()
    
    # Apply command line overrides
    if args.no_control:
        config['enable_vehicle_control'] = False
        print("Vehicle control disabled - running in simulation mode")
    
    if args.no_viz:
        config['enable_visualization'] = False
        print("Visualization disabled")
    
    if args.debug:
        config['debug_mode'] = True
        print("Debug mode enabled")
    
    # Load custom config if specified
    if args.config:
        try:
            exec(f"from {args.config} import CONFIG")
            config.update(CONFIG)
            print(f"Loaded custom config from {args.config}")
        except Exception as e:
            print(f"Failed to load config {args.config}: {e}")
            return 1
    
    # Initialize and run controller
    try:
        print("Initializing Autonomous Vehicle System...")
        print(f"Configuration: {config}")
        
        controller = AutonomousVehicleController(config)
        
        if args.video:
            print(f"Running with video file: {args.video}")
            controller.run(video_file=args.video)
        else:
            print("Running with live camera")
            controller.run()
            
    except KeyboardInterrupt:
        print("\nShutdown requested by user")
    except Exception as e:
        print(f"Error: {e}")
        return 1
    finally:
        print("System shutdown complete")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())