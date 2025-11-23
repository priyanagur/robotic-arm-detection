# Quick Start Guide - Windows Development

## Installation Complete! ✓

All dependencies have been successfully installed:
- ✓ numpy 2.3.5
- ✓ opencv-python 4.12.0.88  
- ✓ pyserial 3.5

## Important Notes for Windows Users

The code has been configured to automatically detect your operating system:
- **Windows**: Uses USB Camera (webcam)
- **Raspberry Pi/Linux**: Can use Pi Camera Module or USB Camera

## Testing on Windows (No Teensy Required)

You can test the vision system on Windows without the Teensy connected:

```powershell
python main_controller.py
```

**What happens:**
- Opens camera feed (USB webcam)
- Detects objects in real-time
- Shows material detection
- Calculates 3D positions  
- Attempts to connect to Teensy (will warn if not found, but continues)

**Keyboard Controls:**
- `q` - Quit
- `s` - Send detection to robot (if Teensy connected)
- `p` - Pick and place (if Teensy connected)
- `h` - Home robot (if Teensy connected)
- `c` - Capture screenshot

## Deploying to Raspberry Pi

### 1. Transfer Files
```bash
# From Windows, copy entire folder to Raspberry Pi
scp -r "d:\My Projects\robotic-arm-detection" pi@raspberrypi.local:~/
```

### 2. Install on Raspberry Pi
```bash
ssh pi@raspberrypi.local
cd ~/robotic-arm-detection

# Install system dependencies
sudo apt-get update
sudo apt-get install -y python3-pip python3-opencv libcamera-dev

# Install Python packages
pip3 install -r requirements.txt

# For Raspberry Pi Camera Module
pip3 install picamera2

# Set serial permissions
sudo usermod -a -G dialout $USER
# Logout and login again
```

### 3. Enable Pi Camera
```bash
sudo raspi-config
# Navigate to: Interface Options > Camera > Enable
sudo reboot
```

### 4. Run on Raspberry Pi
```bash
python3 main_controller.py
```

## Configuration

Edit `config.py` to customize:

### Teensy Serial Port
```python
TEENSY_PORT = "COM3"  # Windows
TEENSY_PORT = "/dev/ttyACM0"  # Raspberry Pi
```

### Camera Settings
```python
CAMERA_WIDTH = 640
CAMERA_HEIGHT = 480
```

### Material Detection
Adjust color ranges for your objects:
```python
MATERIAL_TYPES = {
    "metal": {
        "color_range": ([90, 50, 50], [130, 255, 255]),
        "texture_threshold": 0.7
    },
    # Add your materials here
}
```

### Position Calibration  
Measure and update these values:
```python
CAMERA_TO_ARM_OFFSET = {
    "x": 100,  # mm from camera to robot base
    "y": 50,
    "z": 200
}

KNOWN_OBJECT_WIDTH = 50  # mm (for distance calculation)
```

## Troubleshooting

### Issue: pip commands fail
**Solution:** Use `python -m pip` instead of `pip`
```powershell
python -m pip install <package>
```

### Issue: Camera not detected
**Windows:**
```powershell
# Check available cameras
python
>>> import cv2
>>> cv2.VideoCapture(0).isOpened()
```

**Raspberry Pi:**
```bash
libcamera-hello  # Test Pi Camera
v4l2-ctl --list-devices  # List USB cameras
```

### Issue: Teensy not found
- Check USB connection
- Verify port in config.py
- Windows: Use Device Manager to find COM port
- Linux: `ls /dev/ttyACM*`

## Next Steps

1. ✅ Test vision system on Windows
2. ⏳ Connect Teensy 4.1 with Arduino code
3. ⏳ Calibrate camera position
4. ⏳ Deploy to Raspberry Pi
5. ⏳ Test full system with robotic arm

## Need Help?

Check the logs: `./robotic_arm.log`  
Enable debug mode in `config.py`: `DEBUG_MODE = True`
