import cv2
import mediapipe as mp
import numpy as np
import logging

class HandDetector:
    def __init__(self, static_image_mode=False, max_num_hands=2, min_detection_confidence=0.5, min_tracking_confidence=0.5):
        """
        Initialize the MediaPipe hands solution for hand detection.
        
        Args:
            static_image_mode: Whether to treat input images as a batch of static images (True) or a video stream (False).
            max_num_hands: Maximum number of hands to detect.
            min_detection_confidence: Minimum confidence for the hand detection to be considered successful.
            min_tracking_confidence: Minimum confidence for the hand landmark tracking to be considered successful.
        """
        self.logger = logging.getLogger(__name__)
        self.mp_hands = mp.solutions.hands
        self.mp_drawing = mp.solutions.drawing_utils
        self.mp_drawing_styles = mp.solutions.drawing_styles
        
        # Initialize regular hand detection solution
        self.hands = self.mp_hands.Hands(
            static_image_mode=True,  # Always use static mode for uploads
            max_num_hands=max_num_hands,
            min_detection_confidence=min_detection_confidence,
            min_tracking_confidence=min_tracking_confidence
        )
        
        # Initialize a more sensitive hand detection solution for uploaded images
        # Lower confidence thresholds to detect hands in more challenging images
        self.sensitive_hands = self.mp_hands.Hands(
            static_image_mode=True,
            max_num_hands=max_num_hands,
            min_detection_confidence=0.3,  # Lower threshold for uploaded images
            min_tracking_confidence=0.3
        )
        
        self.logger.info("HandDetector initialized")
    
    def detect_hands(self, image, is_upload=False):
        """
        Detect hand landmarks in the image.
        
        Args:
            image: Input image (RGB or BGR).
            is_upload: Whether this is an uploaded image (use more sensitive detection).
            
        Returns:
            A list of detected hand landmarks or None if no hands were detected.
        """
        try:
            # Verify image is valid
            if image is None or image.size == 0:
                self.logger.warning("Invalid image provided to detect_hands")
                return None
            
            # Check if image is already RGB (needed for preprocessed images)
            if len(image.shape) == 3 and image.shape[2] == 3:
                # Convert to RGB if it's not already (assuming BGR input is common)
                if not is_upload:  # For regular processing
                    image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
                else:
                    # For uploads, we might already have RGB, but let's be safe
                    image_rgb = image
            else:
                self.logger.warning(f"Unexpected image format: {image.shape}")
                return None
            
            # Get image dimensions for logging
            h, w, c = image.shape
            self.logger.debug(f"Processing image with dimensions: {w}x{h}")
            
            # Process the image with the appropriate detector based on source
            if is_upload:
                # Apply image enhancements for uploaded images
                # Try different preprocessing techniques to improve detection
                enhanced_images = self._enhance_for_detection(image_rgb)
                
                # Try to detect hands in the original and enhanced images
                for img in enhanced_images:
                    results = self.sensitive_hands.process(img)
                    if results.multi_hand_landmarks:
                        self.logger.info(f"Enhanced detection found {len(results.multi_hand_landmarks)} hand(s)")
                        return results.multi_hand_landmarks
                
                # If we got here, no hands were detected in any enhanced images
                self.logger.debug("No hands detected in any enhanced images")
                return None
            else:
                # Standard detection for webcam
                results = self.hands.process(image_rgb)
                
                if not results.multi_hand_landmarks:
                    self.logger.debug("No hands detected")
                    return None
                
                self.logger.debug(f"Detected {len(results.multi_hand_landmarks)} hand(s)")
                return results.multi_hand_landmarks
            
        except Exception as e:
            self.logger.error(f"Error in hand detection: {str(e)}")
            return None
            
    def _enhance_for_detection(self, image):
        """
        Apply various image enhancement techniques to improve hand detection.
        
        Args:
            image: Input RGB image.
            
        Returns:
            List of enhanced images to try for detection.
        """
        enhanced_images = [image]  # Start with the original image
        
        try:
            # 1. Try with increased contrast
            contrast_img = cv2.convertScaleAbs(image, alpha=1.3, beta=0)
            enhanced_images.append(contrast_img)
            
            # 2. Try with histogram equalization (convert to LAB for better results)
            lab = cv2.cvtColor(image, cv2.COLOR_RGB2LAB)
            l, a, b = cv2.split(lab)
            clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
            cl = clahe.apply(l)
            enhanced_lab = cv2.merge((cl, a, b))
            enhanced_rgb = cv2.cvtColor(enhanced_lab, cv2.COLOR_LAB2RGB)
            enhanced_images.append(enhanced_rgb)
            
            # 3. Try with different resize (MediaPipe works better with certain resolutions)
            resized = cv2.resize(image, (640, 480))
            enhanced_images.append(resized)
            
            # 4. Try with blurring to reduce noise
            blurred = cv2.GaussianBlur(image, (5, 5), 0)
            enhanced_images.append(blurred)
            
            return enhanced_images
            
        except Exception as e:
            self.logger.error(f"Error enhancing images: {str(e)}")
            return [image]  # Return just the original if enhancements fail
    
    def draw_landmarks(self, image, hand_landmarks):
        """
        Draw hand landmarks on the image.
        
        Args:
            image: Input BGR image.
            hand_landmarks: List of detected hand landmarks.
            
        Returns:
            Image with landmarks drawn.
        """
        if hand_landmarks is None:
            return image
        
        # Make a copy of the image to avoid modifying the original
        annotated_image = image.copy()
        
        # Draw the hand landmarks on the image
        for hand_lms in hand_landmarks:
            self.mp_drawing.draw_landmarks(
                annotated_image,
                hand_lms,
                self.mp_hands.HAND_CONNECTIONS,
                self.mp_drawing_styles.get_default_hand_landmarks_style(),
                self.mp_drawing_styles.get_default_hand_connections_style()
            )
        
        return annotated_image
    
    def get_landmark_positions(self, image, hand_landmarks):
        """
        Get the normalized positions of hand landmarks.
        
        Args:
            image: Input image.
            hand_landmarks: Detected hand landmarks.
            
        Returns:
            Numpy array of normalized landmark positions.
        """
        if hand_landmarks is None:
            return None
        
        # Extract the first hand's landmarks (assuming we're interested in one hand for ASL)
        hand_lms = hand_landmarks[0]
        
        h, w, c = image.shape
        landmark_points = []
        
        # Extract the x, y coordinates for each landmark
        for landmark in hand_lms.landmark:
            # Normalize coordinates to be in the range [0, 1]
            x, y = landmark.x, landmark.y
            landmark_points.append([x, y])
        
        return np.array(landmark_points)
    
    def preprocess_landmarks(self, landmarks):
        """
        Preprocess landmarks to prepare them for model input.
        
        Args:
            landmarks: Numpy array of landmark positions.
            
        Returns:
            Preprocessed landmark array ready for model input.
        """
        if landmarks is None:
            return None
        
        # Flatten landmarks array to 1D for model input
        flattened = landmarks.flatten()
        
        # Normalize the landmarks to handle different hand sizes and positions
        # Center the landmarks by subtracting the wrist position
        wrist_position = landmarks[0]  # Wrist is typically the first landmark
        centered = landmarks - wrist_position
        
        # Flatten the centered landmarks
        centered_flattened = centered.flatten()
        
        # Scale the landmarks to a standard range
        max_distance = np.max(np.abs(centered))
        if max_distance > 0:
            scaled = centered / max_distance
            scaled_flattened = scaled.flatten()
        else:
            scaled_flattened = centered_flattened
        
        return scaled_flattened
