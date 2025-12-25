from app import db
from datetime import datetime

class ASLPhrase(db.Model):
    """
    Model for storing ASL phrases and their metadata.
    """
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    description = db.Column(db.Text, nullable=True)
    image_path = db.Column(db.String(255), nullable=True)
    sign_pattern = db.Column(db.Text, nullable=True)  # Stored as JSON string of landmarks
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<ASLPhrase {self.name}>'
        
    def to_dict(self):
        """Convert the phrase to a dictionary for API responses"""
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'image_path': self.image_path,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }