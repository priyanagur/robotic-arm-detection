# Fixing Material Detection - Quick Guide

## Problem
You showed different materials (cloth, metal, plastic, water, wood) but everything was classified as PLASTIC.

## Solution
I've updated the system with:
1. ✓ Better material detection algorithm
2. ✓ Added CLOTH and WATER detection
3. ✓ Improved classification using brightness + texture + color
4. ✓ Created calibration tool

## 🚀 Test the Improved Detection

**Restart your test:**
```powershell
# Stop current test (Ctrl+C if running)
python simple_test.py
```

You should now see better classification!

## 🎨 New Materials Detected

- **METAL** - Gray/silver, high texture (reflective/rough)
- **PLASTIC** - Bright colors, smooth texture
- **WOOD** - Brown/tan, medium texture (grain visible)
- **CLOTH** - Various colors, fabric texture
- **WATER** - Blue/cyan, very smooth (reflective)

## 🎛️ Calibrate for Your Specific Objects

If detection is still not accurate, run the calibration tool:

```powershell
python material_calibration.py
```

**How to use:**
1. Place ONE object in center of frame
2. Press 'm' to select material type
3. Adjust sliders until mask shows only your object
4. Check "Measured Roughness" matches texture threshold
5. Press 's' to save settings
6. Copy settings to config.py

**Sliders:**
- **Hue Min/Max** - Color range (0-180)
- **Sat Min/Max** - Color intensity (0-255)
- **Val Min/Max** - Brightness (0-255)
- **Texture x100** - Surface roughness

## 📋 Quick Calibration Tips

### For METAL objects:
- Low saturation (0-50)
- Medium brightness (50-200)
- High texture (0.7-0.9)

### For PLASTIC objects:
- Low saturation (0-80)
- High brightness (100-255)
- Low texture (0.2-0.4)

### For WOOD objects:
- Brown hues (5-30)
- Medium saturation (30-200)
- Medium texture (0.4-0.6)

### For CLOTH objects:
- Variable hues
- Low-medium saturation (10-150)
- Medium texture (0.3-0.5)

### For WATER/GLASS:
- Blue hues (85-130) for water
- Low saturation for glass
- Very low texture (0.1-0.2)

## ✅ Testing Results

The system now uses:
- **30% Color matching** - HSV color range
- **40% Texture matching** - Surface roughness
- **30% Brightness matching** - Light/dark

This gives better differentiation between materials!

## 🔧 Manual Override

If you know exact color values for your objects, edit `config.py`:

```python
MATERIAL_TYPES = {
    "metal": {
        "color_range": ([0, 0, 50], [180, 50, 200]),
        "texture_threshold": 0.8,
        "brightness_range": (50, 200)
    },
    # ... add your values
}
```

---

**Try the simple_test.py again - it should now properly distinguish between different materials!**
