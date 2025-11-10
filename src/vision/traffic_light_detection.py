"""
Traffic Light Detection Module for Autonomous Rally Car

This module implements computer vision algorithms for detecting and classifying
traffic lights (red, yellow, green) to control vehicle behavior at intersections.

Author: Autonomous Vehicle Team
"""

import cv2
import numpy as np
from typing import Tuple, List, Optional, Dict


class TrafficLightDetector:
    """
    Traffic light detection system using HSV color filtering and Hough Circle detection.
    
    This class processes camera frames to detect and classify traffic lights,
    providing appropriate vehicle control commands.
    """
    
    def __init__(self):
        """Initialize traffic light detector with color ranges and detection parameters."""
        
        # HSV color ranges for traffic lights
        self.color_ranges = {
            'red1': {'lower': np.array([0, 100, 100]), 'upper': np.array([10, 255, 255])},
            'red2': {'lower': np.array([160, 100, 100]), 'upper': np.array([180, 255, 255])},
            'green': {'lower': np.array([40, 50, 50]), 'upper': np.array([90, 255, 255])},
            'yellow': {'lower': np.array([15, 150, 150]), 'upper': np.array([35, 255, 255])}
        }
        
        # Hough Circle detection parameters
        self.circle_params = {
            'red': {'dp': 1, 'min_dist': 80, 'param1': 50, 'param2': 10, 'min_radius': 0, 'max_radius': 30},
            'green': {'dp': 1, 'min_dist': 60, 'param1': 50, 'param2': 10, 'min_radius': 0, 'max_radius': 30},
            'yellow': {'dp': 1, 'min_dist': 30, 'param1': 50, 'param2': 5, 'min_radius': 0, 'max_radius': 30}
        }
        
        # Detection thresholds
        self.detection_radius = 5
        self.boundary_fraction = 0.4  # Only detect in upper 40% of image
        self.red_threshold = 50
        self.green_threshold = 100
        self.yellow_threshold = 50
        
        # State management
        self.pending_traffic_response = False
        self.resume_traffic = False
        self.last_detected_light = None
        self.detection_confidence = 0
        
    def create_color_masks(self, hsv_image: np.ndarray) -> Dict[str, np.ndarray]:
        """
        Create color masks for different traffic light colors.
        
        Args:
            hsv_image (np.ndarray): HSV color space image
            
        Returns:
            Dict[str, np.ndarray]: Dictionary of color masks
        """
        masks = {}
        
        # Red mask (combining two ranges for better detection)
        mask1 = cv2.inRange(hsv_image, self.color_ranges['red1']['lower'], self.color_ranges['red1']['upper'])
        mask2 = cv2.inRange(hsv_image, self.color_ranges['red2']['lower'], self.color_ranges['red2']['upper'])
        masks['red'] = cv2.add(mask1, mask2)
        
        # Green mask
        masks['green'] = cv2.inRange(hsv_image, self.color_ranges['green']['lower'], self.color_ranges['green']['upper'])
        
        # Yellow mask
        masks['yellow'] = cv2.inRange(hsv_image, self.color_ranges['yellow']['lower'], self.color_ranges['yellow']['upper'])
        
        return masks
    
    def detect_circles(self, mask: np.ndarray, color: str) -> Optional[np.ndarray]:
        """
        Detect circular shapes in color mask using Hough Circle Transform.
        
        Args:
            mask (np.ndarray): Binary mask for specific color
            color (str): Color name for parameter lookup
            
        Returns:
            Optional[np.ndarray]: Array of detected circles or None
        """
        params = self.circle_params[color]
        
        circles = cv2.HoughCircles(
            mask, 
            cv2.HOUGH_GRADIENT,
            dp=params['dp'],
            minDist=params['min_dist'],
            param1=params['param1'],
            param2=params['param2'],
            minRadius=params['min_radius'],
            maxRadius=params['max_radius']
        )
        
        return circles
    
    def validate_circle(self, circle: np.ndarray, mask: np.ndarray, image_shape: Tuple[int, int], threshold: int) -> bool:
        """
        Validate detected circle by checking pixel intensity in surrounding area.
        
        Args:
            circle (np.ndarray): Circle parameters [x, y, radius]
            mask (np.ndarray): Color mask
            image_shape (Tuple[int, int]): Image dimensions (height, width)
            threshold (int): Validation threshold
            
        Returns:
            bool: True if circle is valid traffic light
        """
        x, y, radius = circle
        height, width = image_shape
        
        # Check if circle is in valid detection region (upper part of image)
        if (x > width or y > height or y > height * self.boundary_fraction):
            return False
        
        # Sample pixels around circle center to validate detection
        pixel_sum = 0
        pixel_count = 0
        
        for m in range(-self.detection_radius, self.detection_radius + 1):
            for n in range(-self.detection_radius, self.detection_radius + 1):
                py, px = y + m, x + n
                
                if 0 <= py < height and 0 <= px < width:
                    pixel_sum += mask[py, px]
                    pixel_count += 1
        
        # Calculate average pixel intensity
        if pixel_count > 0:
            average_intensity = pixel_sum / pixel_count
            return average_intensity > threshold
        
        return False
    
    def detect_traffic_lights(self, image: np.ndarray, visualize: bool = False) -> Tuple[str, np.ndarray, Dict]:
        """
        Detect and classify traffic lights in image.
        
        Args:
            image (np.ndarray): Input BGR image
            visualize (bool): Whether to draw detection results on image
            
        Returns:
            Tuple[str, np.ndarray, Dict]: Detection result, processed image, and detection info
        """
        # Convert to HSV color space
        hsv_image = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        image_copy = image.copy() if visualize else image
        
        # Create color masks
        masks = self.create_color_masks(hsv_image)
        
        detection_info = {
            'red_detected': False,
            'green_detected': False,
            'yellow_detected': False,
            'circles': []
        }
        
        # Detect red lights
        red_circles = self.detect_circles(masks['red'], 'red')
        if red_circles is not None:
            red_circles = np.uint16(np.around(red_circles))
            
            for circle in red_circles[0, :]:
                if self.validate_circle(circle, masks['red'], image.shape[:2], self.red_threshold):
                    detection_info['red_detected'] = True
                    detection_info['circles'].append(('red', circle))
                    self.last_detected_light = 'red'
                    
                    if visualize:
                        self._draw_detection(image_copy, circle, 'RED', (0, 0, 255))
        
        # Detect green lights
        green_circles = self.detect_circles(masks['green'], 'green')
        if green_circles is not None:
            green_circles = np.uint16(np.around(green_circles))
            
            for circle in green_circles[0, :]:
                if self.validate_circle(circle, masks['green'], image.shape[:2], self.green_threshold):
                    detection_info['green_detected'] = True
                    detection_info['circles'].append(('green', circle))
                    self.last_detected_light = 'green'
                    
                    if visualize:
                        self._draw_detection(image_copy, circle, 'GREEN', (0, 255, 0))
        
        # Detect yellow lights
        yellow_circles = self.detect_circles(masks['yellow'], 'yellow')
        if yellow_circles is not None:
            yellow_circles = np.uint16(np.around(yellow_circles))
            
            for circle in yellow_circles[0, :]:
                if self.validate_circle(circle, masks['yellow'], image.shape[:2], self.yellow_threshold):
                    detection_info['yellow_detected'] = True
                    detection_info['circles'].append(('yellow', circle))
                    self.last_detected_light = 'yellow'
                    
                    if visualize:
                        self._draw_detection(image_copy, circle, 'YELLOW', (0, 255, 255))
        
        # Determine traffic light state and action
        traffic_command = self._get_traffic_command(detection_info)
        
        return traffic_command, image_copy, detection_info
    
    def _draw_detection(self, image: np.ndarray, circle: np.ndarray, label: str, color: Tuple[int, int, int]):
        """
        Draw detection visualization on image.
        
        Args:
            image (np.ndarray): Image to draw on
            circle (np.ndarray): Circle parameters [x, y, radius]
            label (str): Text label
            color (Tuple[int, int, int]): BGR color for drawing
        """
        x, y, radius = circle
        font = cv2.FONT_HERSHEY_SIMPLEX
        
        # Draw circle
        cv2.circle(image, (x, y), radius + 10, color, 2)
        
        # Draw text label
        cv2.putText(image, label, (x - 20, y - 20), font, 0.8, color, 2, cv2.LINE_AA)
    
    def _get_traffic_command(self, detection_info: Dict) -> str:
        """
        Determine vehicle command based on traffic light detection.
        
        Args:
            detection_info (Dict): Detection results
            
        Returns:
            str: Traffic command ('stop', 'go', 'caution', 'no_light')
        """
        if detection_info['red_detected']:
            return 'stop'
        elif detection_info['green_detected']:
            return 'go'
        elif detection_info['yellow_detected']:
            return 'caution'
        else:
            return 'no_light'
    
    def set_pending_response(self, pending: bool):
        """Set pending traffic response state."""
        self.pending_traffic_response = pending
    
    def set_resume_traffic(self, resume: bool):
        """Set resume traffic state."""
        self.resume_traffic = resume
    
    def get_traffic_state(self) -> Dict:
        """
        Get current traffic detection state.
        
        Returns:
            Dict: Current traffic state information
        """
        return {
            'pending_response': self.pending_traffic_response,
            'resume_traffic': self.resume_traffic,
            'last_detected': self.last_detected_light,
            'confidence': self.detection_confidence
        }
    
    def reset_state(self):
        """Reset traffic light detection state."""
        self.pending_traffic_response = False
        self.resume_traffic = False
        self.last_detected_light = None
        self.detection_confidence = 0
    
    def crop_traffic_region(self, image: np.ndarray) -> np.ndarray:
        """
        Crop image to traffic light detection region.
        
        Args:
            image (np.ndarray): Input image
            
        Returns:
            np.ndarray: Cropped image focusing on traffic light area
        """
        # Crop to upper-middle region where traffic lights are typically located
        return image[120:280, 150:500, :]