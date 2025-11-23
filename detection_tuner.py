"""
Interactive Detection Tuner
Helps you adjust detection parameters in real-time
"""

import cv2
import numpy as np
from camera_module import CameraInterface

def nothing(x):
    """Callback for trackbars"""
    pass

def main():
    """Run interactive detection tuner"""
    print("=" * 60)
    print("Interactive Object Detection Tuner")
    print("=" * 60)
    print("\nControls:")
    print("  q - Quit")
    print("  s - Save current settings to console")
    print("\nAdjust the sliders to optimize detection for your objects")
    print()
    
    # Initialize camera
    camera = CameraInterface(use_picamera=False)
    if not camera.start():
        print("Failed to start camera!")
        return
    
    # Create windows FIRST
    cv2.namedWindow("Original", cv2.WINDOW_NORMAL)
    cv2.namedWindow("Processed", cv2.WINDOW_NORMAL)
    cv2.namedWindow("Settings", cv2.WINDOW_NORMAL)
    
    # Create a blank image for settings window
    settings_img = np.zeros((300, 400, 3), dtype=np.uint8)
    cv2.imshow("Settings", settings_img)
    
    # THEN create trackbars (after windows exist)
    cv2.createTrackbar("Blur", "Settings", 5, 25, nothing)
    cv2.createTrackbar("Block Size", "Settings", 11, 51, nothing)
    cv2.createTrackbar("C Value", "Settings", 2, 20, nothing)
    cv2.createTrackbar("Min Area", "Settings", 500, 5000, nothing)
    cv2.createTrackbar("Morph Size", "Settings", 5, 15, nothing)
    
    while True:
        # Get frame
        frame = camera.get_frame()
        if frame is None:
            continue
        
        # Get trackbar values
        blur_size = cv2.getTrackbarPos("Blur", "Settings")
        if blur_size % 2 == 0:
            blur_size += 1  # Must be odd
        if blur_size < 3:
            blur_size = 3
        
        block_size = cv2.getTrackbarPos("Block Size", "Settings")
        if block_size % 2 == 0:
            block_size += 1  # Must be odd
        if block_size < 3:
            block_size = 3
        
        c_value = cv2.getTrackbarPos("C Value", "Settings")
        min_area = cv2.getTrackbarPos("Min Area", "Settings")
        morph_size = cv2.getTrackbarPos("Morph Size", "Settings")
        if morph_size < 1:
            morph_size = 1
        
        # Process frame
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        blurred = cv2.GaussianBlur(gray, (blur_size, blur_size), 0)
        
        thresh = cv2.adaptiveThreshold(
            blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY_INV, block_size, c_value
        )
        
        # Morphological operations
        kernel = np.ones((morph_size, morph_size), np.uint8)
        thresh = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
        thresh = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel)
        
        # Find contours
        contours, _ = cv2.findContours(
            thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
        )
        
        # Draw results
        result = frame.copy()
        count = 0
        
        for contour in contours:
            area = cv2.contourArea(contour)
            if area > min_area:
                x, y, w, h = cv2.boundingRect(contour)
                aspect_ratio = float(w) / h if h > 0 else 0
                
                if 0.2 < aspect_ratio < 5.0:
                    cv2.rectangle(result, (x, y), (x+w, y+h), (0, 255, 0), 2)
                    cv2.putText(
                        result, f"#{count+1}", (x, y-10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2
                    )
                    count += 1
        
        # Add info text
        cv2.putText(
            result, f"Objects: {count}", (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2
        )
        
        # Show frames
        cv2.imshow("Original", frame)
        cv2.imshow("Processed", thresh)
        cv2.imshow("Settings", result)
        
        # Handle keys
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('s'):
            print("\n" + "=" * 60)
            print("Current Settings:")
            print("=" * 60)
            print(f"Blur Size: {blur_size}")
            print(f"Block Size: {block_size}")
            print(f"C Value: {c_value}")
            print(f"Min Area: {min_area}")
            print(f"Morph Size: {morph_size}")
            print(f"Objects Detected: {count}")
            print("=" * 60 + "\n")
    
    camera.stop()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
