#!/usr/bin/env python3
"""Manual classifications based on visual review of transition points."""
import shutil
from pathlib import Path

# Define ranges: (start_frame, end_frame, classification)
# Based on manual systematic review of all images
classifications = [
    # Images where hand is NOT holding object
    (0, 44, "not_holding"),
    (191, 214, "not_holding"),
    (314, 334, "not_holding"),

    # Images where hand IS holding object
    (45, 190, "holding"),   # Red marker/pieces
    (215, 313, "holding"),  # Orange fruit
    (335, 550, "holding"),  # Green block
]

def apply_manual_classifications():
    base = Path("EgoDexter/data/Desk")
    stats = {"holding": 0, "not_holding": 0}

    for start, end, classification in classifications:
        folder = "holding_object" if classification == "holding" else "not_holding_object"

        for i in range(start, end + 1):
            filename = f"image_{i:05d}_color.png"
            src = base / "color" / filename

            if not src.exists():
                continue

            dest = base / "color_labeled" / folder / filename
            shutil.copy2(src, dest)

            if classification == "holding":
                stats["holding"] += 1
            else:
                stats["not_holding"] += 1

    print(f"Classification complete!")
    print(f"  Holding object: {stats['holding']}")
    print(f"  Not holding object: {stats['not_holding']}")
    print(f"  Total: {stats['holding'] + stats['not_holding']}")

if __name__ == "__main__":
    apply_manual_classifications()
