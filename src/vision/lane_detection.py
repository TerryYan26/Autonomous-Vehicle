"""
Lane Detection Module for Autonomous Rally Car

This module implements computer vision algorithms for detecting lane lines
and determining vehicle steering commands based on lane position.

Author: Autonomous Vehicle Team
"""

import cv2
import numpy as np
from typing import Tuple, List, Optional


class LaneDetector:
    """
    Lane detection system using OpenCV computer vision techniques.
    
    This class processes camera frames to detect lane lines and calculate
    appropriate steering commands for the autonomous vehicle.
    """
    
    def __init__(self, frame_width=650, frame_height=400):
        """
        Initialize lane detector with camera frame dimensions.
        
        Args:
            frame_width (int): Width of camera frames in pixels
            frame_height (int): Height of camera frames in pixels
        """
        self.frame_width = frame_width
        self.frame_height = frame_height
        
        # Lane detection parameters
        self.canny_low = 50
        self.canny_high = 200
        self.hough_threshold = 20
        self.hough_min_line_length = 20
        self.hough_max_line_gap = 2
        
        # State tracking
        self.stop_line_detected = False
        self.stop_line_in_progress = False
        self.line_progress_count = 0
        
        # Color ranges for lane detection (HSV)
        self.lower_blue = (90, 50, 70)
        self.upper_blue = (128, 255, 255)
        
    def find_canny_edges(self, img: np.ndarray) -> np.ndarray:
        """
        Apply Canny edge detection to image.
        
        Args:
            img (np.ndarray): Input BGR image
            
        Returns:
            np.ndarray: Binary edge image
        """
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        blur = cv2.GaussianBlur(gray, (5, 5), 0)
        edges = cv2.Canny(blur, self.canny_low, self.canny_high)
        return edges
    
    def region_of_interest(self, image: np.ndarray) -> np.ndarray:
        """
        Apply region of interest mask to focus on lane area.
        
        Args:
            image (np.ndarray): Input image
            
        Returns:
            np.ndarray: Masked image
        """
        # Define trapezoid region for lane detection
        bounds = np.array([[[
            [0, 400], [0, 380], [160, 310], 
            [490, 310], [650, 380], [650, 400]
        ]]], dtype=np.int32)
        
        mask = np.zeros_like(image)
        cv2.fillPoly(mask, bounds, [255, 255, 255])
        masked_image = cv2.bitwise_and(image, mask)
        return masked_image
    
    def filter_blue_lanes(self, img: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """
        Filter image to detect blue lane markings.
        
        Args:
            img (np.ndarray): Input BGR image
            
        Returns:
            Tuple[np.ndarray, np.ndarray]: Filtered image and HSV image
        """
        hsv_img = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        mask = cv2.inRange(hsv_img, self.lower_blue, self.upper_blue)
        
        # Apply mask to each channel
        for channel in range(3):
            img[:, :, channel] = np.bitwise_and(mask, img[:, :, channel])
        
        return img, hsv_img
    
    def get_line_coordinates(self, img: np.ndarray, line_params: np.ndarray) -> List[int]:
        """
        Calculate line coordinates from slope and intercept.
        
        Args:
            img (np.ndarray): Input image for dimensions
            line_params (np.ndarray): [slope, intercept] array
            
        Returns:
            List[int]: [x1, y1, x2, y2] coordinates
        """
        slope, intercept = line_params
        
        if slope == float("inf") or slope == 0.0:
            return [0, 0, 0, 0]
        
        y1, y2 = 330, 400
        x1 = int((y1 - intercept) / slope)
        x2 = int((y2 - intercept) / slope)
        
        return [int(x1), int(y1), int(x2), int(y2)]
    
    def get_horizontal_line_coordinates(self, img: np.ndarray, line_params: np.ndarray) -> List[int]:
        """
        Calculate coordinates for horizontal stop lines.
        
        Args:
            img (np.ndarray): Input image
            line_params (np.ndarray): [slope, intercept] array
            
        Returns:
            List[int]: [x1, y1, x2, y2] coordinates for stop line
        """
        slope, intercept = line_params
        x1, x2 = 0, 650
        y1 = abs(int(x1 * slope - intercept))
        y2 = abs(int(x2 * slope - intercept))
        
        return [int(x1), int(y1), int(x2), int(y2)]
    
    def compute_average_lines(self, img: np.ndarray, lines: np.ndarray) -> Tuple[List, str]:
        """
        Compute average lane lines and determine steering direction.
        
        Args:
            img (np.ndarray): Input image
            lines (np.ndarray): Detected line segments from HoughLinesP
            
        Returns:
            Tuple[List, str]: Lane line coordinates and steering command
        """
        if lines is None:
            return [[0, 0, 0, 0], [0, 0, 0, 0]], "no_lines"
        
        left_lane_lines = []
        right_lane_lines = []
        
        for line in lines:
            x1, y1, x2, y2 = line[0]
            
            if x1 == x2:  # Avoid division by zero
                continue
                
            # Calculate slope and intercept
            parameters = np.polyfit((x1, x2), (y1, y2), 1)
            slope, intercept = parameters
            length = np.sqrt((y2 - y1) ** 2 + (x2 - x1) ** 2)
            
            # Classify as left or right lane based on slope
            if slope < 0:
                left_lane_lines.append([slope, intercept])
            else:
                right_lane_lines.append([slope, intercept])
        
        # Calculate average slopes
        left_slope = None
        right_slope = None
        
        if left_lane_lines:
            left_average = np.average(left_lane_lines, axis=0)
            left_slope = abs(left_average[0])
        
        if right_lane_lines:
            right_average = np.average(right_lane_lines, axis=0)
            right_slope = right_average[0]
        
        # Determine steering command based on slopes
        steering_command = self._determine_steering(left_slope, right_slope)
        
        # Handle stop line detection
        if left_slope and left_slope < 0.05:
            self._handle_stop_line()
            stop_coords = self.get_horizontal_line_coordinates(img, left_average)
            return [[0, 0, 0, 0], stop_coords], "stop_line"
        
        if right_slope and right_slope < 0.05:
            self._handle_stop_line()
            stop_coords = self.get_horizontal_line_coordinates(img, right_average)
            return [stop_coords, [0, 0, 0, 0]], "stop_line"
        
        # Generate line coordinates
        left_coords = [0, 0, 0, 0]
        right_coords = [0, 0, 0, 0]
        
        if left_lane_lines:
            left_coords = self.get_line_coordinates(img, left_average)
        
        if right_lane_lines:
            right_coords = self.get_line_coordinates(img, right_average)
        
        return [left_coords, right_coords], steering_command
    
    def _determine_steering(self, left_slope: Optional[float], right_slope: Optional[float]) -> str:
        """
        Determine steering direction based on lane slopes.
        
        Args:
            left_slope (Optional[float]): Left lane slope
            right_slope (Optional[float]): Right lane slope
            
        Returns:
            str: Steering command ('straight', 'turn_left', 'turn_right')
        """
        if left_slope and right_slope:
            if left_slope > 0.15 and right_slope > 0.15:
                return "straight"
            elif left_slope < 0.15 and right_slope < 0.15:
                if left_slope > right_slope:
                    return "turn_right"
                else:
                    return "turn_left"
        elif left_slope and left_slope < 0.15:
            return "turn_right" 
        elif right_slope and right_slope < 0.15:
            return "turn_left"
        
        return "straight"
    
    def _handle_stop_line(self):
        """Handle stop line detection logic."""
        if not self.stop_line_detected:
            self.stop_line_in_progress = True
            self.stop_line_detected = True
            self.line_progress_count += 1
    
    def process_frame(self, frame: np.ndarray, visualize: bool = False) -> Tuple[str, np.ndarray]:
        """
        Process a single camera frame for lane detection.
        
        Args:
            frame (np.ndarray): Input camera frame
            visualize (bool): Whether to return visualization image
            
        Returns:
            Tuple[str, np.ndarray]: Steering command and processed image
        """
        # Resize frame to standard dimensions
        frame = cv2.resize(frame, [self.frame_width, self.frame_height])
        original_frame = frame.copy()
        
        # Apply blue lane filtering
        filtered_frame, _ = self.filter_blue_lanes(frame)
        
        # Edge detection
        edges = self.find_canny_edges(filtered_frame)
        
        # Apply region of interest
        roi_edges = self.region_of_interest(edges)
        
        # Detect lines using Hough Transform
        lines = cv2.HoughLinesP(
            roi_edges, 1, np.pi/180, 
            self.hough_threshold, 
            self.hough_min_line_length, 
            self.hough_max_line_gap
        )
        
        # Compute lane lines and steering command
        lane_lines, steering_command = self.compute_average_lines(filtered_frame, lines)
        
        # Draw lines on original frame if visualizing
        if visualize:
            for line_coords in lane_lines:
                if line_coords != [0, 0, 0, 0]:
                    x1, y1, x2, y2 = line_coords
                    # Clamp coordinates to frame bounds
                    x1 = max(0, min(x1, self.frame_width))
                    x2 = max(0, min(x2, self.frame_width))
                    y1 = max(0, min(y1, self.frame_height))
                    y2 = max(0, min(y2, self.frame_height))
                    cv2.line(original_frame, (x1, y1), (x2, y2), (0, 0, 255), 2)
        
        return steering_command, original_frame
    
    def reset_stop_line_detection(self):
        """Reset stop line detection state."""
        self.stop_line_detected = False
        self.stop_line_in_progress = False
        self.line_progress_count = 0