"""
Material Calibration Tool
Helps you calibrate material detection for your specific objects
"""

import cv2
import numpy as np
from camera_module import CameraInterface
from material_detector import MaterialDetector

def nothing(x):
    pass

def main():
    print("=" * 60)
    print("Material Calibration Tool")
    print("=" * 60)
    print("\nInstructions:")
    print("1. Place ONE object in the center of the frame")
    print("2. Adjust sliders to tune detection")
    print("3. Press 's' to save settings for this material")
    print("4. Press 'q' to quit")
    print("\n" + "=" * 60 + "\n")
    
    # Initialize
    camera = CameraInterface(use_picamera=False)
    if not camera.start():
        print("Failed to start camera!")
        return
    
    detector = MaterialDetector()
    
    # Create window
    cv2.namedWindow("Material Calibration", cv2.WINDOW_NORMAL)
    cv2.namedWindow("Controls", cv2.WINDOW_NORMAL)
    
    # Create blank image for controls
    controls = np.zeros((400, 500, 3), dtype=np.uint8)
    cv2.imshow("Controls", controls)
    
    # Create trackbars
    cv2.createTrackbar("Hue Min", "Controls", 0, 180, nothing)
    cv2.createTrackbar("Hue Max", "Controls", 180, 180, nothing)
    cv2.createTrackbar("Sat Min", "Controls", 0, 255, nothing)
    cv2.createTrackbar("Sat Max", "Controls", 255, 255, nothing)
    cv2.createTrackbar("Val Min", "Controls", 0, 255, nothing)
    cv2.createTrackbar("Val Max", "Controls", 255, 255, nothing)
    cv2.createTrackbar("Texture x100", "Controls", 50, 100, nothing)
    
    # Material selection
    materials = ["metal", "plastic", "wood", "cloth", "water", "custom"]
    current_material = 0
    
    print("Current material: " + materials[current_material])
    
    while True:
        frame = camera.get_frame()
        if frame is None:
            continue
        
        # Get trackbar values
        h_min = cv2.getTrackbarPos("Hue Min", "Controls")
        h_max = cv2.getTrackbarPos("Hue Max", "Controls")
        s_min = cv2.getTrackbarPos("Sat Min", "Controls")
        s_max = cv2.getTrackbarPos("Sat Max", "Controls")
        v_min = cv2.getTrackbarPos("Val Min", "Controls")
        v_max = cv2.getTrackbarPos("Val Max", "Controls")
        texture_threshold = cv2.getTrackbarPos("Texture x100", "Controls") / 100.0
        
        # Convert to HSV
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        
        # Create mask
        lower = np.array([h_min, s_min, v_min])
        upper = np.array([h_max, s_max, v_max])
        mask = cv2.inRange(hsv, lower, upper)
        
        # Apply mask
        result = cv2.bitwise_and(frame, frame, mask=mask)
        
        # Calculate texture on center region
        h, w = frame.shape[:2]
        center_region = frame[h//4:3*h//4, w//4:3*w//4]
        
        gray = cv2.cvtColor(center_region, cv2.COLOR_BGR2GRAY)
        grad_x = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
        grad_y = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
        magnitude = np.sqrt(grad_x**2 + grad_y**2)
        magnitude = cv2.normalize(magnitude, None, 0, 1, cv2.NORM_MINMAX)
        
        texture_variance = np.var(magnitude)
        texture_mean = np.mean(magnitude)
        roughness = texture_variance / (texture_mean + 1e-6)
        
        # Draw center box
        cv2.rectangle(frame, (w//4, h//4), (3*w//4, 3*h//4), (0, 255, 0), 2)
        
        # Add info text
        info = [
            f"Material: {materials[current_material].upper()}",
            f"HSV: [{h_min}, {s_min}, {v_min}] - [{h_max}, {s_max}, {v_max}]",
            f"Texture Threshold: {texture_threshold:.2f}",
            f"Measured Roughness: {roughness:.2f}",
            "",
            "Press 'm' to change material",
            "Press 's' to save settings",
            "Press 'q' to quit"
        ]
        
        y_pos = 30
        for line in info:
            cv2.putText(frame, line, (10, y_pos), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
            y_pos += 30
        
        # Show frames
        cv2.imshow("Material Calibration", frame)
        cv2.imshow("Mask Result", result)
        
        # Handle keys
        key = cv2.waitKey(1) & 0xFF
        
        if key == ord('q'):
            break
        elif key == ord('m'):
            current_material = (current_material + 1) % len(materials)
            print(f"\nCurrent material: {materials[current_material]}")
        elif key == ord('s'):
            print("\n" + "=" * 60)
            print(f"Settings for {materials[current_material].upper()}:")
            print("=" * 60)
            print(f'"color_range": ([{h_min}, {s_min}, {v_min}], [{h_max}, {s_max}, {v_max}]),')
            print(f'"texture_threshold": {texture_threshold:.2f},')
            print(f'"brightness_range": ({v_min}, {v_max})')
            print("=" * 60)
            print("\nCopy this to config.py under the material name!")
            print()
    
    camera.stop()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
