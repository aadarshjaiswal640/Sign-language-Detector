/**
 * Main script for the SignSpeak application
 */

document.addEventListener('DOMContentLoaded', function() {
    // Common functions for showing messages/alerts
    window.showMessage = function(message, type = 'info') {
        const alertElement = document.createElement('div');
        alertElement.className = `alert alert-${type} alert-dismissible fade show`;
        alertElement.role = 'alert';
        alertElement.innerHTML = `
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
        `;
        
        // Find a container for the alert
        const container = document.querySelector('.container');
        if (container) {
            container.insertBefore(alertElement, container.firstChild);
            
            // Auto-dismiss after 5 seconds
            setTimeout(() => {
                const bsAlert = new bootstrap.Alert(alertElement);
                bsAlert.close();
            }, 5000);
        }
    };
    
    // Handle prediction results for different pages
    window.handlePredictionResult = function(data) {
        // If there's a specific handler defined for the current page, use it
        if (typeof window.pageSpecificHandler === 'function') {
            window.pageSpecificHandler(data);
            return;
        }
        
        // Otherwise, show a simple message
        if (data.error) {
            showMessage(data.error, 'danger');
        } else if (data.phrase) {
            showMessage(`Detected phrase: ${data.phrase.name} (Confidence: ${(data.confidence * 100).toFixed(1)}%)`, 'success');
        } else if (data.prediction) {
            showMessage(`Detected sign: ${data.prediction} (Confidence: ${(data.confidence * 100).toFixed(1)}%)`, 'success');
        } else {
            showMessage(data.message || 'No sign detected', 'warning');
        }
    };
});