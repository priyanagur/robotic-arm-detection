"""
Simple test script to verify imports work correctly
"""

print("Testing imports...")

try:
    import numpy as np
    print("✓ numpy imported successfully - version:", np.__version__)
except Exception as e:
    print("✗ numpy import failed:", e)

try:
    import cv2
    print("✓ opencv imported successfully - version:", cv2.__version__)
except Exception as e:
    print("✗ opencv import failed:", e)

try:
    import serial
    print("✓ pyserial imported successfully")
except Exception as e:
    print("✗ pyserial import failed:", e)

print("\nAll basic imports tested!")
