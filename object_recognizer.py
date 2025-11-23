"""
Object Recognition Module
Uses MobileNet-SSD or YOLO to identify specific objects
"""

import cv2
import numpy as np
import logging
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# COCO dataset class names (80 objects)
COCO_CLASSES = [
    "person", "bicycle", "car", "motorcycle", "airplane", "bus", "train", "truck", "boat",
    "traffic light", "fire hydrant", "stop sign", "parking meter", "bench", "bird", "cat",
    "dog", "horse", "sheep", "cow", "elephant", "bear", "zebra", "giraffe", "backpack",
    "umbrella", "handbag", "tie", "suitcase", "frisbee", "skis", "snowboard", "sports ball",
    "kite", "baseball bat", "baseball glove", "skateboard", "surfboard", "tennis racket",
    "bottle", "wine glass", "cup", "fork", "knife", "spoon", "bowl", "banana", "apple",
    "sandwich", "orange", "broccoli", "carrot", "hot dog", "pizza", "donut", "cake", "chair",
    "couch", "potted plant", "bed", "dining table", "toilet", "tv", "laptop", "mouse",
    "remote", "keyboard", "cell phone", "microwave", "oven", "toaster", "sink", "refrigerator",
    "book", "clock", "vase", "scissors", "teddy bear", "hair drier", "toothbrush"
]


class ObjectRecognizer:
    """Recognizes specific objects using deep learning"""
    
    def __init__(self, model_type="mobilenet", confidence_threshold=0.5):
        """
        Initialize object recognizer
        
        Args:
            model_type (str): Type of model ("mobilenet" or "yolo")
            confidence_threshold (float): Minimum confidence for detection
        """
        self.model_type = model_type
        self.confidence_threshold = confidence_threshold
        self.net = None
        self.classes = COCO_CLASSES
        self.model_loaded = False
        
        # Try to load model
        self._load_model()
    
    def _load_model(self):
        """Load pre-trained object detection model"""
        try:
            if self.model_type == "mobilenet":
                # MobileNet-SSD paths
                prototxt = "models/MobileNetSSD_deploy.prototxt"
                weights = "models/MobileNetSSD_deploy.caffemodel"
                
                if os.path.exists(prototxt) and os.path.exists(weights):
                    self.net = cv2.dnn.readNetFromCaffe(prototxt, weights)
                    self.model_loaded = True
                    logger.info("MobileNet-SSD model loaded successfully")
                else:
                    logger.warning(f"Model files not found. Download them to use object recognition.")
                    logger.warning("See OBJECT_RECOGNITION_SETUP.md for instructions")
            
            elif self.model_type == "yolo":
                # YOLO paths
                config = "models/yolov3-tiny.cfg"
                weights = "models/yolov3-tiny.weights"
                
                if os.path.exists(config) and os.path.exists(weights):
                    self.net = cv2.dnn.readNetFromDarknet(config, weights)
                    self.model_loaded = True
                    logger.info("YOLO model loaded successfully")
                else:
                    logger.warning("YOLO model files not found")
        
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            self.model_loaded = False
    
    def recognize_object(self, frame, bbox):
        """
        Recognize object within bounding box
        
        Args:
            frame (numpy.ndarray): Input frame
            bbox (tuple): Bounding box (x, y, w, h)
        
        Returns:
            dict: Object recognition result with name and confidence
        """
        if not self.model_loaded:
            return {"name": "object", "confidence": 0.0, "available": False}
        
        x, y, w, h = bbox
        
        # Extract ROI
        roi = frame[y:y+h, x:x+w]
        
        if roi.size == 0:
            return {"name": "object", "confidence": 0.0, "available": True}
        
        try:
            if self.model_type == "mobilenet":
                return self._recognize_mobilenet(roi)
            elif self.model_type == "yolo":
                return self._recognize_yolo(roi)
        except Exception as e:
            logger.error(f"Recognition error: {e}")
            return {"name": "object", "confidence": 0.0, "available": True}
        
        return {"name": "object", "confidence": 0.0, "available": True}
    
    def _recognize_mobilenet(self, roi):
        """Recognize object using MobileNet-SSD"""
        # Prepare input blob
        blob = cv2.dnn.blobFromImage(
            roi, 0.007843, (300, 300), 127.5
        )
        
        # Forward pass
        self.net.setInput(blob)
        detections = self.net.forward()
        
        # Get best detection
        best_confidence = 0
        best_class_id = -1
        
        for i in range(detections.shape[2]):
            confidence = detections[0, 0, i, 2]
            if confidence > best_confidence and confidence > self.confidence_threshold:
                best_confidence = confidence
                best_class_id = int(detections[0, 0, i, 1])
        
        if best_class_id >= 0 and best_class_id < len(self.classes):
            object_name = self.classes[best_class_id]
        else:
            object_name = "object"
        
        return {
            "name": object_name,
            "confidence": float(best_confidence),
            "available": True
        }
    
    def _recognize_yolo(self, roi):
        """Recognize object using YOLO"""
        # Prepare input blob
        blob = cv2.dnn.blobFromImage(
            roi, 1/255.0, (416, 416), swapRB=True, crop=False
        )
        
        # Forward pass
        self.net.setInput(blob)
        layer_names = self.net.getLayerNames()
        output_layers = [layer_names[i - 1] for i in self.net.getUnconnectedOutLayers()]
        outputs = self.net.forward(output_layers)
        
        # Process outputs
        best_confidence = 0
        best_class_id = -1
        
        for output in outputs:
            for detection in output:
                scores = detection[5:]
                class_id = np.argmax(scores)
                confidence = scores[class_id]
                
                if confidence > best_confidence and confidence > self.confidence_threshold:
                    best_confidence = confidence
                    best_class_id = class_id
        
        if best_class_id >= 0 and best_class_id < len(self.classes):
            object_name = self.classes[best_class_id]
        else:
            object_name = "object"
        
        return {
            "name": object_name,
            "confidence": float(best_confidence),
            "available": True
        }
    
    def is_available(self):
        """Check if object recognition is available"""
        return self.model_loaded
