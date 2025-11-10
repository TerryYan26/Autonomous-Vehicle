"""
Camera Utilities Module for Autonomous Rally Car

This module provides camera interface and utilities for the Oak-D Lite Camera
used in the autonomous vehicle system.

Author: Autonomous Vehicle Team
"""

import cv2
import numpy as np
import time
from typing import Optional, Tuple, Generator


class OakDCamera:
    """
    Oak-D Lite Camera interface for the autonomous vehicle.
    
    This class provides a unified interface for capturing frames from the
    Oak-D Lite depth camera used in the autonomous rally car project.
    """
    
    def __init__(self, frame_width: int = 650, frame_height: int = 400):
        """
        Initialize Oak-D Camera interface.
        
        Args:
            frame_width (int): Desired frame width in pixels
            frame_height (int): Desired frame height in pixels
        """
        try:
            import depthai as dai
            self.dai = dai
        except ImportError:
            print("Error: DepthAI library not found. Please install with:")
            print("pip install depthai")
            raise
        
        self.frame_width = frame_width
        self.frame_height = frame_height
        self.pipeline = None
        self.device = None
        self.queue = None
        self.is_connected = False
        
    def initialize_camera(self) -> bool:
        """
        Initialize camera pipeline and connect to device.
        
        Returns:
            bool: True if initialization successful, False otherwise
        """
        try:
            # Create pipeline
            self.pipeline = self.dai.Pipeline()
            
            # Define camera node
            cam_rgb = self.pipeline.create(self.dai.node.ColorCamera)
            xout_rgb = self.pipeline.create(self.dai.node.XLinkOut)
            xout_rgb.setStreamName("rgb")
            
            # Camera properties
            cam_rgb.setPreviewSize(self.frame_width, self.frame_height)
            cam_rgb.setInterleaved(False)
            cam_rgb.setColorOrder(self.dai.ColorCameraProperties.ColorOrder.RGB)
            
            # Link camera to output
            cam_rgb.preview.link(xout_rgb.input)
            
            # Connect to device
            self.device = self.dai.Device(self.pipeline)
            
            print(f'Connected cameras: {self.device.getConnectedCameras()}')
            print(f'USB speed: {self.device.getUsbSpeed().name}')
            
            if self.device.getBootloaderVersion() is not None:
                print(f'Bootloader version: {self.device.getBootloaderVersion()}')
            
            # Create output queue
            self.queue = self.device.getOutputQueue(name="rgb", maxSize=4, blocking=False)
            self.is_connected = True
            
            return True
            
        except Exception as e:
            print(f"Camera initialization error: {e}")
            self.is_connected = False
            return False
    
    def capture_frame(self) -> Optional[np.ndarray]:
        """
        Capture a single frame from the camera.
        
        Returns:
            Optional[np.ndarray]: Camera frame as BGR image, None if capture fails
        """
        if not self.is_connected or self.queue is None:
            return None
        
        try:
            # Get frame from queue
            in_rgb = self.queue.get()  # Non-blocking call
            
            if in_rgb is None:
                return None
            
            # Convert to OpenCV format
            frame = in_rgb.getCvFrame()
            
            # Convert RGB to BGR for OpenCV compatibility
            if frame is not None:
                frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
            
            return frame
            
        except Exception as e:
            print(f"Frame capture error: {e}")
            return None
    
    def capture_stream(self) -> Generator[np.ndarray, None, None]:
        """
        Generate continuous stream of camera frames.
        
        Yields:
            np.ndarray: Camera frames as BGR images
        """
        if not self.is_connected:
            if not self.initialize_camera():
                return
        
        try:
            while self.is_connected:
                frame = self.capture_frame()
                if frame is not None:
                    yield frame
                else:
                    time.sleep(0.001)  # Small delay if no frame available
                    
        except KeyboardInterrupt:
            print("Camera stream stopped by user")
        except Exception as e:
            print(f"Camera stream error: {e}")
        finally:
            self.disconnect()
    
    def disconnect(self):
        """Disconnect from camera and cleanup resources."""
        try:
            if self.device is not None:
                self.device.close()
            self.is_connected = False
            self.queue = None
            print("Camera disconnected successfully")
            
        except Exception as e:
            print(f"Camera disconnect error: {e}")
    
    def get_camera_info(self) -> dict:
        """
        Get camera information and status.
        
        Returns:
            dict: Camera information including connection status and settings
        """
        info = {
            'connected': self.is_connected,
            'frame_width': self.frame_width,
            'frame_height': self.frame_height,
            'device_info': None
        }
        
        if self.device is not None:
            try:
                info['device_info'] = {
                    'connected_cameras': self.device.getConnectedCameras(),
                    'usb_speed': self.device.getUsbSpeed().name,
                    'bootloader_version': self.device.getBootloaderVersion()
                }
            except Exception as e:
                info['device_error'] = str(e)
        
        return info


class VideoFileCamera:
    """
    Video file camera interface for testing and development.
    
    This class provides the same interface as OakDCamera but reads from
    video files instead of live camera feed.
    """
    
    def __init__(self, video_path: str, frame_width: int = 650, frame_height: int = 400):
        """
        Initialize video file camera.
        
        Args:
            video_path (str): Path to video file
            frame_width (int): Desired frame width in pixels
            frame_height (int): Desired frame height in pixels
        """
        self.video_path = video_path
        self.frame_width = frame_width
        self.frame_height = frame_height
        self.cap = None
        self.is_connected = False
        
    def initialize_camera(self) -> bool:
        """
        Initialize video file capture.
        
        Returns:
            bool: True if initialization successful, False otherwise
        """
        try:
            self.cap = cv2.VideoCapture(self.video_path)
            
            if not self.cap.isOpened():
                print(f"Error opening video file: {self.video_path}")
                return False
            
            self.is_connected = True
            print(f"Video file opened successfully: {self.video_path}")
            return True
            
        except Exception as e:
            print(f"Video file initialization error: {e}")
            return False
    
    def capture_frame(self) -> Optional[np.ndarray]:
        """
        Capture next frame from video file.
        
        Returns:
            Optional[np.ndarray]: Video frame as BGR image, None if end of video
        """
        if not self.is_connected or self.cap is None:
            return None
        
        ret, frame = self.cap.read()
        
        if not ret:
            # End of video, loop back to beginning
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            ret, frame = self.cap.read()
        
        if ret and frame is not None:
            # Resize frame to desired dimensions
            frame = cv2.resize(frame, (self.frame_width, self.frame_height))
            return frame
        
        return None
    
    def capture_stream(self) -> Generator[np.ndarray, None, None]:
        """
        Generate continuous stream of video frames.
        
        Yields:
            np.ndarray: Video frames as BGR images
        """
        if not self.is_connected:
            if not self.initialize_camera():
                return
        
        try:
            while self.is_connected:
                frame = self.capture_frame()
                if frame is not None:
                    yield frame
                    time.sleep(0.033)  # ~30 FPS
                else:
                    break
                    
        except KeyboardInterrupt:
            print("Video stream stopped by user")
        except Exception as e:
            print(f"Video stream error: {e}")
        finally:
            self.disconnect()
    
    def disconnect(self):
        """Release video capture resources."""
        if self.cap is not None:
            self.cap.release()
        self.is_connected = False
        print("Video file closed")


class CameraUtils:
    """Utility functions for camera operations and image processing."""
    
    @staticmethod
    def show_image(window_name: str, image: np.ndarray, wait_time: int = 0):
        """
        Display image in window.
        
        Args:
            window_name (str): Window name
            image (np.ndarray): Image to display
            wait_time (int): Wait time in milliseconds (0 = wait for key)
        """
        cv2.imshow(window_name, image)
        cv2.waitKey(wait_time)
        
        if wait_time == 0:
            cv2.destroyAllWindows()
    
    @staticmethod
    def show_video_frame(window_name: str, image: np.ndarray):
        """
        Display image frame for video streaming.
        
        Args:
            window_name (str): Window name
            image (np.ndarray): Image to display
        """
        cv2.imshow(window_name, image)
        cv2.waitKey(1)
    
    @staticmethod
    def save_image(image: np.ndarray, filename: str) -> bool:
        """
        Save image to file.
        
        Args:
            image (np.ndarray): Image to save
            filename (str): Output filename with path
            
        Returns:
            bool: True if save successful, False otherwise
        """
        try:
            cv2.imwrite(filename, image)
            return True
        except Exception as e:
            print(f"Error saving image: {e}")
            return False
    
    @staticmethod
    def resize_image(image: np.ndarray, width: int, height: int) -> np.ndarray:
        """
        Resize image to specified dimensions.
        
        Args:
            image (np.ndarray): Input image
            width (int): Target width
            height (int): Target height
            
        Returns:
            np.ndarray: Resized image
        """
        return cv2.resize(image, (width, height))
    
    @staticmethod
    def crop_image(image: np.ndarray, x: int, y: int, width: int, height: int) -> np.ndarray:
        """
        Crop image to specified region.
        
        Args:
            image (np.ndarray): Input image
            x (int): Starting x coordinate
            y (int): Starting y coordinate  
            width (int): Crop width
            height (int): Crop height
            
        Returns:
            np.ndarray: Cropped image
        """
        return image[y:y+height, x:x+width]