"""
Camera Module for Object Detection
Raspberry Pi Compatible - Uses PiCamera or USB Camera
"""

import cv2
import numpy as np
import logging
from config import *

# Try to import picamera2 (only available on Raspberry Pi)
try:
    from picamera2 import Picamera2
    PICAMERA_AVAILABLE = True
except ImportError:
    PICAMERA_AVAILABLE = False
    logging.warning("picamera2 not available - will use USB camera only")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CameraInterface:
    """Handles camera initialization and frame capture"""
    
    def __init__(self, use_picamera=True):
        """
        Initialize camera interface
        
        Args:
            use_picamera (bool): True for Raspberry Pi Camera, False for USB camera
        """
        self.use_picamera = use_picamera
        self.camera = None
        self.is_running = False
        
    def start(self):
        """Start camera capture"""
        try:
            if self.use_picamera and not PICAMERA_AVAILABLE:
                logger.warning("picamera2 not available, switching to USB camera")
                self.use_picamera = False
            
            if self.use_picamera:
                # Use Raspberry Pi Camera
                self.camera = Picamera2()
                config = self.camera.create_preview_configuration(
                    main={"size": (CAMERA_WIDTH, CAMERA_HEIGHT)}
                )
                self.camera.configure(config)
                self.camera.start()
                logger.info("Raspberry Pi Camera started successfully")
            else:
                # Use USB Camera
                self.camera = cv2.VideoCapture(CAMERA_INDEX)
                self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, CAMERA_WIDTH)
                self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, CAMERA_HEIGHT)
                self.camera.set(cv2.CAP_PROP_FPS, CAMERA_FPS)
                logger.info("USB Camera started successfully")
            
            self.is_running = True
            return True
            
        except Exception as e:
            logger.error(f"Failed to start camera: {e}")
            return False
    
    def get_frame(self):
        """
        Capture a single frame from camera
        
        Returns:
            numpy.ndarray: BGR image frame
        """
        if not self.is_running:
            logger.warning("Camera not started")
            return None
        
        try:
            if self.use_picamera:
                # Capture from Pi Camera
                frame = self.camera.capture_array()
                # Convert RGB to BGR for OpenCV
                frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
            else:
                # Capture from USB Camera
                ret, frame = self.camera.read()
                if not ret:
                    logger.error("Failed to read frame from USB camera")
                    return None
            
            return frame
            
        except Exception as e:
            logger.error(f"Error capturing frame: {e}")
            return None
    
    def stop(self):
        """Stop camera capture and release resources"""
        try:
            if self.camera is not None:
                if self.use_picamera:
                    self.camera.stop()
                else:
                    self.camera.release()
                logger.info("Camera stopped successfully")
            self.is_running = False
        except Exception as e:
            logger.error(f"Error stopping camera: {e}")


class ObjectDetector:
    """Detects objects in camera frames using multiple methods"""
    
    def __init__(self, detection_type="contour"):
        """
        Initialize object detector
        
        Args:
            detection_type (str): Type of detection method
                - "contour": Contour-based detection (best for distinct objects)
                - "background": Background subtraction (best for moving objects)
                - "color": Color-based detection
        """
        self.detection_type = detection_type
        self.background_subtractor = None
        self.reference_frame = None
        
        if detection_type == "background":
            self.background_subtractor = cv2.createBackgroundSubtractorMOG2(
                history=500, varThreshold=16, detectShadows=True
            )
        
        logger.info(f"Object detector initialized with method: {detection_type}")
    
    def detect_objects(self, frame):
        """
        Detect objects in frame using contour detection
        
        Args:
            frame (numpy.ndarray): Input image frame
        
        Returns:
            list: List of detected objects with bounding boxes [(x, y, w, h), ...]
        """
        if frame is None:
            return []
        
        if self.detection_type == "contour":
            return self._detect_by_contour(frame)
        elif self.detection_type == "background":
            return self._detect_by_background_subtraction(frame)
        elif self.detection_type == "color":
            return self._detect_by_color(frame)
        else:
            return self._detect_by_contour(frame)
    
    def _detect_by_contour(self, frame):
        """Detect objects using contour detection"""
        # Convert to grayscale
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Apply Gaussian blur to reduce noise
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        
        # Apply adaptive thresholding
        thresh = cv2.adaptiveThreshold(
            blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY_INV, 11, 2
        )
        
        # Apply morphological operations to clean up
        kernel = np.ones((5, 5), np.uint8)
        thresh = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
        thresh = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel)
        
        # Find contours
        contours, _ = cv2.findContours(
            thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
        )
        
        # Filter and convert contours to bounding boxes
        detections = []
        min_area = 500  # Minimum area to consider as object
        max_area = frame.shape[0] * frame.shape[1] * 0.8  # Maximum 80% of frame
        
        for contour in contours:
            area = cv2.contourArea(contour)
            if min_area < area < max_area:
                x, y, w, h = cv2.boundingRect(contour)
                # Filter by aspect ratio (avoid very thin/wide objects)
                aspect_ratio = float(w) / h if h > 0 else 0
                if 0.2 < aspect_ratio < 5.0:
                    detections.append((x, y, w, h))
        
        return np.array(detections) if detections else np.array([])
    
    def _detect_by_background_subtraction(self, frame):
        """Detect moving objects using background subtraction"""
        # Apply background subtraction
        fg_mask = self.background_subtractor.apply(frame)
        
        # Clean up the mask
        kernel = np.ones((5, 5), np.uint8)
        fg_mask = cv2.morphologyEx(fg_mask, cv2.MORPH_OPEN, kernel)
        fg_mask = cv2.morphologyEx(fg_mask, cv2.MORPH_CLOSE, kernel)
        
        # Find contours
        contours, _ = cv2.findContours(
            fg_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
        )
        
        # Convert to bounding boxes
        detections = []
        min_area = 500
        
        for contour in contours:
            if cv2.contourArea(contour) > min_area:
                x, y, w, h = cv2.boundingRect(contour)
                detections.append((x, y, w, h))
        
        return np.array(detections) if detections else np.array([])
    
    def _detect_by_color(self, frame):
        """Detect objects by color (looks for bright/distinct colored objects)"""
        # Convert to HSV
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        
        # Create mask for objects (adjust these ranges based on your objects)
        # This example looks for objects with good saturation (colorful objects)
        lower = np.array([0, 40, 40])
        upper = np.array([180, 255, 255])
        mask = cv2.inRange(hsv, lower, upper)
        
        # Clean up
        kernel = np.ones((5, 5), np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        
        # Find contours
        contours, _ = cv2.findContours(
            mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
        )
        
        # Convert to bounding boxes
        detections = []
        min_area = 500
        
        for contour in contours:
            if cv2.contourArea(contour) > min_area:
                x, y, w, h = cv2.boundingRect(contour)
                detections.append((x, y, w, h))
        
        return np.array(detections) if detections else np.array([])
    
    def draw_detections(self, frame, detections):
        """
        Draw bounding boxes on detected objects
        
        Args:
            frame (numpy.ndarray): Input frame
            detections (list): List of detected object bounding boxes
        
        Returns:
            numpy.ndarray: Frame with drawn detections
        """
        output = frame.copy()
        
        for (x, y, w, h) in detections:
            cv2.rectangle(output, (x, y), (x + w, y + h), (0, 255, 0), 2)
            cv2.putText(
                output, 
                "Object", 
                (x, y - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 0),
                2
            )
        
        return output
    
    def get_object_center(self, bbox):
        """
        Calculate center point of detected object
        
        Args:
            bbox (tuple): Bounding box (x, y, w, h)
        
        Returns:
            tuple: Center coordinates (cx, cy)
        """
        x, y, w, h = bbox
        cx = x + w // 2
        cy = y + h // 2
        return (cx, cy)
