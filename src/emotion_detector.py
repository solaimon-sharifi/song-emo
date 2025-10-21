"""
Emotion Detection Module for AI Music Player

Analyzes facial expressions and biometric signals to detect user emotion state.
Returns structured EmotionState objects with confidence scores and metadata.
"""
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional, Dict, List
import random


class Mood(Enum):
    """Primary mood classifications"""
    HAPPY = "happy"
    SAD = "sad"
    FOCUSED = "focused"
    ENERGETIC = "energetic"
    CALM = "calm"
    NEUTRAL = "neutral"


@dataclass
class EmotionState:
    """Structured emotion detection result"""
    mood: Mood
    confidence: float  # 0.0 to 1.0
    intensity: float  # 0.0 to 1.0
    timestamp: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, float] = field(default_factory=dict)
    
    def __post_init__(self):
        """Validate ranges"""
        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError(f"Confidence must be 0.0-1.0, got {self.confidence}")
        if not 0.0 <= self.intensity <= 1.0:
            raise ValueError(f"Intensity must be 0.0-1.0, got {self.intensity}")
    
    def to_dict(self) -> dict:
        """Serialize to dict"""
        return {
            "mood": self.mood.value,
            "confidence": self.confidence,
            "intensity": self.intensity,
            "timestamp": self.timestamp.isoformat(),
            "metadata": self.metadata
        }


class EmotionDetector:
    """
    Emotion detection service (stub implementation).
    In production, would integrate with OpenCV/MediaPipe face mesh,
    or cloud vision APIs.
    """
    
    def __init__(self, confidence_threshold: float = 0.6):
        """
        Args:
            confidence_threshold: Minimum confidence to return a detection
        """
        if not 0.0 <= confidence_threshold <= 1.0:
            raise ValueError("Confidence threshold must be 0.0-1.0")
        self.confidence_threshold = confidence_threshold
        self._detection_history: List[EmotionState] = []
    
    def detect_emotion(
        self, 
        image_data: Optional[bytes] = None,
        face_landmarks: Optional[Dict] = None
    ) -> EmotionState:
        """
        Detect emotion from image or landmarks.
        
        Args:
            image_data: Raw image bytes (camera frame)
            face_landmarks: Pre-computed face mesh points
        
        Returns:
            EmotionState with mood classification
        
        Raises:
            ValueError: If no input provided or confidence too low
        """
        if image_data is None and face_landmarks is None:
            raise ValueError("Must provide image_data or face_landmarks")
        
        # Stub: simulate detection with random values
        # In production: run CNN/transformer model on face region
        mood = random.choice(list(Mood))
        confidence = random.uniform(0.5, 1.0)
        intensity = random.uniform(0.3, 0.95)
        
        if confidence < self.confidence_threshold:
            raise ValueError(
                f"Detection confidence {confidence:.2f} below threshold {self.confidence_threshold}"
            )
        
        state = EmotionState(
            mood=mood,
            confidence=confidence,
            intensity=intensity,
            metadata={
                "smile_score": random.uniform(0, 1),
                "eyebrow_raise": random.uniform(0, 1),
                "mouth_openness": random.uniform(0, 0.5)
            }
        )
        
        self._detection_history.append(state)
        return state
    
    def get_smoothed_emotion(self, window_size: int = 5) -> Optional[EmotionState]:
        """
        Return emotion smoothed over last N detections to reduce flicker.
        
        Args:
            window_size: Number of recent detections to average
        
        Returns:
            Averaged EmotionState or None if insufficient history
        """
        if len(self._detection_history) < window_size:
            return None
        
        recent = self._detection_history[-window_size:]
        
        # Find most common mood in window
        mood_counts = {}
        for state in recent:
            mood_counts[state.mood] = mood_counts.get(state.mood, 0) + 1
        
        dominant_mood = max(mood_counts, key=mood_counts.get)
        
        # Average confidence and intensity
        avg_confidence = sum(s.confidence for s in recent) / window_size
        avg_intensity = sum(s.intensity for s in recent) / window_size
        
        return EmotionState(
            mood=dominant_mood,
            confidence=avg_confidence,
            intensity=avg_intensity,
            metadata={"smoothed": True, "window_size": window_size}
        )
    
    def clear_history(self):
        """Reset detection history"""
        self._detection_history.clear()
    
    @property
    def history_length(self) -> int:
        """Number of stored detections"""
        return len(self._detection_history)
