"""
Position Calculator Module
Calculates 3D position of detected objects and transforms to robot coordinates
"""

import numpy as np
import logging
from config import *

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PositionCalculator:
    """Calculates object position in 3D space"""
    
    def __init__(self):
        """Initialize position calculator with camera parameters"""
        self.focal_length = CAMERA_FOCAL_LENGTH
        self.sensor_width = SENSOR_WIDTH
        self.sensor_height = SENSOR_HEIGHT
        self.image_width = CAMERA_WIDTH
        self.image_height = CAMERA_HEIGHT
        self.known_object_width = KNOWN_OBJECT_WIDTH
        
        # Calculate camera matrix
        self.fx = (self.focal_length * self.image_width) / self.sensor_width
        self.fy = (self.focal_length * self.image_height) / self.sensor_height
        self.cx = self.image_width / 2
        self.cy = self.image_height / 2
        
        self.camera_matrix = np.array([
            [self.fx, 0, self.cx],
            [0, self.fy, self.cy],
            [0, 0, 1]
        ], dtype=np.float32)
        
        logger.info("Position Calculator initialized")
    
    def estimate_distance(self, bbox_width):
        """
        Estimate distance to object based on apparent width
        
        Args:
            bbox_width (int): Width of bounding box in pixels
        
        Returns:
            float: Estimated distance in mm
        """
        if bbox_width == 0:
            return WORKING_DISTANCE
        
        # Using similar triangles
        distance = (self.known_object_width * self.fx) / bbox_width
        
        return distance
    
    def pixel_to_camera_coords(self, pixel_x, pixel_y, distance):
        """
        Convert pixel coordinates to camera coordinate system
        
        Args:
            pixel_x (int): X coordinate in pixels
            pixel_y (int): Y coordinate in pixels
            distance (float): Distance to object in mm
        
        Returns:
            tuple: (X, Y, Z) in camera coordinates (mm)
        """
        # Convert to normalized image coordinates
        x_norm = (pixel_x - self.cx) / self.fx
        y_norm = (pixel_y - self.cy) / self.fy
        
        # Calculate 3D position
        X = x_norm * distance
        Y = y_norm * distance
        Z = distance
        
        return (X, Y, Z)
    
    def camera_to_robot_coords(self, camera_coords):
        """
        Transform from camera coordinates to robot base coordinates
        
        Args:
            camera_coords (tuple): (X, Y, Z) in camera frame
        
        Returns:
            tuple: (X, Y, Z) in robot base frame
        """
        X_cam, Y_cam, Z_cam = camera_coords
        
        # Apply transformation (offset and rotation)
        X_robot = X_cam + CAMERA_TO_ARM_OFFSET["x"]
        Y_robot = Y_cam + CAMERA_TO_ARM_OFFSET["y"]
        Z_robot = Z_cam + CAMERA_TO_ARM_OFFSET["z"]
        
        return (X_robot, Y_robot, Z_robot)
    
    def calculate_object_position(self, bbox, image_center=None):
        """
        Calculate complete position information for detected object
        
        Args:
            bbox (tuple): Bounding box (x, y, w, h)
            image_center (tuple): Optional image center override
        
        Returns:
            dict: Position information including camera and robot coordinates
        """
        x, y, w, h = bbox
        
        # Calculate center of object
        center_x = x + w // 2
        center_y = y + h // 2
        
        # Estimate distance
        distance = self.estimate_distance(w)
        
        # Convert to camera coordinates
        camera_coords = self.pixel_to_camera_coords(center_x, center_y, distance)
        
        # Transform to robot coordinates
        robot_coords = self.camera_to_robot_coords(camera_coords)
        
        position_info = {
            "pixel_coords": (center_x, center_y),
            "bbox_size": (w, h),
            "distance": distance,
            "camera_coords": camera_coords,
            "robot_coords": robot_coords,
            "camera_coords_dict": {
                "X": camera_coords[0],
                "Y": camera_coords[1],
                "Z": camera_coords[2]
            },
            "robot_coords_dict": {
                "X": robot_coords[0],
                "Y": robot_coords[1],
                "Z": robot_coords[2]
            }
        }
        
        return position_info
    
    def draw_position_info(self, frame, position_info):
        """
        Draw position information on frame
        
        Args:
            frame (numpy.ndarray): Input frame
            position_info (dict): Position information
        
        Returns:
            numpy.ndarray: Frame with position info drawn
        """
        import cv2
        
        output = frame.copy()
        
        # Get pixel coordinates
        cx, cy = position_info["pixel_coords"]
        
        # Draw crosshair at object center
        cv2.drawMarker(
            output,
            (cx, cy),
            (255, 0, 0),
            cv2.MARKER_CROSS,
            20,
            2
        )
        
        # Draw position information
        robot_coords = position_info["robot_coords_dict"]
        info_text = [
            f"X: {robot_coords['X']:.1f}mm",
            f"Y: {robot_coords['Y']:.1f}mm",
            f"Z: {robot_coords['Z']:.1f}mm"
        ]
        
        y_offset = 30
        for i, text in enumerate(info_text):
            cv2.putText(
                output,
                text,
                (10, y_offset + i * 25),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (255, 255, 0),
                2
            )
        
        return output
