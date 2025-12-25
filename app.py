import os
import logging
import cv2
import numpy as np
import base64
from flask import Flask, render_template, request, jsonify, Response, flash, redirect, url_for
from werkzeug.utils import secure_filename
import tempfile
import json

# Import our custom modules
from hand_detector import HandDetector
from asl_classifier import ASLClassifier
from utils import preprocess_image, generate_prediction_response

# Configure logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "default_secret_key")

# Initialize detector and classifier
hand_detector = HandDetector()
asl_classifier = ASLClassifier()

# Route for home page
@app.route('/')
def index():
    return render_template('index.html')

# Route for about page
@app.route('/about')
def about():
    return render_template('about.html')
    
# Route for phrases page
@app.route('/phrases')
def phrases():
    # Import here to avoid circular imports
    from common_phrases import COMMON_PHRASES
    
    # Convert phrases to JSON for JavaScript
    phrases_json = json.dumps(COMMON_PHRASES)
    
    return render_template('phrases.html', phrases=COMMON_PHRASES, phrases_json=phrases_json)

# API endpoint for image upload and prediction
@app.route('/api/predict', methods=['POST'])
def predict():
    if 'image' not in request.files:
        logger.warning("No image file provided in request")
        return jsonify({"error": "No image file provided"}), 400
    
    file = request.files['image']
    
    if file.filename == '':
        logger.warning("Empty filename in uploaded file")
        return jsonify({"error": "No image selected"}), 400
    
    try:
        # Create a temporary file to save the uploaded image
        with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as temp:
            file.save(temp.name)
            
            # Process the image
            image = cv2.imread(temp.name)
            if image is None:
                logger.warning(f"Failed to read image file: {temp.name}")
                return jsonify({"error": "Unable to process the image"}), 400
            
            # Log image dimensions
            logger.debug(f"Uploaded image shape: {image.shape}")
            
            # Make sure the image is not too small
            min_width, min_height = 100, 100
            if image.shape[0] < min_height or image.shape[1] < min_width:
                logger.warning(f"Image too small: {image.shape}")
                return jsonify({"error": "Image too small, please upload a larger image"}), 400
                
            # Preprocess image - resize to uniform size that works well with the detector
            processed_image = preprocess_image(image)
            
            # Save a copy of the processed image for debugging if needed
            debug_img_path = os.path.join('/tmp', 'debug_upload.jpg')
            cv2.imwrite(debug_img_path, processed_image)
            logger.debug(f"Saved debug image to {debug_img_path}")
            
            # Convert to RGB for enhanced hand detection with is_upload flag
            rgb_image = cv2.cvtColor(processed_image, cv2.COLOR_BGR2RGB)
            
            # Use the enhanced hand detection for uploaded images
            hand_landmarks = hand_detector.detect_hands(rgb_image, is_upload=True)
            
            if not hand_landmarks:
                logger.info("No hands detected in the uploaded image after trying enhanced detection")
                # Return 200 response with error message, not 400 error
                return jsonify({
                    "prediction": None,
                    "confidence": 0,
                    "message": "Our detector couldn't find a hand in this image. Try using more light, a plain background, and a clear hand gesture."
                })
            
            # Classify the hand gesture
            prediction = asl_classifier.predict(processed_image, hand_landmarks)
            
            if prediction is None:
                logger.warning("Classifier returned None prediction for uploaded image")
                return jsonify({
                    "prediction": None,
                    "confidence": 0,
                    "message": "Could not classify hand gesture. Please try a different image."
                })
            
            # Generate response
            response = generate_prediction_response(prediction)
            
            # Clean up the temporary file
            os.unlink(temp.name)
            
            return jsonify(response)
    
    except Exception as e:
        logger.error(f"Error processing image: {str(e)}")
        return jsonify({"error": f"Failed to process the image: {str(e)}"}), 500

# API endpoint for webcam frame prediction
@app.route('/api/predict_frame', methods=['POST'])
def predict_frame():
    try:
        # Get the base64 image data from the request
        data = json.loads(request.data.decode('utf-8'))
        
        if 'image' not in data:
            logger.warning("No image data provided in request")
            return jsonify({"error": "No image data provided"}), 400
        
        # Decode the base64 image
        try:
            image_parts = data['image'].split(',')
            if len(image_parts) > 1:
                image_data = image_parts[1]
            else:
                image_data = image_parts[0]
                
            image_bytes = base64.b64decode(image_data)
        except Exception as e:
            logger.error(f"Error decoding base64 image: {str(e)}")
            return jsonify({"error": "Invalid image format"}), 400
        
        # Convert to numpy array
        try:
            nparr = np.frombuffer(image_bytes, np.uint8)
            image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        except Exception as e:
            logger.error(f"Error converting image data: {str(e)}")
            return jsonify({"error": "Failed to process image data"}), 400
        
        if image is None or image.size == 0:
            logger.warning("Empty or invalid image received")
            return jsonify({"error": "Unable to process the image - invalid or empty image"}), 400
        
        # Log image shape for debugging
        logger.debug(f"Received image shape: {image.shape}")
        
        try:
            # Preprocess image
            processed_image = preprocess_image(image)
            
            # Detect hands
            hand_landmarks = hand_detector.detect_hands(processed_image)
            
            if not hand_landmarks:
                logger.debug("No hands detected in the image")
                # Return a more user-friendly response
                return jsonify({
                    "prediction": None, 
                    "confidence": 0, 
                    "message": "No hands detected. Please ensure your hand is clearly visible."
                })
            
            # Classify the hand gesture
            prediction = asl_classifier.predict(processed_image, hand_landmarks)
            
            if prediction is None:
                logger.warning("Classifier returned None prediction")
                return jsonify({
                    "prediction": None,
                    "confidence": 0,
                    "message": "Could not classify hand gesture. Please try a different position."
                })
            
            # Generate response
            response = generate_prediction_response(prediction)
            
            # For debugging only - uncomment if needed to see detailed landmarks
            # annotated_image = hand_detector.draw_landmarks(processed_image, hand_landmarks)
            # response['debug_image'] = encode_image_to_base64(annotated_image)
            
            return jsonify(response)
            
        except Exception as e:
            logger.error(f"Error in image processing pipeline: {str(e)}")
            return jsonify({"error": f"Processing error: {str(e)}"}), 500
    
    except json.JSONDecodeError as e:
        logger.error(f"Invalid JSON in request: {str(e)}")
        return jsonify({"error": "Invalid JSON format in request"}), 400
    except Exception as e:
        logger.error(f"Error processing webcam frame: {str(e)}")
        return jsonify({"error": "Failed to process the webcam frame"}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
