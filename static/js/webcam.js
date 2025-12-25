/**
 * Webcam management for ASL detection
 */
class WebcamManager {
    constructor(videoElement, canvasElement, cameraButton, captureButton) {
        this.videoElement = videoElement;
        this.canvasElement = canvasElement;
        this.cameraButton = cameraButton;
        this.captureButton = captureButton;
        
        this.stream = null;
        this.captureInterval = null;
        this.isCameraRunning = false;
        this.isCapturing = false;
        
        // Initialize event listeners
        this.cameraButton.addEventListener('click', () => this.toggleCamera());
        this.captureButton.addEventListener('click', () => this.toggleContinuousCapture());
    }
    
    /**
     * Start the webcam
     */
    async startCamera() {
        try {
            // Request access to the webcam
            this.stream = await navigator.mediaDevices.getUserMedia({ 
                video: { 
                    width: { ideal: 640 },
                    height: { ideal: 480 },
                    facingMode: 'user'
                } 
            });
            
            // Set the video source
            this.videoElement.srcObject = this.stream;
            
            // Update state
            this.isCameraRunning = true;
            this.cameraButton.innerHTML = '<i class="bi bi-camera-video-off me-1"></i> Stop Camera';
            this.captureButton.disabled = false;
            
            // Update status
            this.updateStatus('Camera started. Click "Start Detection" to begin detecting signs.', 'success');
        } catch (error) {
            console.error('Error starting camera:', error);
            this.updateStatus(`Could not access the camera: ${error.message}`, 'danger');
        }
    }
    
    /**
     * Stop the webcam
     */
    stopCamera() {
        if (this.stream) {
            // First stop any ongoing capture
            this.stopContinuousCapture();
            
            // Stop all tracks
            this.stream.getTracks().forEach(track => track.stop());
            this.videoElement.srcObject = null;
            
            // Update state
            this.isCameraRunning = false;
            this.cameraButton.innerHTML = '<i class="bi bi-camera-video me-1"></i> Start Camera';
            this.captureButton.disabled = true;
            
            // Update status
            this.updateStatus('Camera stopped.', 'info');
        }
    }
    
    /**
     * Toggle camera on/off
     */
    toggleCamera() {
        if (this.isCameraRunning) {
            this.stopCamera();
        } else {
            this.startCamera();
        }
    }
    
    /**
     * Capture a single frame from the webcam
     */
    captureFrame() {
        if (!this.isCameraRunning) {
            this.updateStatus('Please start the camera first.', 'warning');
            return null;
        }
        
        // Show the canvas
        this.canvasElement.classList.remove('d-none');
        
        // Set canvas dimensions to match video
        const width = this.videoElement.videoWidth;
        const height = this.videoElement.videoHeight;
        this.canvasElement.width = width;
        this.canvasElement.height = height;
        
        // Draw the current frame to the canvas
        const context = this.canvasElement.getContext('2d');
        context.drawImage(this.videoElement, 0, 0, width, height);
        
        // Get the frame as a data URL
        const frameDataUrl = this.canvasElement.toDataURL('image/jpeg');
        
        // Hide the canvas after capture
        this.canvasElement.classList.add('d-none');
        
        return frameDataUrl;
    }
    
    /**
     * Toggle continuous frame capture
     */
    toggleContinuousCapture() {
        if (this.isCapturing) {
            this.stopContinuousCapture();
        } else {
            this.startContinuousCapture();
        }
    }
    
    /**
     * Start continuous frame capture
     */
    startContinuousCapture() {
        if (!this.isCameraRunning) {
            this.updateStatus('Please start the camera first.', 'warning');
            return;
        }
        
        // Update state
        this.isCapturing = true;
        this.captureButton.innerHTML = '<i class="bi bi-stop-circle me-1"></i> Stop Detection';
        this.captureButton.classList.remove('btn-success');
        this.captureButton.classList.add('btn-danger');
        
        // Update status
        this.updateStatus('Sign detection started. Make hand signs in front of the camera.', 'info');
        
        // Start the capture interval
        this.captureInterval = setInterval(() => {
            const frameDataUrl = this.captureFrame();
            if (frameDataUrl) {
                this.sendFrameForPrediction(frameDataUrl);
            }
        }, 1000); // Capture a frame every second
    }
    
    /**
     * Stop continuous frame capture
     */
    stopContinuousCapture() {
        if (this.captureInterval) {
            clearInterval(this.captureInterval);
            this.captureInterval = null;
            
            // Update state
            this.isCapturing = false;
            this.captureButton.innerHTML = '<i class="bi bi-record-circle me-1"></i> Start Detection';
            this.captureButton.classList.remove('btn-danger');
            this.captureButton.classList.add('btn-success');
            
            // Update status
            this.updateStatus('Sign detection stopped.', 'info');
        }
    }
    
    /**
     * Send a frame to the server for prediction
     */
    sendFrameForPrediction(frame) {
        fetch('/api/predict_frame', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ image: frame })
        })
        .then(response => response.json())
        .then(data => {
            this.handlePredictionResult(data);
        })
        .catch(error => {
            console.error('Error sending frame for prediction:', error);
            this.updateStatus('Error processing frame', 'danger');
        });
    }
    
    /**
     * Handle prediction result from the server
     */
    handlePredictionResult(data) {
        // Default implementation - should be overridden
        if (data.error) {
            this.updateStatus(`Error: ${data.error}`, 'danger');
        } else if (data.prediction) {
            this.updateStatus(`Detected sign: ${data.prediction} (Confidence: ${(data.confidence * 100).toFixed(1)}%)`, 'success');
            this.addToSentence(data.prediction);
        } else {
            this.updateStatus(data.message || 'No hand gesture detected', 'warning');
        }
    }
    
    /**
     * Add a detected letter/word to the sentence builder
     */
    addToSentence(letter) {
        // Default implementation - should be overridden if needed
        const sentenceDisplay = document.getElementById('sentence-display');
        if (sentenceDisplay) {
            if (sentenceDisplay.textContent === 'Your detected signs will appear here') {
                sentenceDisplay.textContent = '';
            }
            sentenceDisplay.textContent += letter + ' ';
        }
    }
    
    /**
     * Update status message
     */
    updateStatus(message, type = 'info') {
        // Default implementation - should be overridden
        console.log(`Status (${type}): ${message}`);
    }
}