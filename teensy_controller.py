"""
Teensy 4.1 Controller Module
Handles serial communication with Teensy 4.1 for robotic arm control
"""

import serial
import json
import time
import logging
from config import *

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TeensyController:
    """Manages communication with Teensy 4.1"""
    
    def __init__(self, port=TEENSY_PORT, baudrate=TEENSY_BAUDRATE):
        """
        Initialize Teensy controller
        
        Args:
            port (str): Serial port for Teensy
            baudrate (int): Baud rate for serial communication
        """
        self.port = port
        self.baudrate = baudrate
        self.serial_conn = None
        self.connected = False
        
    def connect(self):
        """
        Establish serial connection with Teensy
        
        Returns:
            bool: True if connection successful
        """
        try:
            self.serial_conn = serial.Serial(
                port=self.port,
                baudrate=self.baudrate,
                timeout=TEENSY_TIMEOUT,
                write_timeout=TEENSY_TIMEOUT
            )
            
            # Wait for connection to stabilize
            time.sleep(2)
            
            # Flush buffers
            self.serial_conn.reset_input_buffer()
            self.serial_conn.reset_output_buffer()
            
            self.connected = True
            logger.info(f"Connected to Teensy 4.1 on {self.port}")
            
            return True
            
        except serial.SerialException as e:
            logger.error(f"Failed to connect to Teensy: {e}")
            self.connected = False
            return False
    
    def disconnect(self):
        """Close serial connection"""
        if self.serial_conn and self.serial_conn.is_open:
            self.serial_conn.close()
            self.connected = False
            logger.info("Disconnected from Teensy 4.1")
    
    def send_position(self, x, y, z, gripper_state=0):
        """
        Send target position to Teensy
        
        Args:
            x (float): X coordinate in mm
            y (float): Y coordinate in mm
            z (float): Z coordinate in mm
            gripper_state (int): 0=open, 1=close
        
        Returns:
            bool: True if command sent successfully
        """
        if not self.connected:
            logger.warning("Not connected to Teensy")
            return False
        
        try:
            # Create command dictionary
            command = {
                "type": "position",
                "x": round(x, 2),
                "y": round(y, 2),
                "z": round(z, 2),
                "gripper": gripper_state
            }
            
            # Convert to JSON and send
            command_str = json.dumps(command) + "\n"
            self.serial_conn.write(command_str.encode('utf-8'))
            
            logger.info(f"Sent position: X={x:.2f}, Y={y:.2f}, Z={z:.2f}")
            
            return True
            
        except Exception as e:
            logger.error(f"Error sending position: {e}")
            return False
    
    def send_joint_angles(self, angles):
        """
        Send joint angles directly to Teensy
        
        Args:
            angles (list): List of joint angles in degrees
        
        Returns:
            bool: True if command sent successfully
        """
        if not self.connected:
            logger.warning("Not connected to Teensy")
            return False
        
        try:
            # Validate number of angles
            if len(angles) != ARM_DOF:
                logger.error(f"Invalid number of angles. Expected {ARM_DOF}, got {len(angles)}")
                return False
            
            # Check joint limits
            for i, (angle, limits) in enumerate(zip(angles, ARM_JOINT_LIMITS)):
                if angle < limits[0] or angle > limits[1]:
                    logger.warning(
                        f"Joint {i} angle {angle}° outside limits [{limits[0]}°, {limits[1]}°]"
                    )
            
            # Create command dictionary
            command = {
                "type": "joints",
                "angles": [round(a, 2) for a in angles]
            }
            
            # Convert to JSON and send
            command_str = json.dumps(command) + "\n"
            self.serial_conn.write(command_str.encode('utf-8'))
            
            logger.info(f"Sent joint angles: {angles}")
            
            return True
            
        except Exception as e:
            logger.error(f"Error sending joint angles: {e}")
            return False
    
    def send_gripper_command(self, state):
        """
        Send gripper control command
        
        Args:
            state (int): 0=open, 1=close
        
        Returns:
            bool: True if command sent successfully
        """
        if not self.connected:
            logger.warning("Not connected to Teensy")
            return False
        
        try:
            command = {
                "type": "gripper",
                "state": state
            }
            
            command_str = json.dumps(command) + "\n"
            self.serial_conn.write(command_str.encode('utf-8'))
            
            logger.info(f"Sent gripper command: {'CLOSE' if state else 'OPEN'}")
            
            return True
            
        except Exception as e:
            logger.error(f"Error sending gripper command: {e}")
            return False
    
    def read_response(self, timeout=2.0):
        """
        Read response from Teensy
        
        Args:
            timeout (float): Timeout in seconds
        
        Returns:
            dict: Parsed response or None
        """
        if not self.connected:
            return None
        
        try:
            # Set temporary timeout
            old_timeout = self.serial_conn.timeout
            self.serial_conn.timeout = timeout
            
            # Read line
            response = self.serial_conn.readline().decode('utf-8').strip()
            
            # Restore timeout
            self.serial_conn.timeout = old_timeout
            
            if response:
                # Try to parse as JSON
                try:
                    data = json.loads(response)
                    return data
                except json.JSONDecodeError:
                    # Return as plain text
                    return {"message": response}
            
            return None
            
        except Exception as e:
            logger.error(f"Error reading response: {e}")
            return None
    
    def home_robot(self):
        """
        Send robot to home position
        
        Returns:
            bool: True if command sent successfully
        """
        if not self.connected:
            logger.warning("Not connected to Teensy")
            return False
        
        try:
            command = {
                "type": "home"
            }
            
            command_str = json.dumps(command) + "\n"
            self.serial_conn.write(command_str.encode('utf-8'))
            
            logger.info("Sent home command")
            
            return True
            
        except Exception as e:
            logger.error(f"Error sending home command: {e}")
            return False
    
    def emergency_stop(self):
        """
        Send emergency stop command
        
        Returns:
            bool: True if command sent successfully
        """
        if not self.connected:
            logger.warning("Not connected to Teensy")
            return False
        
        try:
            command = {
                "type": "stop"
            }
            
            command_str = json.dumps(command) + "\n"
            self.serial_conn.write(command_str.encode('utf-8'))
            
            logger.warning("EMERGENCY STOP SENT")
            
            return True
            
        except Exception as e:
            logger.error(f"Error sending stop command: {e}")
            return False
