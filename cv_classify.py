#!/usr/bin/env python3
"""
Computer vision-based classification using OpenCV.
Detects objects in hand by analyzing color/motion changes.
"""
import cv2
import numpy as np
import shutil
from pathlib import Path

def has_object_in_hand(img_path, prev_img_path=None):
    """
    Determine if hand is holding an object using color analysis.

    Strategy: Look for bright, saturated objects in the UPPER part of hand region.
    Objects held in hand appear in upper-center, not lower part (where desk objects sit).
    """
    img = cv2.imread(str(img_path))
    if img is None:
        return None

    # Convert to HSV for better color detection
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

    # Define UPPER hand region where held objects appear (not desk surface)
    h, w = img.shape[:2]
    # Focus on upper-mid region: this is where hand holds objects, not desk surface
    upper_hand_region = hsv[int(h*0.25):int(h*0.6), int(w*0.3):int(w*0.7)]

    # Detect vibrant object colors (orange, green, red)
    # Orange (fruit): H~10-20, high S, high V
    # Green (block): H~60-90, high S, mid-high V
    # Red (marker): H~0-10 or 170-180, high S, high V

    # High saturation + high value = bright colorful object
    saturation = upper_hand_region[:,:,1]
    value = upper_hand_region[:,:,2]

    # Object detection: high saturation AND high brightness
    object_mask = (saturation > 120) & (value > 100)

    # Calculate percentage
    total_pixels = upper_hand_region.shape[0] * upper_hand_region.shape[1]
    object_pixels = np.sum(object_mask)
    object_ratio = object_pixels / total_pixels

    # If >8% of upper hand region has bright saturated colors, holding object
    # Higher threshold to avoid false positives from desk objects
    return object_ratio > 0.08

def classify_desk_sequence():
    """Classify all images in Desk sequence."""
    base = Path("EgoDexter/data/Desk")
    color_dir = base / "color"

    # Get all images
    images = sorted(color_dir.glob("*.png"))

    stats = {"holding": 0, "not_holding": 0}

    print(f"Classifying {len(images)} images using computer vision...")
    print("=" * 60)

    for i, img_path in enumerate(images):
        img_num = int(img_path.stem.split('_')[1])

        # Classify
        has_object = has_object_in_hand(str(img_path))

        if has_object is None:
            print(f"✗ ERROR: Could not read {img_path.name}")
            continue

        # Determine destination
        if has_object:
            dest_folder = "holding_object"
            stats["holding"] += 1
            symbol = "✓"
        else:
            dest_folder = "not_holding_object"
            stats["not_holding"] += 1
            symbol = "○"

        # Copy to destination
        dest = base / "color_labeled" / dest_folder / img_path.name
        shutil.copy2(img_path, dest)

        # Print progress every 25 images
        if (i + 1) % 25 == 0 or i == 0:
            print(f"[{i+1:3d}/{len(images)}] {symbol} {img_path.name} -> {dest_folder}")

    print("=" * 60)
    print(f"\nResults:")
    print(f"  Holding object:     {stats['holding']}")
    print(f"  Not holding object: {stats['not_holding']}")
    print(f"  Total:              {len(images)}")
    print(f"\nImages copied to: EgoDexter/data/Desk/color_labeled/")

if __name__ == "__main__":
    try:
        import cv2
        classify_desk_sequence()
    except ImportError:
        print("ERROR: OpenCV not installed.")
        print("Install with: pip install opencv-python")
        print("Or: venv/bin/pip install opencv-python")
