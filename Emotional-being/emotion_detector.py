"""
emotion_detector.py — Real-time Emotion Detection
Uses Hugging Face Transformers for deep learning based emotion analysis.
Model: j-hartmann/emotion-english-distilroberta-base
"""

import os
# Fix for OpenMP duplicate library error on Windows
os.environ['KMP_DUPLICATE_LIB_OK'] = 'True'

import torch
import numpy as np
from transformers import pipeline

class EmotionDetector:
    def __init__(self, model_name="j-hartmann/emotion-english-distilroberta-base"):
        """
        Initializes the emotion detection pipeline.
        Uses GPU if available, otherwise defaults to CPU.
        """
        self.model_name = model_name
        try:
            # Check for GPU availability
            device = 0 if torch.cuda.is_available() else -1
            
            # Load the classification pipeline
            self.classifier = pipeline(
                "text-classification",
                model=self.model_name,
                return_all_scores=True,
                device=device
            )
            print(f"EmotionDetector: Model '{self.model_name}' loaded successfully on {'GPU' if device == 0 else 'CPU'}.")
        except Exception as e:
            print(f"EmotionDetector: Critical error loading model: {e}")
            self.classifier = None

    def detect_emotion(self, text: str) -> dict:
        """
        Detects emotions from user text.
        
        Args:
            text (str): The input text to analyze.
            
        Returns:
            dict: { "emotion": str, "confidence": float }
        """
        if not self.classifier:
            return {"emotion": "neutral", "confidence": 0.0}

        if not text or not text.strip():
            return {"emotion": "neutral", "confidence": 1.0}

        try:
            # Perform inference. Using top_k=None is the modern way to get all scores.
            results = self.classifier(text)
            
            # Handle different return formats (nested list vs flat list)
            if not results:
                return {"emotion": "neutral", "confidence": 0.0}
                
            # If results is [[{...}, {...}]] (nested), take the first inner list
            if isinstance(results[0], list):
                scores = results[0]
            else:
                # If results is [{...}, {...}] (flat)
                scores = results
            
            # Get the emotion with the highest confidence score
            best_match = max(scores, key=lambda x: x['score'])
            
            return {
                "emotion": best_match['label'],
                "confidence": round(float(best_match['score']), 2)
            }
            
        except Exception as e:
            print(f"EmotionDetector: Error detecting emotion: {e}")
            return {
                "emotion": "neutral",
                "confidence": 0.0
            }

# Global singleton instance for production use
_detector_instance = None

def get_emotion_detector():
    global _detector_instance
    if _detector_instance is None:
        _detector_instance = EmotionDetector()
    return _detector_instance

def detect_emotion(text: str) -> dict:
    """
    Main entry point for emotion detection.
    """
    detector = get_emotion_detector()
    return detector.detect_emotion(text)

if __name__ == "__main__":
    # Quick test
    test_text = "I am feeling so overwhelmed and tired today."
    result = detect_emotion(test_text)
    print(f"Text: {test_text}")
    print(f"Result: {result}")
