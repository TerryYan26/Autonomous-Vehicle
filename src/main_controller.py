"""
Main Controller for Autonomous Rally Car

This module integrates all subsystems (lane detection, traffic light detection,
vehicle control) to provide autonomous driving functionality.

Author: Autonomous Vehicle Team
"""

import sys
import os
import time
import cv2
import numpy as np
from typing import Optional, Dict, Tuple

# Add src directory to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from core.camera_utils import OakDCamera, VideoFileCamera, CameraUtils
from vision.lane_detection import LaneDetector
from vision.traffic_light_detection import TrafficLightDetector
from control.vehicle_control import VehicleController


class AutonomousVehicleController:
    """
    Main controller for the autonomous rally car system.
    
    This class coordinates all subsystems including camera input, computer vision
    processing, and vehicle control to achieve autonomous driving behavior.
    """
    
    def __init__(self, config: Dict):
        """
        Initialize the autonomous vehicle controller.
        
        Args:
            config (Dict): Configuration parameters for the system
        """
        self.config = config
        
        # Initialize subsystems
        self.camera = None
        self.lane_detector = LaneDetector(
            frame_width=config.get('frame_width', 650),
            frame_height=config.get('frame_height', 400)
        )
        self.traffic_detector = TrafficLightDetector()
        
        # Initialize vehicle controller if hardware is available
        self.vehicle_controller = None
        if config.get('enable_vehicle_control', False):
            try:
                self.vehicle_controller = VehicleController(
                    vesc_port=config.get('vesc_port', '/dev/ttyACM0'),
                    max_speed=config.get('max_speed', 0.2)
                )
                print("Vehicle controller initialized successfully")
            except Exception as e:
                print(f"Vehicle controller initialization failed: {e}")
                print("Running in simulation mode")
        
        # System state
        self.running = False
        self.current_mode = "lane_following"  # "lane_following", "traffic_stop", "intersection"
        self.frame_count = 0
        self.visualization_enabled = config.get('enable_visualization', True)
        
        # Performance tracking
        self.fps_counter = 0
        self.fps_start_time = time.time()
        
    def initialize_camera(self, use_video_file: Optional[str] = None) -> bool:
        """
        Initialize camera system.
        
        Args:
            use_video_file (Optional[str]): Path to video file for testing, None for live camera
            
        Returns:
            bool: True if camera initialization successful
        """
        try:
            if use_video_file:
                self.camera = VideoFileCamera(
                    video_path=use_video_file,
                    frame_width=self.config.get('frame_width', 650),
                    frame_height=self.config.get('frame_height', 400)
                )
            else:
                self.camera = OakDCamera(
                    frame_width=self.config.get('frame_width', 650),
                    frame_height=self.config.get('frame_height', 400)
                )
            
            return self.camera.initialize_camera()
            
        except Exception as e:
            print(f"Camera initialization error: {e}")
            return False
    
    def process_frame(self, frame: np.ndarray) -> Tuple[str, np.ndarray]:
        """
        Process a single camera frame through the vision pipeline.
        
        Args:
            frame (np.ndarray): Input camera frame
            
        Returns:
            Tuple[str, np.ndarray]: Control command and processed frame
        """
        processed_frame = frame.copy()
        
        if self.current_mode == "lane_following":
            # Lane detection for normal driving
            steering_command, lane_frame = self.lane_detector.process_frame(
                frame, visualize=self.visualization_enabled
            )
            
            if self.visualization_enabled:
                processed_frame = lane_frame
            
            # Check for stop line detection
            if steering_command == "stop_line":
                self.current_mode = "traffic_stop"
                self.traffic_detector.set_pending_response(True)
                return "stop", processed_frame
            
            return steering_command, processed_frame
            
        elif self.current_mode == "traffic_stop":
            # Traffic light detection at intersection
            traffic_region = self.traffic_detector.crop_traffic_region(frame)
            traffic_command, traffic_frame, detection_info = self.traffic_detector.detect_traffic_lights(
                traffic_region, visualize=self.visualization_enabled
            )
            
            if self.visualization_enabled:
                # Overlay traffic detection on full frame
                processed_frame[120:280, 150:500, :] = traffic_frame
            
            # Handle traffic light states
            if traffic_command == "go":
                self.current_mode = "intersection"
                self.traffic_detector.set_pending_response(False)
                self.traffic_detector.set_resume_traffic(True)
                return "proceed", processed_frame
            elif traffic_command in ["stop", "caution"]:
                return "wait", processed_frame
            
        elif self.current_mode == "intersection":
            # Resume normal lane following after intersection
            steering_command, lane_frame = self.lane_detector.process_frame(
                frame, visualize=self.visualization_enabled
            )
            
            if self.visualization_enabled:
                processed_frame = lane_frame
            
            # Check if we've cleared the intersection (simple timer-based for now)
            if self.frame_count > 150:  # ~5 seconds at 30 FPS
                self.current_mode = "lane_following"
                self.traffic_detector.reset_state()
                self.lane_detector.reset_stop_line_detection()
                self.frame_count = 0
            
            return steering_command, processed_frame
        
        return "stop", processed_frame
    
    def execute_command(self, command: str):
        """
        Execute vehicle control command.
        
        Args:
            command (str): Control command to execute
        """
        if self.vehicle_controller is None:
            # Simulation mode - just print commands
            print(f"[SIM] Command: {command}")
            return
        
        try:
            if command == "straight":
                self.vehicle_controller.go_straight(speed=0.15)
            elif command == "turn_left":
                self.vehicle_controller.turn_left(speed=0.15, steering_angle=0.3)
            elif command == "turn_right":
                self.vehicle_controller.turn_right(speed=0.15, steering_angle=0.7)
            elif command == "stop":
                self.vehicle_controller.gradual_stop()
            elif command == "wait":
                self.vehicle_controller.vesc.stop()
            elif command == "proceed":
                self.vehicle_controller.go_straight(speed=0.2)
            else:
                print(f"Unknown command: {command}")
                
        except Exception as e:
            print(f"Command execution error: {e}")
            # Emergency stop on error
            if self.vehicle_controller:
                self.vehicle_controller.stop()
    
    def update_fps(self):
        """Update FPS counter for performance monitoring."""
        self.fps_counter += 1
        current_time = time.time()
        
        if current_time - self.fps_start_time >= 1.0:
            fps = self.fps_counter / (current_time - self.fps_start_time)
            print(f"FPS: {fps:.1f} | Mode: {self.current_mode} | Frame: {self.frame_count}")
            self.fps_counter = 0
            self.fps_start_time = current_time
    
    def run(self, video_file: Optional[str] = None):
        """
        Main execution loop for autonomous driving.
        
        Args:
            video_file (Optional[str]): Path to video file for testing, None for live camera
        """
        print("Initializing Autonomous Vehicle Controller...")
        
        # Initialize camera
        if not self.initialize_camera(video_file):
            print("Failed to initialize camera. Exiting.")
            return
        
        # Start vehicle controller
        if self.vehicle_controller:
            self.vehicle_controller.start()
        
        print("Starting autonomous driving...")
        self.running = True
        
        try:
            for frame in self.camera.capture_stream():
                if not self.running:
                    break
                
                # Process frame
                command, processed_frame = self.process_frame(frame)
                
                # Execute command
                self.execute_command(command)
                
                # Display visualization
                if self.visualization_enabled:
                    # Add status information to frame
                    self.add_status_overlay(processed_frame, command)
                    CameraUtils.show_video_frame("Autonomous Vehicle", processed_frame)
                
                # Update counters
                self.frame_count += 1
                self.update_fps()
                
                # Check for exit condition
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q') or key == 27:  # 'q' or ESC
                    break
                elif key == ord(' '):  # Space bar - emergency stop
                    self.emergency_stop()
                    break
                    
        except KeyboardInterrupt:
            print("Stopped by user")
        except Exception as e:
            print(f"Runtime error: {e}")
        finally:
            self.shutdown()
    
    def add_status_overlay(self, frame: np.ndarray, command: str):
        """
        Add status information overlay to frame.
        
        Args:
            frame (np.ndarray): Frame to add overlay to
            command (str): Current command being executed
        """
        font = cv2.FONT_HERSHEY_SIMPLEX
        
        # Status text
        status_lines = [
            f"Mode: {self.current_mode}",
            f"Command: {command}",
            f"Frame: {self.frame_count}",
            "Press 'q' to quit, SPACE for emergency stop"
        ]
        
        # Draw background rectangle
        overlay_height = len(status_lines) * 25 + 20
        cv2.rectangle(frame, (10, 10), (350, overlay_height), (0, 0, 0), -1)
        cv2.rectangle(frame, (10, 10), (350, overlay_height), (255, 255, 255), 2)
        
        # Draw text
        for i, line in enumerate(status_lines):
            y_pos = 30 + i * 25
            cv2.putText(frame, line, (20, y_pos), font, 0.6, (255, 255, 255), 1, cv2.LINE_AA)
    
    def emergency_stop(self):
        """Execute emergency stop procedure."""
        print("EMERGENCY STOP ACTIVATED!")
        self.running = False
        
        if self.vehicle_controller:
            self.vehicle_controller.stop()
    
    def shutdown(self):
        """Cleanup and shutdown all systems."""
        print("Shutting down...")
        
        self.running = False
        
        if self.vehicle_controller:
            self.vehicle_controller.stop()
        
        if self.camera:
            self.camera.disconnect()
        
        cv2.destroyAllWindows()
        print("Shutdown complete")


def main():
    """Main entry point for the autonomous vehicle system."""
    
    # Default configuration
    config = {
        'frame_width': 650,
        'frame_height': 400,
        'enable_vehicle_control': True,  # Set to False for testing without hardware
        'enable_visualization': True,
        'vesc_port': '/dev/ttyACM0',
        'max_speed': 0.2
    }
    
    # Create and run controller
    controller = AutonomousVehicleController(config)
    
    # Check command line arguments for video file
    video_file = None
    if len(sys.argv) > 1:
        video_file = sys.argv[1]
        print(f"Using video file: {video_file}")
        config['enable_vehicle_control'] = False  # Disable vehicle control for video testing
    
    try:
        controller.run(video_file)
    except Exception as e:
        print(f"Fatal error: {e}")
    finally:
        controller.shutdown()


if __name__ == "__main__":
    main()