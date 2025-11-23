"""
Configuration file for Robotic Arm Detection System
Raspberry Pi Compatible
"""

# Camera Configuration
CAMERA_INDEX = 0  # Use 0 for default camera, or '/dev/video0' for specific device
CAMERA_WIDTH = 640
CAMERA_HEIGHT = 480
CAMERA_FPS = 30

# Object Detection Configuration
DETECTION_MODEL = "contour"  # Options: "contour" (best), "background", "color"
CONFIDENCE_THRESHOLD = 0.5
NMS_THRESHOLD = 0.4

# Contour Detection Settings
MIN_OBJECT_AREA = 500  # Minimum pixels for object detection
MAX_OBJECT_AREA_RATIO = 0.8  # Maximum 80% of frame size
MIN_ASPECT_RATIO = 0.2  # Minimum width/height ratio
MAX_ASPECT_RATIO = 5.0  # Maximum width/height ratio

# Material Detection Configuration
MATERIAL_DETECTION_ENABLED = True
MATERIAL_TYPES = {
    "metal": {
        "color_range": ([0, 0, 50], [180, 50, 200]),  # Low saturation, medium brightness
        "texture_threshold": 0.8,  # High texture variance (rough/reflective)
        "brightness_range": (50, 200)
    },
    "plastic": {
        "color_range": ([0, 0, 100], [180, 80, 255]),  # Low to medium saturation, bright
        "texture_threshold": 0.3,  # Low texture variance (smooth)
        "brightness_range": (100, 255)
    },
    "wood": {
        "color_range": ([5, 30, 30], [30, 200, 180]),  # Brown/tan hues, medium saturation
        "texture_threshold": 0.5,  # Medium texture variance (grain)
        "brightness_range": (30, 180)
    },
    "cloth": {
        "color_range": ([0, 10, 80], [180, 150, 255]),  # Variable colors, low-medium saturation
        "texture_threshold": 0.4,  # Medium-low texture (fabric weave)
        "brightness_range": (80, 255)
    },
    "glass": {
        "color_range": ([0, 0, 150], [180, 40, 255]),  # Very low saturation, high brightness
        "texture_threshold": 0.1,  # Very low texture (smooth/transparent)
        "brightness_range": (150, 255)
    },
    "water": {
        "color_range": ([85, 30, 50], [130, 255, 255]),  # Blue/cyan hues
        "texture_threshold": 0.15,  # Very low texture (reflective/transparent)
        "brightness_range": (50, 255)
    }
}

# Position Calculation Configuration
CAMERA_FOCAL_LENGTH = 3.04  # mm
SENSOR_WIDTH = 3.68  # mm
SENSOR_HEIGHT = 2.76  # mm
KNOWN_OBJECT_WIDTH = 50  # mm (calibration object width)
WORKING_DISTANCE = 300  # mm (typical working distance)

# Coordinate Transformation
CAMERA_TO_ARM_OFFSET = {
    "x": 100,  # mm
    "y": 50,   # mm
    "z": 200   # mm
}

# Teensy 4.1 Serial Communication
TEENSY_PORT = "/dev/ttyACM0"  # Default for Raspberry Pi
TEENSY_BAUDRATE = 115200
TEENSY_TIMEOUT = 1.0

# Robotic Arm Configuration
ARM_DOF = 6  # Degrees of freedom
ARM_LINK_LENGTHS = [100, 150, 120, 80, 60, 40]  # mm
ARM_JOINT_LIMITS = [
    (-180, 180),  # Base rotation
    (-90, 90),    # Shoulder
    (-135, 135),  # Elbow
    (-180, 180),  # Wrist rotation
    (-90, 90),    # Wrist bend
    (-180, 180)   # Gripper rotation
]

# System Configuration
DEBUG_MODE = True
SAVE_DETECTION_IMAGES = True
IMAGE_SAVE_PATH = "./detected_objects/"
LOG_FILE = "./robotic_arm.log"
