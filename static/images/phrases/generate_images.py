"""
Script to generate placeholder images for ASL phrase signs.
This script creates simple text-based images for ASL phrases
that will be used for reference until actual ASL sign images
can be provided.
"""

import os
import cv2
import numpy as np

def create_placeholder_image(text, filename, width=300, height=300):
    """Create a simple placeholder image with the phrase text."""
    # Create a blank image with dark background
    img = np.ones((height, width, 3), dtype=np.uint8) * 40  # Dark background
    
    # Add a very simple hand outline - just a pentagon shape
    hand_points = np.array([
        [width//2, height//4],            # Top point
        [width//2 - 50, height//2],       # Left point
        [width//2 - 30, height*3//4],     # Bottom left
        [width//2 + 30, height*3//4],     # Bottom right
        [width//2 + 50, height//2],       # Right point
    ], np.int32)
    hand_points = hand_points.reshape((-1, 1, 2))
    cv2.fillPoly(img, [hand_points], (70, 70, 70))  # Slightly lighter gray
    cv2.polylines(img, [hand_points], True, (120, 120, 120), 2)
    
    # Add text
    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = 0.8
    thickness = 2
    text_color = (240, 240, 240)  # Light text
    
    # Get text size to center it
    text_size = cv2.getTextSize(text, font, font_scale, thickness)[0]
    text_x = (width - text_size[0]) // 2
    text_y = height - 20  # Bottom with some padding
    
    cv2.putText(img, text, (text_x, text_y), font, font_scale, 
                text_color, thickness, cv2.LINE_AA)
    
    # Add "ASL Sign" at the top
    header = "ASL Sign"
    header_size = cv2.getTextSize(header, font, 0.7, 1)[0]
    header_x = (width - header_size[0]) // 2
    cv2.putText(img, header, (header_x, 30), font, 0.7, 
                (180, 180, 180), 1, cv2.LINE_AA)
    
    # Save the image
    cv2.imwrite(filename, img)
    print(f"Created placeholder image: {filename}")

def main():
    """Generate all placeholder images for ASL phrases."""
    phrases = {
        "hello.jpg": "Hello",
        "thank_you.jpg": "Thank You",
        "sorry.jpg": "Sorry",
        "please.jpg": "Please",
        "yes.jpg": "Yes", 
        "no.jpg": "No",
        "i_love_you.jpg": "I Love You",
        "how_are_you.jpg": "How Are You?",
        "help.jpg": "Help",
        "goodbye.jpg": "Goodbye"
    }
    
    # Ensure the directory exists
    os.makedirs(os.path.dirname(__file__), exist_ok=True)
    
    # Create images for each phrase
    for filename, text in phrases.items():
        filepath = os.path.join(os.path.dirname(__file__), filename)
        create_placeholder_image(text, filepath)

if __name__ == "__main__":
    main()