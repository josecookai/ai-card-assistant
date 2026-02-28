"""
Card/Tile Recognizer
YOLO-based computer vision for card recognition
"""

import os
from typing import List, Dict, Optional
import numpy as np
from PIL import Image
import io

# Placeholder for ONNX Runtime
try:
    import onnxruntime as ort
    HAS_ONNX = True
except ImportError:
    HAS_ONNX = False


class CardRecognizer:
    """YOLO-based card/tile recognizer"""
    
    def __init__(self, model_path: str):
        self.model_path = model_path
        self.session = None
        
        # Game-specific label mappings
        self.labels = {
            'mahjong': self._load_mahjong_labels(),
            'guandan': self._load_guandan_labels(),
            'poker': self._load_poker_labels()
        }
        
        if HAS_ONNX and os.path.exists(model_path):
            self._load_model()
    
    def _load_model(self):
        """Load ONNX model"""
        try:
            self.session = ort.InferenceSession(self.model_path)
            print(f"✅ Loaded model: {self.model_path}")
        except Exception as e:
            print(f"⚠️ Failed to load model: {e}")
            self.session = None
    
    def recognize(self, image_bytes: bytes, game_type: str) -> Dict:
        """
        Recognize cards/tiles from image
        
        Args:
            image_bytes: Raw image bytes
            game_type: mahjong, guandan, or poker
        
        Returns:
            Detected cards with confidence scores
        """
        # Load image
        image = Image.open(io.BytesIO(image_bytes))
        
        # Preprocess
        input_tensor = self._preprocess(image)
        
        # Run inference (or mock if model not loaded)
        if self.session:
            results = self._run_inference(input_tensor)
        else:
            results = self._mock_detection(image, game_type)
        
        # Post-process
        cards = self._postprocess(results, game_type)
        
        return {
            'cards': cards,
            'confidence': np.mean([c['confidence'] for c in cards]) if cards else 0,
            'time_ms': 100  # Mock processing time
        }
    
    def recognize_frame(self, frame_bytes: bytes) -> Dict:
        """Recognize from video frame"""
        return self.recognize(frame_bytes, 'mahjong')  # Default to mahjong
    
    def _preprocess(self, image: Image.Image) -> np.ndarray:
        """Preprocess image for model"""
        # Resize to 640x640 (YOLO standard)
        image = image.resize((640, 640))
        
        # Convert to RGB
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Normalize
        img_array = np.array(image).astype(np.float32) / 255.0
        
        # HWC to CHW
        img_array = np.transpose(img_array, (2, 0, 1))
        
        # Add batch dimension
        img_array = np.expand_dims(img_array, axis=0)
        
        return img_array
    
    def _run_inference(self, input_tensor: np.ndarray) -> np.ndarray:
        """Run ONNX inference"""
        input_name = self.session.get_inputs()[0].name
        outputs = self.session.run(None, {input_name: input_tensor})
        return outputs[0]
    
    def _postprocess(self, results: np.ndarray, game_type: str) -> List[Dict]:
        """Post-process detection results"""
        # YOLO output format: [batch, num_predictions, 6]
        # Each prediction: [x, y, w, h, confidence, class]
        
        cards = []
        labels = self.labels.get(game_type, [])
        
        # Mock processing - in real implementation would parse YOLO output
        # This is where NMS and confidence thresholding would happen
        
        return cards
    
    def _mock_detection(self, image: Image.Image, game_type: str) -> List[Dict]:
        """Mock detection for testing without model"""
        # Return empty list - real implementation would use actual YOLO
        return []
    
    def _load_mahjong_labels(self) -> List[str]:
        """Load mahjong tile labels"""
        tiles = []
        # Man (Characters) 1-9
        for i in range(1, 10):
            tiles.append(f"{i}m")
        # Pin (Circles) 1-9
        for i in range(1, 10):
            tiles.append(f"{i}p")
        # Sou (Bamboos) 1-9
        for i in range(1, 10):
            tiles.append(f"{i}s")
        # Honors: East, South, West, North, White, Green, Red
        honors = ['East', 'South', 'West', 'North', 'White', 'Green', 'Red']
        tiles.extend(honors)
        return tiles
    
    def _load_guandan_labels(self) -> List[str]:
        """Load Guandan card labels"""
        ranks = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A']
        suits = ['♠', '♥', '♣', '♦']
        labels = [f"{s}{r}" for s in suits for r in ranks]
        labels.extend(['🃏', '🃟'])  # Red and Black jokers
        return labels
    
    def _load_poker_labels(self) -> List[str]:
        """Load poker card labels"""
        ranks = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A']
        suits = ['♠', '♥', '♣', '♦']
        return [f"{s}{r}" for s in suits for r in ranks]