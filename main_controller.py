"""
Main Controller for Robotic Arm Detection System
Raspberry Pi Compatible

Workflow:
Camera → Object Detection → Material Detection → Position Calculation → 
Send commands to Teensy 4.1 → Robotic Arm Motion
"""

import cv2
import time
import os
import logging
from datetime import datetime

from camera_module import CameraInterface, ObjectDetector
from material_detector import MaterialDetector
from position_calculator import PositionCalculator
from teensy_controller import TeensyController
from object_recognizer import ObjectRecognizer
from config import *

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class RoboticArmController:
    """Main controller orchestrating the entire detection and control pipeline"""
    
    def __init__(self, use_picamera=True):
        """
        Initialize the robotic arm controller
        
        Args:
            use_picamera (bool): True for Raspberry Pi Camera, False for USB
        """
        logger.info("Initializing Robotic Arm Controller")
        
        # Initialize modules
        self.camera = CameraInterface(use_picamera=use_picamera)
        self.object_detector = ObjectDetector(detection_type=DETECTION_MODEL)
        self.material_detector = MaterialDetector()
        self.position_calculator = PositionCalculator()
        self.teensy = TeensyController()
        self.object_recognizer = ObjectRecognizer(model_type="mobilenet")
        
        # State variables
        self.running = False
        self.current_target = None
        
        # Create save directory if needed
        if SAVE_DETECTION_IMAGES:
            os.makedirs(IMAGE_SAVE_PATH, exist_ok=True)
    
    def start(self):
        """Start all subsystems"""
        logger.info("Starting system...")
        
        # Start camera
        if not self.camera.start():
            logger.error("Failed to start camera")
            return False
        
        # Connect to Teensy
        if not self.teensy.connect():
            logger.warning("Failed to connect to Teensy - continuing in simulation mode")
        
        # Home the robot
        self.teensy.home_robot()
        
        self.running = True
        logger.info("System started successfully")
        return True
    
    def stop(self):
        """Stop all subsystems"""
        logger.info("Stopping system...")
        
        self.running = False
        self.camera.stop()
        self.teensy.disconnect()
        
        logger.info("System stopped")
    
    def process_frame(self, frame):
        """
        Process a single frame through the detection pipeline
        
        Args:
            frame (numpy.ndarray): Input frame
        
        Returns:
            tuple: (processed_frame, detection_info)
        """
        detection_info = []
        output_frame = frame.copy()
        
        # Step 1: Object Detection
        detections = self.object_detector.detect_objects(frame)
        
        if len(detections) > 0:
            logger.info(f"Detected {len(detections)} object(s)")
            
            # Process each detected object
            for i, bbox in enumerate(detections):
                # Step 2: Material Detection
                material_info = self.material_detector.detect_material(frame, bbox)
                
                # Step 2b: Object Recognition (if available)
                object_info = self.object_recognizer.recognize_object(frame, bbox)
                
                # Step 3: Position Calculation
                position_info = self.position_calculator.calculate_object_position(bbox)
                
                # Combine all information
                obj_info = {
                    "id": i,
                    "bbox": bbox,
                    "object_name": object_info.get("name", "object"),
                    "object_confidence": object_info.get("confidence", 0.0),
                    "material": material_info,
                    "position": position_info
                }
                detection_info.append(obj_info)
                
                # Draw detection on frame
                output_frame = self.object_detector.draw_detections(output_frame, [bbox])
                output_frame = self.material_detector.draw_material_info(
                    output_frame, bbox, material_info
                )
                output_frame = self.position_calculator.draw_position_info(
                    output_frame, position_info
                )
        
        return output_frame, detection_info
    
    def send_to_robot(self, detection_info):
        """
        Send position commands to robot based on detection
        
        Args:
            detection_info (list): List of detected objects with position info
        
        Returns:
            bool: True if command sent successfully
        """
        if not detection_info:
            return False
        
        # Select the first detected object as target
        target = detection_info[0]
        
        # Extract robot coordinates
        robot_coords = target["position"]["robot_coords_dict"]
        x = robot_coords["X"]
        y = robot_coords["Y"]
        z = robot_coords["Z"]
        
        # Send position to Teensy
        success = self.teensy.send_position(x, y, z, gripper_state=0)
        
        if success:
            self.current_target = target
            logger.info(
                f"Target set: {target['material']['type']} at "
                f"({x:.1f}, {y:.1f}, {z:.1f})"
            )
        
        return success
    
    def pick_and_place(self, detection_info, place_position=None):
        """
        Execute pick and place operation
        
        Args:
            detection_info (list): List of detected objects
            place_position (tuple): Optional (x, y, z) place position
        
        Returns:
            bool: True if operation successful
        """
        if not detection_info:
            logger.warning("No objects to pick")
            return False
        
        target = detection_info[0]
        robot_coords = target["position"]["robot_coords_dict"]
        
        # Step 1: Move above object
        logger.info("Moving above object...")
        self.teensy.send_position(
            robot_coords["X"],
            robot_coords["Y"],
            robot_coords["Z"] + 50,  # 50mm above
            gripper_state=0
        )
        time.sleep(2)
        
        # Step 2: Move down to object
        logger.info("Moving to object...")
        self.teensy.send_position(
            robot_coords["X"],
            robot_coords["Y"],
            robot_coords["Z"],
            gripper_state=0
        )
        time.sleep(2)
        
        # Step 3: Close gripper
        logger.info("Closing gripper...")
        self.teensy.send_gripper_command(1)
        time.sleep(1)
        
        # Step 4: Lift object
        logger.info("Lifting object...")
        self.teensy.send_position(
            robot_coords["X"],
            robot_coords["Y"],
            robot_coords["Z"] + 100,
            gripper_state=1
        )
        time.sleep(2)
        
        # Step 5: Move to place position (if provided)
        if place_position:
            px, py, pz = place_position
            logger.info(f"Moving to place position ({px}, {py}, {pz})...")
            self.teensy.send_position(px, py, pz + 50, gripper_state=1)
            time.sleep(2)
            
            # Lower to place position
            self.teensy.send_position(px, py, pz, gripper_state=1)
            time.sleep(2)
            
            # Open gripper
            logger.info("Releasing object...")
            self.teensy.send_gripper_command(0)
            time.sleep(1)
            
            # Lift up
            self.teensy.send_position(px, py, pz + 50, gripper_state=0)
            time.sleep(1)
        
        logger.info("Pick and place operation completed")
        return True
    
    def run_continuous(self, display=True):
        """
        Run continuous detection and tracking
        
        Args:
            display (bool): Show video feed
        """
        logger.info("Starting continuous detection mode")
        
        try:
            while self.running:
                # Capture frame
                frame = self.camera.get_frame()
                
                if frame is None:
                    logger.warning("Failed to capture frame")
                    continue
                
                # Process frame
                output_frame, detection_info = self.process_frame(frame)
                
                # Display frame
                if display:
                    cv2.imshow("Robotic Arm Detection", output_frame)
                    
                    # Handle keyboard input
                    key = cv2.waitKey(1) & 0xFF
                    
                    if key == ord('q'):
                        # Quit
                        logger.info("Quit requested")
                        break
                    elif key == ord('s'):
                        # Send current detection to robot
                        if detection_info:
                            self.send_to_robot(detection_info)
                    elif key == ord('p'):
                        # Execute pick and place
                        if detection_info:
                            self.pick_and_place(detection_info)
                    elif key == ord('h'):
                        # Home robot
                        self.teensy.home_robot()
                    elif key == ord('c'):
                        # Capture image
                        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                        filename = f"{IMAGE_SAVE_PATH}capture_{timestamp}.jpg"
                        cv2.imwrite(filename, output_frame)
                        logger.info(f"Image saved: {filename}")
                
                # Small delay to prevent CPU overload
                time.sleep(0.01)
        
        except KeyboardInterrupt:
            logger.info("Interrupted by user")
        
        finally:
            if display:
                cv2.destroyAllWindows()
            self.stop()
    
    def run_single_detection(self):
        """
        Run single detection cycle
        
        Returns:
            tuple: (frame, detection_info)
        """
        frame = self.camera.get_frame()
        
        if frame is None:
            return None, []
        
        return self.process_frame(frame)


def main():
    """Main entry point"""
    logger.info("=" * 60)
    logger.info("Robotic Arm Detection System - Raspberry Pi")
    logger.info("=" * 60)
    
    # Create controller (use_picamera=False for USB camera on Windows)
    import platform
    use_pi_camera = platform.system() == "Linux"  # Auto-detect
    controller = RoboticArmController(use_picamera=use_pi_camera)
    
    # Start system
    if not controller.start():
        logger.error("Failed to start system")
        return
    
    # Show controls
    print("\nControls:")
    print("  q - Quit")
    print("  s - Send current detection to robot")
    print("  p - Execute pick and place")
    print("  h - Home robot")
    print("  c - Capture image")
    print()
    
    # Run continuous detection
    controller.run_continuous(display=True)


if __name__ == "__main__":
    main()
