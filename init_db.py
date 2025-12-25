import os
import json
from app import app, db
from models import ASLPhrase

def init_database():
    """Initialize the database with default ASL phrases"""
    # Create the static folder for ASL phrase images if it doesn't exist
    os.makedirs(os.path.join('static', 'images', 'phrases'), exist_ok=True)
    
    # List of common ASL phrases to initialize
    common_phrases = [
        {
            'name': 'Hello',
            'description': 'The sign for "Hello" in ASL. Wave with your hand or use the proper ASL greeting sign.',
            'image_path': '/static/images/phrases/hello.jpg'
        },
        {
            'name': 'Thank you',
            'description': 'The sign for "Thank you" in ASL. Touch your lips with fingertips of your dominant hand, then move outward.',
            'image_path': '/static/images/phrases/thank_you.jpg'
        },
        {
            'name': 'Sorry',
            'description': 'The sign for "Sorry" in ASL. Make a fist and circle it around your chest.',
            'image_path': '/static/images/phrases/sorry.jpg'
        },
        {
            'name': 'Please',
            'description': 'The sign for "Please" in ASL. Rub your hand in a circular motion on your chest.',
            'image_path': '/static/images/phrases/please.jpg'
        },
        {
            'name': 'Yes',
            'description': 'The sign for "Yes" in ASL. Make a fist with your hand, with thumb and pinky extended (like a "phone" hand) and bob your hand up and down.',
            'image_path': '/static/images/phrases/yes.jpg'
        },
        {
            'name': 'No',
            'description': 'The sign for "No" in ASL. Touch your thumb and index and middle fingers together and move them outward.',
            'image_path': '/static/images/phrases/no.jpg'
        },
        {
            'name': 'I love you',
            'description': 'The sign for "I love you" in ASL. Extend thumb, index finger, and pinky (keeping middle and ring fingers down).',
            'image_path': '/static/images/phrases/i_love_you.jpg'
        },
        {
            'name': 'How are you?',
            'description': 'The sign for "How are you?" in ASL. Flatten your hand, touch your chest, then move outward with palm up.',
            'image_path': '/static/images/phrases/how_are_you.jpg'
        },
        {
            'name': 'Help',
            'description': 'The sign for "Help" in ASL. Make a thumbs up with one hand and place it on the palm of your other hand, then raise both hands slightly.',
            'image_path': '/static/images/phrases/help.jpg'
        },
        {
            'name': 'Goodbye',
            'description': 'The sign for "Goodbye" in ASL. Wave your hand or use the proper ASL farewell sign.',
            'image_path': '/static/images/phrases/goodbye.jpg'
        },
    ]
    
    # Check if phrases already exist to avoid duplicates
    with app.app_context():
        for phrase_data in common_phrases:
            # Check if phrase already exists
            existing = ASLPhrase.query.filter_by(name=phrase_data['name']).first()
            if not existing:
                # Create new phrase
                new_phrase = ASLPhrase(
                    name=phrase_data['name'],
                    description=phrase_data['description'],
                    image_path=phrase_data['image_path']
                )
                db.session.add(new_phrase)
        
        # Commit changes
        db.session.commit()
        print(f"Database initialized with {len(common_phrases)} phrases")

if __name__ == "__main__":
    init_database()