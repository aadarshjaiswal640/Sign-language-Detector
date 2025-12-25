import cv2
import numpy as np
import logging

logger = logging.getLogger(__name__)

def preprocess_image(image, target_size=(640, 480)):
    """
    Preprocess an image for hand detection and classification.
    
    Args:
        image: Input BGR image.
        target_size: Target size for the image (width, height).
        
    Returns:
        Preprocessed image.
    """
    # Resize image if needed
    if image.shape[1] != target_size[0] or image.shape[0] != target_size[1]:
        image = cv2.resize(image, target_size)
    
    return image

def generate_prediction_response(prediction):
    """
    Generate a response dictionary from a prediction.
    
    Args:
        prediction: Prediction dictionary from the classifier.
        
    Returns:
        Response dictionary with prediction details.
    """
    if prediction is None:
        return {
            "prediction": None,
            "confidence": 0,
            "message": "No prediction available"
        }
    
    label = prediction.get("label", "Unknown")
    confidence = prediction.get("confidence", 0)
    
    # Create a response dictionary
    response = {
        "prediction": label,
        "confidence": confidence,
        "message": f"Detected sign: {label} (Confidence: {confidence:.2f})"
    }
    
    # Include phrase information if available
    if 'phrase' in prediction:
        response['phrase'] = prediction['phrase']
        response['message'] = f"Detected phrase: {prediction['phrase']['name']} (Confidence: {confidence:.2f})"
        logger.info(f"Detected phrase: {prediction['phrase']['name']}")
    
    logger.debug(f"Generated response: {response}")
    return response

def encode_image_to_base64(image):
    """
    Encode an image to base64 string.
    
    Args:
        image: Input BGR image.
        
    Returns:
        Base64 encoded string of the image.
    """
    import base64
    
    # Encode image to jpg format
    _, buffer = cv2.imencode('.jpg', image)
    
    # Convert to base64 string
    base64_encoded = base64.b64encode(buffer).decode('utf-8')
    
    return f"data:image/jpeg;base64,{base64_encoded}"

def decode_base64_to_image(base64_string):
    """
    Decode a base64 string to an image.
    
    Args:
        base64_string: Base64 encoded string of the image.
        
    Returns:
        Decoded image.
    """
    import base64
    
    # Remove data URL prefix if it exists
    if base64_string.startswith('data:image'):
        base64_string = base64_string.split(',')[1]
    
    # Decode base64 string
    image_data = base64.b64decode(base64_string)
    
    # Convert to numpy array
    nparr = np.frombuffer(image_data, np.uint8)
    
    # Decode image
    image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    
    return image
