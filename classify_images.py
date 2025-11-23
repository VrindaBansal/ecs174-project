#!/usr/bin/env python3
"""
Image classifier for EgoDexter dataset.
Classifies images as "holding object" or "not holding object" using vision AI.
"""

import os
import shutil
import json
from pathlib import Path
import base64
from typing import Literal
import anthropic

def encode_image_to_base64(image_path: str) -> str:
    """Encode image to base64 string."""
    with open(image_path, "rb") as image_file:
        return base64.standard_b64encode(image_file.read()).decode("utf-8")

def classify_image(client: anthropic.Anthropic, image_path: str) -> Literal["holding_object", "not_holding_object"]:
    """
    Classify a single image using Claude's vision API.

    Args:
        client: Anthropic API client
        image_path: Path to the image file

    Returns:
        Classification: "holding_object" or "not_holding_object"
    """
    # Read and encode the image
    with open(image_path, "rb") as image_file:
        image_data = base64.standard_b64encode(image_file.read()).decode("utf-8")

    # Determine image format
    ext = Path(image_path).suffix.lower()
    media_type_map = {
        '.png': 'image/png',
        '.jpg': 'image/jpeg',
        '.jpeg': 'image/jpeg'
    }
    media_type = media_type_map.get(ext, 'image/png')

    # Create message with vision
    message = client.messages.create(
        model="claude-3-5-sonnet-20241022",
        max_tokens=100,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": media_type,
                            "data": image_data,
                        },
                    },
                    {
                        "type": "text",
                        "text": """Look at this egocentric image showing a hand. Is the hand holding or grasping any object?

Respond with ONLY ONE WORD:
- "holding" if the hand is holding, grasping, touching, or manipulating any object
- "not_holding" if the hand is visible but not holding anything, or if no hand is clearly visible

One word only:"""
                    }
                ],
            }
        ],
    )

    # Parse response
    response_text = message.content[0].text.strip().lower()

    # Map response to folder name
    if "holding" in response_text and "not" not in response_text:
        return "holding_object"
    else:
        return "not_holding_object"

def process_sequence(client: anthropic.Anthropic, sequence_name: str, data_dir: Path, log_file):
    """
    Process all images in a sequence.

    Args:
        client: Anthropic API client
        sequence_name: Name of the sequence (Desk, Fruits, Kitchen, Rotunda)
        data_dir: Base data directory
        log_file: File handle for logging
    """
    sequence_path = data_dir / sequence_name
    color_path = sequence_path / "color"
    output_path = sequence_path / "color_labeled"

    # Get all PNG files
    image_files = sorted(color_path.glob("*.png"))
    total = len(image_files)

    print(f"\n{'='*60}")
    print(f"Processing {sequence_name} sequence: {total} images")
    print(f"{'='*60}")

    holding_count = 0
    not_holding_count = 0

    for idx, image_file in enumerate(image_files, 1):
        try:
            # Classify the image
            classification = classify_image(client, str(image_file))

            # Copy to appropriate folder
            dest_folder = output_path / classification
            dest_path = dest_folder / image_file.name
            shutil.copy2(image_file, dest_path)

            # Update counts
            if classification == "holding_object":
                holding_count += 1
                symbol = "✓"
            else:
                not_holding_count += 1
                symbol = "○"

            # Log the result
            log_entry = {
                "sequence": sequence_name,
                "image": image_file.name,
                "classification": classification
            }
            log_file.write(json.dumps(log_entry) + "\n")

            # Print progress
            print(f"[{idx:3d}/{total}] {symbol} {image_file.name} -> {classification}")

        except Exception as e:
            print(f"[{idx:3d}/{total}] ✗ ERROR processing {image_file.name}: {e}")
            log_file.write(json.dumps({
                "sequence": sequence_name,
                "image": image_file.name,
                "error": str(e)
            }) + "\n")

    print(f"\n{sequence_name} Summary:")
    print(f"  Holding object: {holding_count}")
    print(f"  Not holding object: {not_holding_count}")
    print(f"  Total: {total}")

def main():
    """Main function to process all sequences."""
    # Check for API key
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("ERROR: ANTHROPIC_API_KEY environment variable not set.")
        print("Please set your API key:")
        print("  export ANTHROPIC_API_KEY='your-api-key-here'")
        return

    # Initialize client
    client = anthropic.Anthropic(api_key=api_key)

    # Set up paths
    data_dir = Path("EgoDexter/data")
    sequences = ["Desk", "Fruits", "Kitchen", "Rotunda"]

    # Create log file
    with open("classification_log.jsonl", "w") as log_file:
        print("Starting image classification...")
        print("This will take some time as each image is analyzed by AI.")

        # Process each sequence
        for sequence in sequences:
            process_sequence(client, sequence, data_dir, log_file)

        print("\n" + "="*60)
        print("All sequences processed!")
        print("="*60)
        print(f"\nResults saved to:")
        for sequence in sequences:
            print(f"  EgoDexter/data/{sequence}/color_labeled/")
        print(f"\nClassification log: classification_log.jsonl")

if __name__ == "__main__":
    main()
