# Object Recognition Setup Guide

## Quick Start (No Model Files Needed)

The system will work **without** model files - it will just show "OBJECT" for the object name instead of specific names like "phone" or "cup".

### Current Output:
```
#1: OBJECT (PLASTIC 85%)
```

### With Model Files:
```
#1: CELL PHONE (PLASTIC 85%)
#2: CUP (PLASTIC 72%)
#3: PERSON (CLOTH 68%)
```

## Enable Object Recognition (Optional)

To get specific object names (phone, cup, person, etc.), download the MobileNet-SSD model:

### Step 1: Create models directory
```powershell
mkdir models
cd models
```

### Step 2: Download MobileNet-SSD files

**Option A: Direct Download**
1. Download these two files:
   - https://raw.githubusercontent.com/chuanqi305/MobileNet-SSD/master/MobileNetSSD_deploy.prototxt
   - https://drive.google.com/file/d/0B3gersZ2cHIxRm5PMWRoTkdHdHc/view (MobileNetSSD_deploy.caffemodel)

2. Save them in the `models/` folder:
   ```
   robotic-arm-detection/
   └── models/
       ├── MobileNetSSD_deploy.prototxt
       └── MobileNetSSD_deploy.caffemodel
   ```

**Option B: Using wget (if available)**
```powershell
# In models directory
wget https://raw.githubusercontent.com/chuanqi305/MobileNet-SSD/master/MobileNetSSD_deploy.prototxt

# The caffemodel is ~23MB, download from Google Drive manually
```

### Step 3: Test it
```powershell
cd ..
python simple_test.py
```

You should now see specific object names!

## Detectable Objects (80 types)

The MobileNet-SSD model can detect:

**People & Animals:**
person, bird, cat, dog, horse, sheep, cow, elephant, bear, zebra, giraffe

**Vehicles:**
bicycle, car, motorcycle, airplane, bus, train, truck, boat

**Indoor Objects:**
bottle, wine glass, cup, fork, knife, spoon, bowl, chair, couch, potted plant, bed, dining table, toilet, tv, laptop, mouse, remote, keyboard, cell phone, microwave, oven, toaster, sink, refrigerator, book, clock, vase, scissors, teddy bear, hair drier, toothbrush

**Outdoor Objects:**
traffic light, fire hydrant, stop sign, parking meter, bench

**Sports:**
frisbee, skis, snowboard, sports ball, kite, baseball bat, baseball glove, skateboard, surfboard, tennis racket

**Food:**
banana, apple, sandwich, orange, broccoli, carrot, hot dog, pizza, donut, cake

**Accessories:**
backpack, umbrella, handbag, tie, suitcase

## Troubleshooting

### Model not loading
Check if files exist:
```powershell
dir models
```

Should show:
- MobileNetSSD_deploy.prototxt
- MobileNetSSD_deploy.caffemodel

### Still showing "OBJECT"
- Restart the program after adding model files
- Check console for any error messages
- Verify model files are not corrupted (caffemodel should be ~23MB)

### Wrong object names
- Model works best with common objects
- Ensure good lighting and object is clearly visible
- Try repositioning camera for better angle

## Performance on Raspberry Pi

MobileNet-SSD is optimized for embedded devices:
- **Speed:** ~15-20 FPS on Raspberry Pi 4
- **Accuracy:** 70-90% for common objects
- **Memory:** ~50MB

For faster performance, use contour detection only (skip object recognition).

## Advanced: Use YOLO Instead

For better accuracy (but slower):

1. Download YOLOv3-tiny:
```bash
cd models
wget https://pjreddie.com/media/files/yolov3-tiny.weights
wget https://raw.githubusercontent.com/pjreddie/darknet/master/cfg/yolov3-tiny.cfg
```

2. Change in code:
```python
object_recognizer = ObjectRecognizer(model_type="yolo")
```

## Current Status

Your system is **working without model files**. It shows:
- ✓ Object detection (finds objects)
- ✓ Material type (METAL, PLASTIC, WOOD, CLOTH, WATER)
- ⚠ Object name (shows "OBJECT" - needs model files for specific names)

To enable specific object names, follow Step 1-3 above!
