"""
Easy Material Trainer
Simple tool to teach the system YOUR specific materials
"""

import cv2
import numpy as np
from camera_module import CameraInterface
import json

print("=" * 60)
print("Easy Material Trainer")
print("=" * 60)
print("\nThis tool will help you train the system for YOUR objects!")
print("\nSteps:")
print("1. Place ONE object in the center")
print("2. Press the number key for that material:")
print("   1 = METAL")
print("   2 = PLASTIC")
print("   3 = WOOD")
print("   4 = CLOTH")
print("   5 = GLASS")
print("   6 = WATER")
print("3. Repeat for each material type")
print("4. Press 's' to save your training")
print("5. Press 'q' to quit")
print("=" * 60 + "\n")

# Initialize camera
camera = CameraInterface(use_picamera=False)
if not camera.start():
    print("Failed to start camera!")
    exit(1)

# Storage for material samples
material_samples = {
    "metal": [],
    "plastic": [],
    "wood": [],
    "cloth": [],
    "glass": [],
    "water": []
}

material_names = {
    ord('1'): "metal",
    ord('2'): "plastic",
    ord('3'): "wood",
    ord('4'): "cloth",
    ord('5'): "glass",
    ord('6'): "water"
}

current_material = None

while True:
    frame = camera.get_frame()
    if frame is None:
        continue
    
    # Get center region
    h, w = frame.shape[:2]
    center_size = 200
    x1 = w//2 - center_size//2
    y1 = h//2 - center_size//2
    x2 = x1 + center_size
    y2 = y1 + center_size
    
    # Draw center box
    display = frame.copy()
    cv2.rectangle(display, (x1, y1), (x2, y2), (0, 255, 0), 3)
    
    # Add instructions
    cv2.putText(display, "Place object in green box", (10, 30),
               cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
    cv2.putText(display, "1=Metal 2=Plastic 3=Wood 4=Cloth 5=Glass 6=Water", (10, 70),
               cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    
    # Show sample counts
    y_pos = 110
    for mat, samples in material_samples.items():
        text = f"{mat.upper()}: {len(samples)} samples"
        color = (0, 255, 0) if len(samples) > 0 else (100, 100, 100)
        cv2.putText(display, text, (10, y_pos),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
        y_pos += 30
    
    cv2.putText(display, "Press 's' to SAVE, 'q' to quit", (10, h-20),
               cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
    
    cv2.imshow("Material Trainer", display)
    
    key = cv2.waitKey(1) & 0xFF
    
    if key == ord('q'):
        break
    elif key in material_names:
        # Capture sample
        material = material_names[key]
        roi = frame[y1:y2, x1:x2]
        
        # Convert to HSV and analyze
        hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
        
        # Calculate average HSV values
        h_mean = np.mean(hsv[:,:,0])
        s_mean = np.mean(hsv[:,:,1])
        v_mean = np.mean(hsv[:,:,2])
        
        # Calculate texture
        gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
        grad_x = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
        grad_y = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
        magnitude = np.sqrt(grad_x**2 + grad_y**2)
        magnitude = cv2.normalize(magnitude, None, 0, 1, cv2.NORM_MINMAX)
        texture_var = np.var(magnitude)
        texture_mean = np.mean(magnitude)
        roughness = texture_var / (texture_mean + 1e-6)
        
        # Store sample
        material_samples[material].append({
            "h": h_mean,
            "s": s_mean,
            "v": v_mean,
            "texture": roughness
        })
        
        print(f"✓ Captured {material.upper()} sample #{len(material_samples[material])}")
    
    elif key == ord('s'):
        # Calculate and save settings
        print("\n" + "=" * 60)
        print("TRAINING COMPLETE - Copy this to config.py:")
        print("=" * 60)
        
        output = "MATERIAL_TYPES = {\n"
        
        for material, samples in material_samples.items():
            if len(samples) == 0:
                continue
            
            # Calculate averages
            h_vals = [s["h"] for s in samples]
            s_vals = [s["s"] for s in samples]
            v_vals = [s["v"] for s in samples]
            t_vals = [s["texture"] for s in samples]
            
            h_min = max(0, np.mean(h_vals) - 20)
            h_max = min(180, np.mean(h_vals) + 20)
            s_min = max(0, np.mean(s_vals) - 50)
            s_max = min(255, np.mean(s_vals) + 50)
            v_min = max(0, np.mean(v_vals) - 50)
            v_max = min(255, np.mean(v_vals) + 50)
            texture = np.mean(t_vals)
            
            output += f'    "{material}": {{\n'
            output += f'        "color_range": ([{int(h_min)}, {int(s_min)}, {int(v_min)}], [{int(h_max)}, {int(s_max)}, {int(v_max)}]),\n'
            output += f'        "texture_threshold": {texture:.2f},\n'
            output += f'        "brightness_range": ({int(v_min)}, {int(v_max)})\n'
            output += f'    }},\n'
        
        output += "}"
        
        print(output)
        print("=" * 60)
        
        # Save to file
        with open("trained_materials.txt", "w") as f:
            f.write(output)
        print("\n✓ Saved to trained_materials.txt")
        print("Copy this content to config.py under MATERIAL_TYPES")
        break

camera.stop()
cv2.destroyAllWindows()
print("\nDone!")
