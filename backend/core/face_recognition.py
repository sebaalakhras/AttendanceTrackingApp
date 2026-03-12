"""
Face recognition engine for construction attendance system
"""

import cv2
import numpy as np
import face_recognition
import logging
from typing import List, Tuple, Optional, Dict
from PIL import Image
import io
import base64
from datetime import datetime

from core.config import settings

logger = logging.getLogger(__name__)


class FaceRecognitionEngine:
    """Face recognition engine for worker identification"""
    
    def __init__(self):
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + settings.FACE_DETECTION_MODEL
        )
        self.known_face_encodings = []
        self.known_face_names = []
        self.known_face_ids = []
        self.confidence_threshold = settings.FACE_RECOGNITION_THRESHOLD
    
    def load_known_faces(self, workers_data: List[Dict]):
        """Load known faces from worker database"""
        self.known_face_encodings = []
        self.known_face_names = []
        self.known_face_ids = []
        
        for worker in workers_data:
            if worker.get('face_embedding'):
                # Convert face embedding to numpy array
                face_encoding = np.array(worker['face_embedding'])
                self.known_face_encodings.append(face_encoding)
                self.known_face_names.append(worker['full_name'])
                self.known_face_ids.append(worker['worker_id'])
        
        logger.info(f"Loaded {len(self.known_face_encodings)} known faces")
    
    def detect_faces(self, image: np.ndarray) -> List[Tuple[int, int, int, int]]:
        """Detect faces in image"""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(
            gray, 
            scaleFactor=1.1, 
            minNeighbors=5, 
            minSize=(30, 30)
        )
        return faces
    
    def extract_face_encoding(self, image: np.ndarray, face_location: Tuple = None) -> Optional[np.ndarray]:
        """Extract face encoding from image"""
        try:
            if face_location:
                top, right, bottom, left = face_location
                face_image = image[top:bottom, left:right]
            else:
                face_image = image
            
            # Convert BGR to RGB
            rgb_image = cv2.cvtColor(face_image, cv2.COLOR_BGR2RGB)
            
            # Get face encodings
            face_encodings = face_recognition.face_encodings(rgb_image)
            
            if face_encodings:
                return face_encodings[0]
            else:
                return None
                
        except Exception as e:
            logger.error(f"Error extracting face encoding: {e}")
            return None
    
    def recognize_face(self, image: np.ndarray) -> Tuple[Optional[str], Optional[str], float]:
        """Recognize face in image"""
        try:
            # Detect faces
            faces = self.detect_faces(image)
            
            if not faces:
                return None, None, 0.0
            
            # Get face encoding for first detected face
            face_location = faces[0]
            face_encoding = self.extract_face_encoding(image, face_location)
            
            if face_encoding is None:
                return None, None, 0.0
            
            # Compare with known faces
            if not self.known_face_encodings:
                return None, None, 0.0
            
            face_distances = face_recognition.face_distance(self.known_face_encodings, face_encoding)
            best_match_index = np.argmin(face_distances)
            
            # Check if match is above confidence threshold
            confidence = 1 - face_distances[best_match_index]
            
            if confidence >= self.confidence_threshold:
                return (
                    self.known_face_ids[best_match_index],
                    self.known_face_names[best_match_index],
                    float(confidence)
                )
            else:
                return None, None, float(confidence)
                
        except Exception as e:
            logger.error(f"Error in face recognition: {e}")
            return None, None, 0.0
    
    def process_frame(self, frame_data: str) -> Dict:
        """Process a single frame from mobile app"""
        try:
            # Decode base64 image
            image_bytes = base64.b64decode(frame_data)
            image = Image.open(io.BytesIO(image_bytes))
            image_np = np.array(image)
            
            # Convert RGB to BGR for OpenCV
            image_bgr = cv2.cvtColor(image_np, cv2.COLOR_RGB2BGR)
            
            # Detect faces
            faces = self.detect_faces(image_bgr)
            
            results = {
                "faces_detected": len(faces),
                "recognitions": [],
                "processing_time": 0,
                "timestamp": datetime.utcnow().isoformat()
            }
            
            start_time = datetime.utcnow()
            
            for (x, y, w, h) in faces:
                # Extract face region
                face_image = image_bgr[y:y+h, x:x+w]
                
                # Get face encoding
                face_encoding = self.extract_face_encoding(face_image)
                
                if face_encoding is not None:
                    # Recognize face
                    worker_id, name, confidence = self.recognize_face(face_image)
                    
                    recognition_result = {
                        "worker_id": worker_id,
                        "name": name,
                        "confidence": float(confidence),
                        "face_location": [int(x), int(y), int(w), int(h)],
                        "status": "recognized" if worker_id else "unknown"
                    }
                    
                    results["recognitions"].append(recognition_result)
            
            processing_time = (datetime.utcnow() - start_time).total_seconds()
            results["processing_time"] = processing_time
            
            return results
            
        except Exception as e:
            logger.error(f"Error processing frame: {e}")
            return {
                "error": str(e),
                "faces_detected": 0,
                "recognitions": [],
                "processing_time": 0,
                "timestamp": datetime.utcnow().isoformat()
            }
    
    def generate_face_embedding(self, image_data: str) -> Optional[List[float]]:
        """Generate face embedding from image"""
        try:
            # Decode base64 image
            image_bytes = base64.b64decode(image_data)
            image = Image.open(io.BytesIO(image_bytes))
            image_np = np.array(image)
            
            # Convert RGB to BGR for OpenCV
            image_bgr = cv2.cvtColor(image_np, cv2.COLOR_RGB2BGR)
            
            # Extract face encoding
            face_encoding = self.extract_face_encoding(image_bgr)
            
            if face_encoding is not None:
                return face_encoding.tolist()
            else:
                return None
                
        except Exception as e:
            logger.error(f"Error generating face embedding: {e}")
            return None
    
    def update_confidence_threshold(self, threshold: float):
        """Update confidence threshold"""
        self.confidence_threshold = threshold
        logger.info(f"Updated confidence threshold to {threshold}")


# Global face recognition engine instance
face_engine = FaceRecognitionEngine()