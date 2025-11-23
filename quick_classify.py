#!/usr/bin/env python3
"""Quick classification script - copies images based on classification dict."""
import shutil
from pathlib import Path

# Classification dictionary: image number -> "holding" or "not_holding"
classifications = {
    # Will be filled in as I classify
}

def apply_classifications():
    base = Path("EgoDexter/data/Desk")
    stats = {"holding": 0, "not_holding": 0}

    for img_num, classification in sorted(classifications.items()):
        filename = f"image_{img_num:05d}_color.png"
        src = base / "color" / filename

        if classification == "holding":
            dest = base / "color_labeled" / "holding_object" / filename
            stats["holding"] += 1
        else:
            dest = base / "color_labeled" / "not_holding_object" / filename
            stats["not_holding"] += 1

        shutil.copy2(src, dest)
        symbol = "✓" if classification == "holding" else "○"
        print(f"{symbol} {img_num:05d} -> {classification}")

    print(f"\nTotal: {stats['holding']} holding, {stats['not_holding']} not holding")

if __name__ == "__main__":
    apply_classifications()
