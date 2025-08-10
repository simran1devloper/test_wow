from flask import Blueprint, request, jsonify
import numpy as np
import torch
import torchvision.transforms as transforms
from PIL import Image
import io
import base64
import os
from datetime import datetime

drone_auth_bp = Blueprint('drone_auth', __name__)

# Mock model for demonstration - in production, load actual trained models
class MockDroneClassifier:
    def __init__(self):
        self.classes = ['drone_type_0', 'drone_type_1', 'drone_type_2']
    
    def predict(self, image):
        # Simulate processing based on image characteristics
        # In a real implementation, this would use the actual CNN-LSTM model
        image_array = np.array(image)
        
        # Use image properties to generate more realistic predictions
        mean_intensity = np.mean(image_array)
        std_intensity = np.std(image_array)
        
        # Simulate classification based on image characteristics
        if mean_intensity > 150:
            prediction = self.classes[0]
            confidence = 0.85 + np.random.uniform(-0.1, 0.1)
        elif mean_intensity > 100:
            prediction = self.classes[1]
            confidence = 0.78 + np.random.uniform(-0.1, 0.1)
        else:
            prediction = self.classes[2]
            confidence = 0.72 + np.random.uniform(-0.1, 0.1)
        
        # Ensure confidence is within valid range
        confidence = max(0.5, min(0.99, confidence))
        
        return prediction, confidence

# Mock Siamese model for comparison
class MockSiameseModel:
    def compare(self, image1, image2):
        # Simulate comparison based on image similarity
        # In a real implementation, this would use the actual Siamese network
        
        # Convert images to arrays for comparison
        img1_array = np.array(image1.resize((128, 128)))
        img2_array = np.array(image2.resize((128, 128)))
        
        # Calculate simple similarity based on pixel differences
        diff = np.mean(np.abs(img1_array.astype(float) - img2_array.astype(float)))
        
        # Normalize to similarity score (lower diff = higher similarity)
        max_diff = 255.0  # Maximum possible pixel difference
        similarity = 1.0 - (diff / max_diff)
        
        # Add some randomness to make it more realistic
        similarity += np.random.uniform(-0.1, 0.1)
        similarity = max(0.1, min(0.9, similarity))
        
        return similarity

# Initialize mock models
classifier = MockDroneClassifier()
siamese_model = MockSiameseModel()

# In-memory storage for history (in production, use a proper database)
authentication_history = []

def add_to_history(prediction, confidence, filename=None):
    """Add authentication result to history"""
    entry = {
        'id': len(authentication_history) + 1,
        'timestamp': datetime.now().isoformat() + 'Z',
        'prediction': prediction,
        'confidence': confidence,
        'status': 'authorized' if confidence > 0.7 else 'unauthorized',
        'filename': filename
    }
    authentication_history.append(entry)
    return entry

@drone_auth_bp.route('/upload', methods=['POST'])
def upload_spectrogram():
    """Upload and classify a spectrogram image"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Validate file type
        allowed_extensions = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}
        file_extension = file.filename.rsplit('.', 1)[1].lower() if '.' in file.filename else ''
        
        if file_extension not in allowed_extensions:
            return jsonify({'error': f'Unsupported file type. Allowed: {", ".join(allowed_extensions)}'}), 400
        
        # Process the uploaded image
        try:
            image = Image.open(file.stream)
            
            # Convert to RGB if necessary
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Validate image size (reasonable limits)
            if image.size[0] > 2048 or image.size[1] > 2048:
                return jsonify({'error': 'Image too large. Maximum size: 2048x2048 pixels'}), 400
            
        except Exception as e:
            return jsonify({'error': f'Invalid image file: {str(e)}'}), 400
        
        # Perform classification
        prediction, confidence = classifier.predict(image)
        
        # Add to history
        history_entry = add_to_history(prediction, confidence, file.filename)
        
        print(prediction)

        return jsonify({
            'prediction': prediction,
            'confidence': float(confidence),
            'status': 'success',
            'history_id': history_entry['id']
        })
    
    except Exception as e:
        return jsonify({'error': f'Internal server error: {str(e)}'}), 500

@drone_auth_bp.route('/predict', methods=['POST'])
def predict_drone():
    """Predict drone type from base64 encoded image"""
    try:
        data = request.get_json()
        if 'image' not in data:
            return jsonify({'error': 'No image data provided'}), 400
        
        # Decode base64 image
        try:
            image_data = base64.b64decode(data['image'])
            image = Image.open(io.BytesIO(image_data))
            
            # Convert to RGB if necessary
            if image.mode != 'RGB':
                image = image.convert('RGB')
                
        except Exception as e:
            return jsonify({'error': f'Invalid base64 image data: {str(e)}'}), 400
        
        # Perform classification
        prediction, confidence = classifier.predict(image)
        
        # Add to history
        history_entry = add_to_history(prediction, confidence, 'base64_image')
        print(prediction)
        return jsonify({
            'prediction': prediction,
            'confidence': float(confidence),
            'status': 'success',
            'history_id': history_entry['id']
        })
    
    except Exception as e:
        return jsonify({'error': f'Internal server error: {str(e)}'}), 500

@drone_auth_bp.route('/compare', methods=['POST'])
def compare_drones():
    """Compare two drone spectrograms using Siamese network"""
    try:
        if 'file1' not in request.files or 'file2' not in request.files:
            return jsonify({'error': 'Two files required for comparison'}), 400
        
        file1 = request.files['file1']
        file2 = request.files['file2']
        
        if file1.filename == '' or file2.filename == '':
            return jsonify({'error': 'Both files must be selected'}), 400
        
        # Process the uploaded images
        try:
            image1 = Image.open(file1.stream)
            image2 = Image.open(file2.stream)
            
            # Convert to RGB if necessary
            if image1.mode != 'RGB':
                image1 = image1.convert('RGB')
            if image2.mode != 'RGB':
                image2 = image2.convert('RGB')
                
        except Exception as e:
            return jsonify({'error': f'Invalid image file(s): {str(e)}'}), 400
        
        # Perform comparison
        similarity = siamese_model.compare(image1, image2)
        
        return jsonify({
            'similarity': float(similarity),
            'is_same_drone': similarity > 0.7,
            'status': 'success',
            'file1_name': file1.filename,
            'file2_name': file2.filename
        })
    
    except Exception as e:
        return jsonify({'error': f'Internal server error: {str(e)}'}), 500

@drone_auth_bp.route('/train', methods=['POST'])
def train_model():
    """Mock training endpoint"""
    try:
        data = request.get_json()
        epochs = data.get('epochs', 5) if data else 5
        
        # Validate epochs parameter
        if not isinstance(epochs, int) or epochs < 1 or epochs > 100:
            return jsonify({'error': 'Epochs must be an integer between 1 and 100'}), 400
        
        # Mock training process
        training_log = []
        for epoch in range(epochs):
            loss = np.random.uniform(0.1, 1.0) * (1 - epoch/epochs)  # Decreasing loss
            accuracy = np.random.uniform(0.7, 0.95) * (1 + epoch/epochs/2)  # Increasing accuracy
            training_log.append({
                'epoch': epoch + 1,
                'loss': float(loss),
                'accuracy': float(accuracy)
            })
        
        return jsonify({
            'status': 'Training completed',
            'epochs_completed': epochs,
            'training_log': training_log
        })
    
    except Exception as e:
        return jsonify({'error': f'Internal server error: {str(e)}'}), 500

@drone_auth_bp.route('/history', methods=['GET'])
def get_history():
    """Get authentication history"""
    try:
        # Get query parameters for pagination (optional)
        limit = request.args.get('limit', type=int)
        offset = request.args.get('offset', type=int, default=0)
        
        # Apply pagination if specified
        if limit:
            paginated_history = authentication_history[offset:offset+limit]
        else:
            paginated_history = authentication_history[offset:]
        
        return jsonify({
            'history': paginated_history,
            'total': len(authentication_history),
            'offset': offset,
            'limit': limit
        })
    
    except Exception as e:
        return jsonify({'error': f'Internal server error: {str(e)}'}), 500

@drone_auth_bp.route('/status', methods=['GET'])
def get_status():
    """Get system status"""
    try:
        return jsonify({
            'status': 'online',
            'model_loaded': True,
            'version': '1.0.0',
            'supported_formats': ['png', 'jpg', 'jpeg', 'gif', 'bmp'],
            'total_authentications': len(authentication_history),
            'server_time': datetime.now().isoformat() + 'Z'
        })
    except Exception as e:
        return jsonify({'error': f'Internal server error: {str(e)}'}), 500

