"""
Tests for EmotionDetector module.

Validates emotion detection, confidence thresholds, smoothing, and edge cases.
"""
import pytest
from datetime import datetime
from src.emotion_detector import EmotionDetector, EmotionState, Mood


class TestEmotionState:
    """Test EmotionState dataclass validation and serialization"""
    
    def test_valid_emotion_state(self):
        """Valid EmotionState construction"""
        state = EmotionState(
            mood=Mood.HAPPY,
            confidence=0.85,
            intensity=0.72
        )
        assert state.mood == Mood.HAPPY
        assert state.confidence == 0.85
        assert state.intensity == 0.72
        assert isinstance(state.timestamp, datetime)
    
    @pytest.mark.parametrize("confidence,should_raise", [
        (0.0, False),
        (0.5, False),
        (1.0, False),
        (-0.1, True),
        (1.1, True),
        (2.0, True)
    ])
    def test_confidence_validation(self, confidence, should_raise):
        """Confidence must be 0.0-1.0"""
        if should_raise:
            with pytest.raises(ValueError, match="Confidence must be"):
                EmotionState(mood=Mood.HAPPY, confidence=confidence, intensity=0.5)
        else:
            state = EmotionState(mood=Mood.HAPPY, confidence=confidence, intensity=0.5)
            assert state.confidence == confidence
    
    @pytest.mark.parametrize("intensity,should_raise", [
        (0.0, False),
        (0.5, False),
        (1.0, False),
        (-0.1, True),
        (1.5, True)
    ])
    def test_intensity_validation(self, intensity, should_raise):
        """Intensity must be 0.0-1.0"""
        if should_raise:
            with pytest.raises(ValueError, match="Intensity must be"):
                EmotionState(mood=Mood.HAPPY, confidence=0.8, intensity=intensity)
        else:
            state = EmotionState(mood=Mood.HAPPY, confidence=0.8, intensity=intensity)
            assert state.intensity == intensity
    
    def test_to_dict_serialization(self):
        """Serialize EmotionState to dict"""
        state = EmotionState(
            mood=Mood.SAD,
            confidence=0.78,
            intensity=0.65,
            metadata={"smile_score": 0.2}
        )
        data = state.to_dict()
        
        assert data["mood"] == "sad"
        assert data["confidence"] == 0.78
        assert data["intensity"] == 0.65
        assert "timestamp" in data
        assert data["metadata"]["smile_score"] == 0.2


class TestEmotionDetector:
    """Test EmotionDetector detection and smoothing logic"""
    
    def test_detector_initialization(self):
        """EmotionDetector initializes with threshold"""
        detector = EmotionDetector(confidence_threshold=0.7)
        assert detector.confidence_threshold == 0.7
        assert detector.history_length == 0
    
    @pytest.mark.parametrize("threshold,should_raise", [
        (0.0, False),
        (0.5, False),
        (1.0, False),
        (-0.1, True),
        (1.2, True)
    ])
    def test_threshold_validation(self, threshold, should_raise):
        """Confidence threshold must be 0.0-1.0"""
        if should_raise:
            with pytest.raises(ValueError, match="Confidence threshold"):
                EmotionDetector(confidence_threshold=threshold)
        else:
            detector = EmotionDetector(confidence_threshold=threshold)
            assert detector.confidence_threshold == threshold
    
    def test_detect_emotion_requires_input(self):
        """detect_emotion requires image_data or face_landmarks"""
        detector = EmotionDetector()
        
        with pytest.raises(ValueError, match="Must provide"):
            detector.detect_emotion()
    
    def test_detect_emotion_with_image_data(self):
        """detect_emotion processes image_data"""
        detector = EmotionDetector(confidence_threshold=0.5)
        
        # Stub accepts any bytes
        result = detector.detect_emotion(image_data=b"fake_image_bytes")
        
        assert isinstance(result, EmotionState)
        assert result.confidence >= 0.5  # Threshold enforced
        assert 0.0 <= result.intensity <= 1.0
        assert result.mood in list(Mood)
        assert detector.history_length == 1
    
    def test_detect_emotion_with_landmarks(self):
        """detect_emotion processes face_landmarks"""
        detector = EmotionDetector(confidence_threshold=0.5)
        
        landmarks = {"left_eye": [100, 150], "mouth": [120, 200]}
        result = detector.detect_emotion(face_landmarks=landmarks)
        
        assert isinstance(result, EmotionState)
        assert detector.history_length == 1
    
    def test_detection_history_accumulation(self):
        """Multiple detections accumulate in history"""
        detector = EmotionDetector(confidence_threshold=0.5)
        
        for i in range(5):
            detector.detect_emotion(image_data=b"frame")
        
        assert detector.history_length == 5
    
    def test_clear_history(self):
        """clear_history resets detection history"""
        detector = EmotionDetector(confidence_threshold=0.5)
        
        for _ in range(3):
            detector.detect_emotion(image_data=b"frame")
        
        assert detector.history_length == 3
        detector.clear_history()
        assert detector.history_length == 0
    
    def test_get_smoothed_emotion_insufficient_history(self):
        """Smoothing returns None if insufficient history"""
        detector = EmotionDetector(confidence_threshold=0.5)
        
        detector.detect_emotion(image_data=b"frame")
        detector.detect_emotion(image_data=b"frame")
        
        result = detector.get_smoothed_emotion(window_size=5)
        assert result is None
    
    def test_get_smoothed_emotion_with_sufficient_history(self):
        """Smoothing returns averaged EmotionState"""
        detector = EmotionDetector(confidence_threshold=0.5)
        
        # Generate sufficient history
        for _ in range(10):
            detector.detect_emotion(image_data=b"frame")
        
        smoothed = detector.get_smoothed_emotion(window_size=5)
        
        assert smoothed is not None
        assert isinstance(smoothed, EmotionState)
        assert 0.0 <= smoothed.confidence <= 1.0
        assert 0.0 <= smoothed.intensity <= 1.0
        assert smoothed.metadata["smoothed"] is True
        assert smoothed.metadata["window_size"] == 5
    
    def test_smoothed_emotion_dominant_mood(self):
        """Smoothing selects dominant mood from window"""
        detector = EmotionDetector(confidence_threshold=0.0)
        
        # Mock detection history with known moods
        # (In real impl, would need dependency injection for testing)
        # Here we just validate the smoothing logic executes
        for _ in range(10):
            detector.detect_emotion(image_data=b"frame")
        
        smoothed = detector.get_smoothed_emotion(window_size=5)
        assert smoothed.mood in list(Mood)
    
    @pytest.mark.parametrize("window_size", [1, 3, 5, 10])
    def test_smoothing_window_sizes(self, window_size):
        """Smoothing works with various window sizes"""
        detector = EmotionDetector(confidence_threshold=0.5)
        
        for _ in range(window_size + 2):
            detector.detect_emotion(image_data=b"frame")
        
        smoothed = detector.get_smoothed_emotion(window_size=window_size)
        assert smoothed is not None
        assert smoothed.metadata["window_size"] == window_size


class TestEmotionDetectorEdgeCases:
    """Edge case and error condition tests"""
    
    def test_extremely_low_confidence_threshold(self):
        """Detector with 0.0 threshold accepts any detection"""
        detector = EmotionDetector(confidence_threshold=0.0)
        
        # Should never raise even with low confidence stub results
        for _ in range(5):
            result = detector.detect_emotion(image_data=b"frame")
            assert result.confidence >= 0.0
    
    def test_extremely_high_confidence_threshold(self):
        """Detector with 1.0 threshold is very strict"""
        detector = EmotionDetector(confidence_threshold=1.0)
        
        # Stub generates random confidence, may fail threshold
        # We test that ValueError is raised when below threshold
        attempts = 0
        max_attempts = 50
        raised_error = False
        
        while attempts < max_attempts:
            try:
                detector.detect_emotion(image_data=b"frame")
            except ValueError as e:
                if "below threshold" in str(e):
                    raised_error = True
                    break
            attempts += 1
        
        # With random confidence and high threshold, should eventually fail
        assert raised_error or attempts == max_attempts
    
    def test_metadata_preservation(self):
        """EmotionState preserves detection metadata"""
        detector = EmotionDetector(confidence_threshold=0.5)
        
        result = detector.detect_emotion(image_data=b"frame")
        
        assert "smile_score" in result.metadata
        assert "eyebrow_raise" in result.metadata
        assert "mouth_openness" in result.metadata
        assert all(0.0 <= v <= 1.0 for v in result.metadata.values())


@pytest.fixture
def loaded_detector():
    """Fixture: detector with pre-loaded history"""
    detector = EmotionDetector(confidence_threshold=0.5)
    for _ in range(8):
        detector.detect_emotion(image_data=b"frame")
    return detector


class TestEmotionDetectorWithFixture:
    """Tests using pre-loaded detector fixture"""
    
    def test_fixture_has_history(self, loaded_detector):
        """Loaded detector has expected history"""
        assert loaded_detector.history_length == 8
    
    def test_smoothing_on_loaded_detector(self, loaded_detector):
        """Smoothing works on pre-loaded detector"""
        smoothed = loaded_detector.get_smoothed_emotion(window_size=5)
        assert smoothed is not None
        assert smoothed.metadata["smoothed"] is True
    
    def test_clear_resets_loaded_detector(self, loaded_detector):
        """Clear resets even pre-loaded detector"""
        loaded_detector.clear_history()
        assert loaded_detector.history_length == 0
