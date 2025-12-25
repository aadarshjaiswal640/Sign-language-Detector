"""
Script to extract number hand signs from the reference image and save them as separate files
"""
import cv2
import numpy as np
import os

# Create directory for number signs if it doesn't exist
os.makedirs('static/images/number_signs', exist_ok=True)

# Get the path of the reference image
# For this example, we would need to download the image or use an existing one
reference_image_path = 'attached_assets/image_1745753829028.png'

# Check if the reference image exists
if not os.path.exists(reference_image_path):
    print(f"Reference image not found at {reference_image_path}")
    exit(1)

# Read the reference image
reference_image = cv2.imread(reference_image_path)
if reference_image is None:
    print(f"Failed to read image from {reference_image_path}")
    exit(1)

# Calculate the size of each hand sign image (assuming 2 rows of 5 images)
height, width, _ = reference_image.shape
hand_height = height // 2
hand_width = width // 5

# Create a list of hand sign names
hand_signs = [
    'one', 'two', 'three', 'four', 'five',
    'six', 'seven', 'eight', 'nine', 'ten'
]

# Extract and save each hand sign
for i in range(10):
    row = i // 5
    col = i % 5
    
    y_start = row * hand_height
    y_end = (row + 1) * hand_height
    x_start = col * hand_width
    x_end = (col + 1) * hand_width
    
    # Extract the hand sign
    hand_sign = reference_image[y_start:y_end, x_start:x_end]
    
    # Save the hand sign
    output_path = f'static/images/number_signs/{hand_signs[i]}.jpg'
    cv2.imwrite(output_path, hand_sign)
    print(f"Saved {hand_signs[i]} hand sign to {output_path}")

print("All hand signs extracted successfully!")