"""
Vehicle Control Module for Autonomous Rally Car

This module handles the VESC motor controller interface for steering and throttle control.
Compatible with 1/8 scale rally car using VESC electronic speed controller.

Author: Autonomous Vehicle Team
"""

import time


class VESC:
    """
    VESC (Vedder Electronic Speed Controller) interface for motor and servo control.
    
    This class provides a Python interface to control the VESC motor controller
    used in the autonomous rally car for both throttle and steering control.
    """
    
    def __init__(self, serial_port, percent=0.2, has_sensor=False, 
                 start_heartbeat=True, baudrate=115200, timeout=0.05, 
                 steering_scale=1.0, steering_offset=0.0):
        """
        Initialize VESC controller.
        
        Args:
            serial_port (str): Serial port path (e.g., '/dev/ttyACM0')
            percent (float): Maximum speed percentage (-1.0 to 1.0)
            has_sensor (bool): Whether the motor has a sensor
            start_heartbeat (bool): Start heartbeat communication
            baudrate (int): Serial communication baudrate
            timeout (float): Communication timeout in seconds
            steering_scale (float): Steering scaling factor
            steering_offset (float): Steering offset calibration
        """
        try:
            import pyvesc
        except Exception as err:
            print(f"\n\nError: {err}\n")
            print("Please install PyVESC using:")
            print("pip install git+https://github.com/LiamBindle/PyVESC.git@master")
            print("\n")
            time.sleep(1)
            raise
        
        assert -1 <= percent <= 1, (
            '\nOnly percentages between -1.0 and 1.0 are allowed for MAX_VESC_SPEED '
            '(we recommend a value of about 0.2) (negative values flip motor direction)'
        )
        
        self.steering_scale = steering_scale
        self.steering_offset = steering_offset
        self.percent = percent
        
        try:
            self.v = pyvesc.VESC(serial_port, has_sensor, start_heartbeat, baudrate, timeout)
            print(f"VESC connected successfully on {serial_port}")
        except Exception as err:
            print(f"\n\nVESC Connection Error: {err}")
            print(f"\nTo fix permission denied errors, try running:")
            print(f"sudo chmod a+rw {serial_port}\n")
            time.sleep(1)
            raise
        
    def run(self, angle, throttle):
        """
        Control the vehicle steering and throttle.
        
        Args:
            angle (float): Steering angle (-1.0 to 1.0, where 0.5 is center)
            throttle (float): Throttle value (-1.0 to 1.0)
        """
        try:
            # Apply steering with scale and offset calibration
            steering_value = (angle * self.steering_scale) + self.steering_offset
            self.v.set_servo(steering_value)
            
            # Apply throttle with percentage limit
            throttle_value = throttle * self.percent
            self.v.set_duty_cycle(throttle_value)
            
        except Exception as e:
            print(f"Error controlling vehicle: {e}")
    
    def stop(self):
        """Emergency stop - set throttle to zero."""
        try:
            self.v.set_duty_cycle(0)
            print("Vehicle stopped")
        except Exception as e:
            print(f"Error stopping vehicle: {e}")
    
    def calibrate_steering(self, center_value=0.5):
        """
        Calibrate steering to center position.
        
        Args:
            center_value (float): Center steering value (typically 0.5)
        """
        try:
            self.v.set_servo(center_value)
            print(f"Steering calibrated to center: {center_value}")
        except Exception as e:
            print(f"Error calibrating steering: {e}")


class VehicleController:
    """
    High-level vehicle controller that implements driving logic and safety features.
    """
    
    def __init__(self, vesc_port='/dev/ttyACM0', max_speed=0.2):
        """
        Initialize the vehicle controller.
        
        Args:
            vesc_port (str): VESC serial port
            max_speed (float): Maximum allowed speed percentage
        """
        self.vesc = VESC(vesc_port, percent=max_speed)
        self.is_running = False
        self.current_speed = 0.0
        self.current_steering = 0.5  # Center position
        
    def start(self):
        """Start the vehicle controller."""
        self.is_running = True
        print("Vehicle controller started")
        
    def stop(self):
        """Stop the vehicle controller and vehicle."""
        self.is_running = False
        self.vesc.stop()
        print("Vehicle controller stopped")
        
    def go_straight(self, speed=0.15):
        """
        Drive straight forward.
        
        Args:
            speed (float): Forward speed (0.0 to 1.0)
        """
        if self.is_running:
            self.current_speed = speed
            self.current_steering = 0.5  # Center steering
            self.vesc.run(self.current_steering, self.current_speed)
            
    def turn_left(self, speed=0.15, steering_angle=0.3):
        """
        Turn left while moving forward.
        
        Args:
            speed (float): Forward speed
            steering_angle (float): Left steering value (< 0.5)
        """
        if self.is_running:
            self.current_speed = speed
            self.current_steering = steering_angle
            self.vesc.run(self.current_steering, self.current_speed)
            
    def turn_right(self, speed=0.15, steering_angle=0.7):
        """
        Turn right while moving forward.
        
        Args:
            speed (float): Forward speed  
            steering_angle (float): Right steering value (> 0.5)
        """
        if self.is_running:
            self.current_speed = speed
            self.current_steering = steering_angle
            self.vesc.run(self.current_steering, self.current_speed)
            
    def gradual_stop(self, steps=5, delay=0.1):
        """
        Gradually reduce speed to zero.
        
        Args:
            steps (int): Number of deceleration steps
            delay (float): Delay between steps in seconds
        """
        if self.is_running and self.current_speed > 0:
            for i in range(steps):
                speed_reduction = self.current_speed * (steps - i - 1) / steps
                self.vesc.run(self.current_steering, speed_reduction)
                time.sleep(delay)
            
            # Final stop
            self.vesc.stop()
            self.current_speed = 0.0