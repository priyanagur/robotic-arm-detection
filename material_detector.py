"""
Material Detection Module
Detects material type based on color and texture analysis
"""

import cv2
import numpy as np
import logging
from config import MATERIAL_TYPES

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MaterialDetector:
    """Detects material type of objects"""
    
    def __init__(self):
        """Initialize material detector"""
        self.material_types = MATERIAL_TYPES
        logger.info("Material Detector initialized")
    
    def detect_material(self, frame, bbox):
        """
        Detect material type within bounding box
        
        Args:
            frame (numpy.ndarray): Input frame
            bbox (tuple): Bounding box (x, y, w, h)
        
        Returns:
            dict: Material information including type, confidence, and properties
        """
        x, y, w, h = bbox
        
        # Extract region of interest
        roi = frame[y:y+h, x:x+w]
        
        if roi.size == 0:
            return {"type": "unknown", "confidence": 0.0}
        
        # Analyze color
        color_result = self._analyze_color(roi)
        
        # Analyze texture
        texture_result = self._analyze_texture(roi)
        
        # Combine results to determine material
        material_info = self._classify_material(color_result, texture_result)
        
        return material_info
    
    def _analyze_color(self, roi):
        """
        Analyze color properties of ROI
        
        Args:
            roi (numpy.ndarray): Region of interest
        
        Returns:
            dict: Color analysis results
        """
        # Convert to HSV for better color analysis
        hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
        
        # Calculate mean color
        mean_color = cv2.mean(hsv)[:3]
        
        # Check against known material color ranges
        color_matches = {}
        
        for material_name, material_props in self.material_types.items():
            if "color_range" in material_props:
                lower = np.array(material_props["color_range"][0])
                upper = np.array(material_props["color_range"][1])
                
                # Create mask for this color range
                mask = cv2.inRange(hsv, lower, upper)
                match_percentage = np.count_nonzero(mask) / mask.size
                
                color_matches[material_name] = match_percentage
        
        return {
            "mean_color": mean_color,
            "matches": color_matches
        }
    
    def _analyze_texture(self, roi):
        """
        Analyze texture properties using gradient analysis
        
        Args:
            roi (numpy.ndarray): Region of interest
        
        Returns:
            dict: Texture analysis results
        """
        # Convert to grayscale
        gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
        
        # Calculate gradients
        grad_x = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
        grad_y = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
        
        # Calculate gradient magnitude
        magnitude = np.sqrt(grad_x**2 + grad_y**2)
        
        # Normalize
        magnitude = cv2.normalize(magnitude, None, 0, 1, cv2.NORM_MINMAX)
        
        # Calculate texture metrics
        texture_variance = np.var(magnitude)
        texture_mean = np.mean(magnitude)
        
        return {
            "variance": texture_variance,
            "mean": texture_mean,
            "roughness": texture_variance / (texture_mean + 1e-6)
        }
    
    def _classify_material(self, color_result, texture_result):
        """
        Classify material based on color, texture, and brightness analysis
        
        Args:
            color_result (dict): Color analysis results
            texture_result (dict): Texture analysis results
        
        Returns:
            dict: Material classification with confidence
        """
        scores = {}
        
        # Calculate composite score for each material
        for material_name, material_props in self.material_types.items():
            # Color score (30%)
            color_score = color_result["matches"].get(material_name, 0.0)
            
            # Texture score (40%) - more important for distinguishing materials
            texture_threshold = material_props.get("texture_threshold", 0.5)
            texture_roughness = texture_result["roughness"]
            
            # Better texture scoring - closer match = higher score
            texture_diff = abs(texture_roughness - texture_threshold)
            texture_score = max(0, 1.0 - (texture_diff / 0.5))  # Normalize
            
            # Brightness score (30%)
            brightness_score = 0.5  # Default
            if "brightness_range" in material_props:
                mean_brightness = color_result["mean_color"][2]  # V channel in HSV
                br_min, br_max = material_props["brightness_range"]
                
                if br_min <= mean_brightness <= br_max:
                    # Inside range = high score
                    brightness_score = 1.0
                else:
                    # Outside range = low score based on distance
                    if mean_brightness < br_min:
                        diff = br_min - mean_brightness
                    else:
                        diff = mean_brightness - br_max
                    brightness_score = max(0, 1.0 - (diff / 100))
            
            # Weighted combination
            composite_score = (
                0.30 * color_score +
                0.40 * texture_score +
                0.30 * brightness_score
            )
            
            scores[material_name] = composite_score
        
        # Get best match
        if scores:
            best_material = max(scores, key=scores.get)
            confidence = scores[best_material]
            
            # If confidence too low, mark as unknown
            if confidence < 0.25:
                best_material = "unknown"
                confidence = 0.0
        else:
            best_material = "unknown"
            confidence = 0.0
        
        return {
            "type": best_material,
            "confidence": confidence,
            "all_scores": scores,
            "texture_properties": texture_result,
            "color_properties": color_result
        }
    
    def draw_material_info(self, frame, bbox, material_info):
        """
        Draw material information on frame
        
        Args:
            frame (numpy.ndarray): Input frame
            bbox (tuple): Bounding box (x, y, w, h)
            material_info (dict): Material information
        
        Returns:
            numpy.ndarray: Frame with material info drawn
        """
        output = frame.copy()
        x, y, w, h = bbox
        
        # Create label with material type and confidence
        material_type = material_info['type'].upper()
        confidence = material_info['confidence']
        label = f"{material_type} ({confidence:.0%})"
        
        # Calculate text size for background
        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = 0.8
        thickness = 2
        (label_w, label_h), baseline = cv2.getTextSize(label, font, font_scale, thickness)
        
        # Draw semi-transparent background for better visibility
        overlay = output.copy()
        cv2.rectangle(
            overlay,
            (x, y - label_h - baseline - 10),
            (x + label_w + 10, y),
            (0, 255, 255),
            -1
        )
        cv2.addWeighted(overlay, 0.7, output, 0.3, 0, output)
        
        # Draw label text in black for contrast
        cv2.putText(
            output,
            label,
            (x + 5, y - baseline - 5),
            font,
            font_scale,
            (0, 0, 0),
            thickness
        )
        
        # Also draw additional info below the box
        info_y = y + h + 25
        cv2.putText(
            output,
            f"Material: {material_type}",
            (x, info_y),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (0, 255, 255),
            2
        )
        
        return output
