#!/usr/bin/env python3
"""
Manual classification helper script.
Copies images to labeled folders based on a classification dictionary.
"""

import shutil
import json
from pathlib import Path

def apply_classifications(classifications_file: str):
    """
    Apply classifications from a JSON file.

    Expected format:
    {
        "Desk/image_00000_color.png": "holding_object",
        "Desk/image_00001_color.png": "not_holding_object",
        ...
    }
    """
    with open(classifications_file, 'r') as f:
        classifications = json.load(f)

    base_dir = Path("EgoDexter/data")
    stats = {
        "Desk": {"holding": 0, "not_holding": 0},
        "Fruits": {"holding": 0, "not_holding": 0},
        "Kitchen": {"holding": 0, "not_holding": 0},
        "Rotunda": {"holding": 0, "not_holding": 0}
    }

    for img_path, classification in classifications.items():
        sequence, filename = img_path.split('/')

        # Source path
        src = base_dir / sequence / "color" / filename

        # Destination path
        dest = base_dir / sequence / "color_labeled" / classification / filename

        # Copy file
        shutil.copy2(src, dest)

        # Update stats
        if classification == "holding_object":
            stats[sequence]["holding"] += 1
        else:
            stats[sequence]["not_holding"] += 1

        print(f"✓ {img_path} -> {classification}")

    # Print summary
    print("\n" + "="*60)
    print("Classification Summary:")
    print("="*60)
    for sequence, counts in stats.items():
        total = counts["holding"] + counts["not_holding"]
        if total > 0:
            print(f"{sequence}:")
            print(f"  Holding object: {counts['holding']}")
            print(f"  Not holding object: {counts['not_holding']}")
            print(f"  Total: {total}")

if __name__ == "__main__":
    import sys
    if len(sys.argv) != 2:
        print("Usage: python3 manual_classify.py <classifications.json>")
        sys.exit(1)

    apply_classifications(sys.argv[1])
