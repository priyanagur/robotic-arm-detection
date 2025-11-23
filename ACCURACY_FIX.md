# Getting Accurate Results - Quick Fix

## Problem
The system is detecting too many objects and classifying everything as PLASTIC.

## Solution: Train It For YOUR Objects

### Step 1: Run the Material Trainer

```powershell
python train_materials.py
```

### Step 2: Train Each Material

1. **Place a METAL object** in the green box
   - Press `1` (captures metal sample)
   - Press `1` again 2-3 more times from different angles
   
2. **Place a PLASTIC object** in the green box  
   - Press `2` several times
   
3. **Place a WOOD object** in the green box
   - Press `3` several times

4. **Place CLOTH/FABRIC** in the green box
   - Press `4` several times

5. **Place WATER or glass** in the green box
   - Press `5` several times

6. **Press `s`** to save your training

### Step 3: Update config.py

1. Open the generated file `trained_materials.txt`
2. Copy the MATERIAL_TYPES section
3. Replace the existing MATERIAL_TYPES in `config.py`
4. Save config.py

### Step 4: Test Again

```powershell
python simple_test.py
```

Now it should recognize YOUR specific materials accurately!

## Tips for Better Accuracy

### 1. Fix Too Many Detections

If detecting too many objects (background noise), edit `config.py`:

```python
# Increase this to ignore small objects
MIN_OBJECT_AREA = 2000  # Was 500, now higher = fewer detections
```

### 2. Use Plain Background

- Place objects on **white paper** or **black cloth**
- Remove clutter from background
- Only show ONE object at a time when testing

### 3. Improve Lighting

- Use **bright, even lighting**
- Avoid shadows
- No direct sunlight (causes glare)

### 4. Train More Samples

- Take 5-10 samples of each material
- Capture from different angles
- Include different examples (e.g., different metals)

## Quick Settings for Common Issues

### Everything Detected as PLASTIC

```python
# In config.py, make detection more strict:
MIN_OBJECT_AREA = 3000
MIN_ASPECT_RATIO = 0.3
MAX_ASPECT_RATIO = 3.0
```

### Missing Real Objects

```python
# Make detection more sensitive:
MIN_OBJECT_AREA = 1000
```

### Detecting Background/Shadows

- Use plain white/black background
- Improve lighting
- Increase MIN_OBJECT_AREA

## Expected Results After Training

**Before:**
```
Frame 1: Detected 15 objects
  OBJECT: PLASTIC (85%)
  OBJECT: PLASTIC (82%)
  OBJECT: PLASTIC (91%)
  ...
```

**After Training:**
```
Frame 1: Detected 3 objects
  OBJECT: METAL (92%)
  OBJECT: PLASTIC (88%)
  OBJECT: WOOD (85%)
```

## Still Not Accurate?

Try this sequence:

1. **Use white paper as background**
2. **Place ONE object only**
3. **Run:** `python train_materials.py`
4. **Train that ONE object** (press number 5 times)
5. **Move to next material**
6. **Save and test**

The system learns from YOUR actual objects and lighting!
