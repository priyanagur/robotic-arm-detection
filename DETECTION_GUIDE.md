# Object Detection Accuracy Guide

## The Problem You're Experiencing

The original code used **Haar Cascades** which is designed for **face detection only**, not general objects. That's why detection wasn't accurate.

## New Detection Methods

I've upgraded the system with **3 detection methods**:

### 1. **Contour Detection** (DEFAULT - Best for most cases)
- Detects objects based on edges and shapes
- Works well with objects on contrasting backgrounds
- **Use when:** Objects have clear boundaries and different colors from background

### 2. **Background Subtraction**
- Detects moving objects
- **Use when:** Objects are moving and background is static

### 3. **Color-Based Detection**
- Detects colorful objects
- **Use when:** Objects have distinct colors

## Quick Fix - Try Now!

The system is now using **contour detection** by default. Restart your program:

```powershell
# Stop current program (Ctrl+C in terminal)
python main_controller.py
```

## Improving Detection Accuracy

### Step 1: Use the Interactive Tuner

Run this to adjust detection parameters in real-time:

```powershell
python detection_tuner.py
```

**What it does:**
- Shows original camera feed
- Shows processed detection
- Provides sliders to adjust sensitivity
- Counts detected objects
- Press 's' to save settings

**Adjust these sliders:**
- **Blur**: Noise reduction (start: 5)
- **Block Size**: Edge detection sensitivity (start: 11)
- **C Value**: Threshold adjustment (start: 2)
- **Min Area**: Minimum object size in pixels (start: 500)
- **Morph Size**: Shape cleanup (start: 5)

### Step 2: Optimize Your Setup

**Lighting:**
- ✓ Good, even lighting is crucial
- ✓ Avoid shadows and glare
- ✓ Use diffuse lighting if possible

**Background:**
- ✓ Use a plain, contrasting background
- ✓ Solid color works best (black, white, or colored mat)
- ✗ Avoid cluttered or patterned backgrounds

**Camera Position:**
- ✓ Mount camera at consistent angle
- ✓ Ensure objects are in focus
- ✓ Keep objects centered in frame

**Object Characteristics:**
- ✓ Objects with clear edges work best
- ✓ Contrasting colors from background
- ✓ Avoid transparent or reflective objects

### Step 3: Switch Detection Methods (if needed)

Edit `config.py` and change:

```python
# For stationary objects with clear edges (most common)
DETECTION_MODEL = "contour"

# For moving objects
DETECTION_MODEL = "background"

# For colorful objects
DETECTION_MODEL = "color"
```

### Step 4: Adjust Specific Parameters

Edit `config.py`:

```python
# Make detection more sensitive (detects smaller objects)
MIN_OBJECT_AREA = 300  # Lower = more sensitive

# Make detection less sensitive (ignores small noise)
MIN_OBJECT_AREA = 1000  # Higher = less sensitive

# Adjust aspect ratio (object shape)
MIN_ASPECT_RATIO = 0.1  # Allow thinner objects
MAX_ASPECT_RATIO = 10.0  # Allow wider objects
```

## Advanced: Add Custom Detection

### For Specific Colored Objects

Edit `camera_module.py` in the `_detect_by_color` method:

```python
# Example: Detect RED objects
lower_red = np.array([0, 120, 70])
upper_red = np.array([10, 255, 255])
mask1 = cv2.inRange(hsv, lower_red, upper_red)

# Red wraps around in HSV
lower_red2 = np.array([170, 120, 70])
upper_red2 = np.array([180, 255, 255])
mask2 = cv2.inRange(hsv, lower_red2, upper_red2)

mask = mask1 + mask2
```

**Common Color Ranges (HSV):**
- Red: [0-10, 120-255, 70-255] and [170-180, 120-255, 70-255]
- Green: [40-80, 120-255, 70-255]
- Blue: [100-130, 120-255, 70-255]
- Yellow: [20-40, 120-255, 70-255]

## Troubleshooting

### Too Many False Detections
**Solution:**
- Increase `MIN_OBJECT_AREA` in config.py
- Use cleaner background
- Adjust `C Value` in tuner (increase)

### Missing Objects
**Solution:**
- Decrease `MIN_OBJECT_AREA`
- Improve lighting
- Adjust `C Value` in tuner (decrease)
- Check if object has enough contrast with background

### Flickering Detections
**Solution:**
- Increase blur size
- Increase morph size
- Ensure stable lighting

### Objects Merged Together
**Solution:**
- Ensure objects have space between them
- Decrease morph size
- Use background subtraction method

## Testing Checklist

- [ ] Run detection_tuner.py
- [ ] Place object on plain background
- [ ] Adjust lighting to avoid shadows
- [ ] Tune parameters until object detected consistently
- [ ] Press 's' to save settings
- [ ] Update config.py with saved values
- [ ] Test with main_controller.py

## Quick Test

Place a **dark object on white paper** or **white object on dark surface**, then run:

```powershell
python main_controller.py
```

You should see a green bounding box around the object!
