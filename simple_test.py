"""
Simple Test Script - Tests Camera and Detection
Run this to verify your camera and detection work
"""

import cv2
import numpy as np
import sys

print("=" * 60)
print("Camera & Detection Test")
print("=" * 60)

# Try to import modules
try:
    from camera_module import CameraInterface, ObjectDetector
    from material_detector import MaterialDetector
    from object_recognizer import ObjectRecognizer
    print("✓ Modules imported successfully")
except Exception as e:
    print(f"✗ Failed to import modules: {e}")
    sys.exit(1)

# Initialize camera
print("\nInitializing camera...")
camera = CameraInterface(use_picamera=False)

if not camera.start():
    print("✗ Failed to start camera!")
    print("\nTroubleshooting:")
    print("1. Make sure your webcam is plugged in")
    print("2. Close other programs using the camera")
    print("3. Try changing CAMERA_INDEX in config.py")
    sys.exit(1)

print("✓ Camera started successfully")

# Initialize detectors
print("Initializing detectors...")
object_detector = ObjectDetector(detection_type="contour")
material_detector = MaterialDetector()
object_recognizer = ObjectRecognizer(model_type="mobilenet")
print("✓ Detectors initialized")

if object_recognizer.is_available():
    print("✓ Object recognition available (can identify phones, cups, etc.)")
else:
    print("⚠ Object recognition not available (will show 'object' only)")
    print("  See OBJECT_RECOGNITION_SETUP.md to enable")

print("\n" + "=" * 60)
print("INSTRUCTIONS:")
print("=" * 60)
print("1. Place an object on a PLAIN background (white paper works best)")
print("2. Make sure the object contrasts with the background")
print("3. Ensure good lighting")
print("\nPress 'q' to quit")
print("=" * 60 + "\n")

frame_count = 0

try:
    while True:
        # Get frame
        frame = camera.get_frame()
        
        if frame is None:
            print("Warning: No frame received")
            continue
        
        frame_count += 1
        
        # Detect objects
        detections = object_detector.detect_objects(frame)
        
        # Draw results
        output = frame.copy()
        
        if len(detections) > 0:
            print(f"Frame {frame_count}: Detected {len(detections)} object(s)")
            
            for i, bbox in enumerate(detections):
                x, y, w, h = bbox
                
                # Draw bounding box
                cv2.rectangle(output, (x, y), (x+w, y+h), (0, 255, 0), 3)
                
                # Detect material
                material_info = material_detector.detect_material(frame, bbox)
                
                # Recognize object
                object_info = object_recognizer.recognize_object(frame, bbox)
                object_name = object_info.get("name", "object").upper()
                
                # Draw material label
                material_type = material_info['type'].upper()
                confidence = material_info['confidence']
                
                # Create combined label: OBJECT_NAME (MATERIAL)
                label = f"#{i+1}: {object_name} ({material_type} {confidence:.0%})"
                
                # Background for text
                font = cv2.FONT_HERSHEY_SIMPLEX
                font_scale = 0.7
                thickness = 2
                (text_w, text_h), baseline = cv2.getTextSize(label, font, font_scale, thickness)
                
                cv2.rectangle(output, (x, y-text_h-20), (x+text_w+10, y), (0, 255, 255), -1)
                cv2.putText(output, label, (x+5, y-10), font, font_scale, (0, 0, 0), thickness)
                
                # Print to console
                print(f"  {object_name}: {material_type} ({confidence:.1%})")
        
        # Add info overlay
        cv2.putText(output, f"Objects: {len(detections)}", (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)
        cv2.putText(output, "Press 'q' to quit", (10, 70),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # Show frame
        cv2.imshow("Detection Test - Material Type Shown", output)
        
        # Handle key press
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            print("\nQuitting...")
            break

except KeyboardInterrupt:
    print("\nInterrupted by user")

finally:
    camera.stop()
    cv2.destroyAllWindows()
    print("\nTest complete!")
