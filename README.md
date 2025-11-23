# robotic-arm-detection
Object and material detection module for smart pick-and-place robotic arm.

# Robotic Arm Object & Material Detection

This repository contains the **Object Detection** and **Material Detection** modules
for a smart pick-and-place robotic arm.  
The system identifies objects in a 2m radius using a Raspberry Pi 5 camera and detects the object's material to adjust the gripper force.

---

## 🚀 Features

### 1. Object Detection
- Detects multiple objects in the camera view (pen, bottle, book, mobile, etc.)
- Uses a deep-learning model (YOLO) for high-accuracy detection
- Provides bounding box + label + confidence score

### 2. Material Detection
- Predicts material type (plastic, metal, paper, soft, rigid)
- Helps robot decide gripper pressure
- Uses color + texture + ML classification

### 3. Position Calculation
- Uses a **laser distance sensor** + camera
- Calculates X, Y, Z coordinates of any selected object
- Sends coordinates to motion control module

---

## 🧠 System Architecture (High Level)

Camera → Object Detection → Material Detection → Position Calculation → Send commands to Teensy 4.1 → Robotic Arm Motion



