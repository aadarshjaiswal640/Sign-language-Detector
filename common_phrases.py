"""
Contains information about common ASL phrases with their reference images.
This module stores phrases directly in code instead of using a database.
"""
import logging
import os

logger = logging.getLogger(__name__)

# Define common phrases with their images and descriptions
# Using number hand signs (1-10) for simplicity
COMMON_PHRASES = [
    {
        "id": "hello",
        "name": "Hello",
        "description": "The sign for 'hello' is made by extending your fingers and thumb, then waving with your palm facing out.",
        "image_path": "/static/images/number_signs/one.jpg",
        "sign_pattern": ["H", "E", "L", "L", "O"]  # Simple pattern for matching
    },
    {
        "id": "thank_you",
        "name": "Thank You",
        "description": "To sign 'thank you', touch your lips with your fingertips of your dominant hand, then move your hand forward and slightly down in the direction of the person you're thanking.",
        "image_path": "/static/images/number_signs/two.jpg",
        "sign_pattern": ["T", "H", "A", "N", "K", "Y", "O", "U"]
    },
    {
        "id": "sorry",
        "name": "Sorry",
        "description": "The sign for 'sorry' is made by making a fist with your dominant hand and rotating it in a circular motion over your heart.",
        "image_path": "/static/images/number_signs/three.jpg",
        "sign_pattern": ["S", "O", "R", "R", "Y"]
    },
    {
        "id": "please",
        "name": "Please",
        "description": "To sign 'please', rub your flattened hand in a circular motion on your chest.",
        "image_path": "/static/images/number_signs/four.jpg",
        "sign_pattern": ["P", "L", "E", "A", "S", "E"]
    },
    {
        "id": "yes",
        "name": "Yes",
        "description": "The sign for 'yes' is like nodding your head, but with your hand. Make a fist and move it up and down.",
        "image_path": "/static/images/number_signs/five.jpg",
        "sign_pattern": ["Y", "E", "S"]
    },
    {
        "id": "no",
        "name": "No",
        "description": "The sign for 'no' uses your thumb, index and middle fingers. Touch them together while moving them out and away from your body.",
        "image_path": "/static/images/number_signs/six.jpg",
        "sign_pattern": ["N", "O"]
    },
    {
        "id": "i_love_you",
        "name": "I Love You",
        "description": "The 'I love you' sign combines the letters I, L and Y. Extend your thumb, index finger and pinky, while keeping your ring and middle fingers folded down.",
        "image_path": "/static/images/number_signs/seven.jpg",
        "sign_pattern": ["I", "L", "O", "V", "E", "Y", "O", "U"]
    },
    {
        "id": "how_are_you",
        "name": "How Are You?",
        "description": "To sign 'how are you', place your palms upward and shrug your shoulders slightly, with a questioning expression.",
        "image_path": "/static/images/number_signs/eight.jpg",
        "sign_pattern": ["H", "O", "W", "A", "R", "E", "Y", "O", "U"]
    },
    {
        "id": "help",
        "name": "Help",
        "description": "The sign for 'help' is made by closing one hand into a fist with the thumb up, and placing it on the palm of your other hand, then raising both hands.",
        "image_path": "/static/images/number_signs/nine.jpg",
        "sign_pattern": ["H", "E", "L", "P"]
    },
    {
        "id": "goodbye",
        "name": "Goodbye",
        "description": "To sign 'goodbye', start with your palm facing the person you're communicating with, then wave your hand.",
        "image_path": "/static/images/number_signs/ten.jpg",
        "sign_pattern": ["G", "O", "O", "D", "B", "Y", "E"]
    },
]

# Map specific signs to phrases - updated to match the numeric hand signs (1-10)
SIGN_TO_PHRASE_MAPPING = {
    # Sign mappings for the numbered hand signs
    "A": ["goodbye"],           # For Number 10 (Goodbye)
    "B": ["please"],            # For Number 4 (Please)
    "C": ["sorry"],             # Maps to Sorry
    "D": ["hello"],             # For Number 1 (Hello)
    "F": ["no"],                # For Number 6 (No)
    "I": ["i_love_you", "how_are_you"],  # For Numbers 7 & 8 (I Love You, How Are You)
    "L": ["help"],              # For Number 9 (Help)
    "O": ["hello"],             # Maps to Hello
    "V": ["thank_you"],         # For Number 2 (Thank You)
    "W": ["sorry"],             # For Number 3 (Sorry)
    "Y": ["yes"],               # For Number 5 (Yes)
    
    # Backup mappings
    "E": ["yes"],               # Backup for Yes
    "G": ["goodbye"],           # Backup for Goodbye
    "H": ["hello", "help"],     # Backup for Hello/Help
    "P": ["please"],            # Backup for Please
    "S": ["sorry"],             # Backup for Sorry
    "T": ["thank_you"],         # Backup for Thank You
    
    # Special signs
    "SPACE": ["hello"],         # Space can trigger Hello (sign #1)
    "DELETE": ["goodbye"],      # Delete can trigger Goodbye (sign #10)
    "PAUSE": ["help"],          # Pause can trigger Help (sign #9)
}

def get_phrase_by_id(phrase_id):
    """
    Gets a phrase by its ID
    """
    for phrase in COMMON_PHRASES:
        if phrase["id"] == phrase_id:
            return phrase
    return None

def map_sign_to_phrase(sign_label, confidence=0.0):
    """
    Maps a detected sign to a common phrase if it matches
    """
    # Lower the confidence threshold to make it easier to detect phrases
    if confidence < 0.6:
        return None
        
    # Check if the detected sign is in our mapping
    if sign_label in SIGN_TO_PHRASE_MAPPING:
        phrase_ids = SIGN_TO_PHRASE_MAPPING[sign_label]
        
        # For now, just return the first matching phrase
        # In a more advanced version, we could track sequences of signs
        if phrase_ids:
            phrase = get_phrase_by_id(phrase_ids[0])
            if phrase:
                logger.info(f"Mapped sign {sign_label} to phrase: {phrase['name']}")
                return phrase
            return None
            
    return None