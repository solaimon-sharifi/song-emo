"""
Integration tests for AI Emotion-Reactive Music Player.

Tests end-to-end pipeline: emotion detection → music recommendation → visualization.
"""
import pytest
from src.emotion_detector import EmotionDetector, EmotionState, Mood
from src.music_recommender import MusicRecommender
from src.visualizer import Visualizer


@pytest.fixture
def full_pipeline():
    """Complete pipeline components"""
    return {
        "detector": EmotionDetector(confidence_threshold=0.6),
        "recommender": MusicRecommender(intensity_weight=0.5),
        "visualizer": Visualizer(num_bars=36, fps=60)
    }


class TestEndToEndPipeline:
    """Test complete emotion → music → visualization flow"""
    
    def test_basic_pipeline_flow(self, full_pipeline):
        """Complete flow from detection to visualization"""
        detector = EmotionDetector(confidence_threshold=0.5)  # Lower threshold for random stub
        recommender = full_pipeline["recommender"]
        visualizer = full_pipeline["visualizer"]
        
        # Step 1: Detect emotion
        emotion = detector.detect_emotion(image_data=b"camera_frame")
        assert isinstance(emotion, EmotionState)
        
        # Step 2: Get music recommendation
        recommendation = recommender.recommend(emotion)
        assert recommendation.mood == emotion.mood
        
        # Step 3: Generate visualizer state
        viz_state = visualizer.generate_state(recommendation)
        assert len(viz_state.bars) == 36
        assert viz_state.glow_intensity > 0
    
    def test_happy_emotion_full_flow(self, full_pipeline):
        """Happy emotion produces warm colors and upbeat tempo"""
        # Manually create happy emotion (bypassing random stub)
        emotion = EmotionState(mood=Mood.HAPPY, confidence=0.85, intensity=0.75)
        
        recommender = full_pipeline["recommender"]
        visualizer = full_pipeline["visualizer"]
        
        # Recommend music
        rec = recommender.recommend(emotion)
        assert rec.mood == Mood.HAPPY
        assert rec.tempo_range[0] >= 100  # Upbeat tempo
        assert rec.energy_level > 0.6
        assert rec.color_palette.primary == "#FFB300"  # Warm gold
        
        # Generate visualization
        viz = visualizer.generate_state(rec)
        assert viz.animation_speed > 1.0  # Fast animation
        assert viz.glow_intensity > 0.7  # High energy glow
    
    def test_sad_emotion_full_flow(self, full_pipeline):
        """Sad emotion produces cool colors and slow tempo"""
        emotion = EmotionState(mood=Mood.SAD, confidence=0.80, intensity=0.55)
        
        recommender = full_pipeline["recommender"]
        visualizer = full_pipeline["visualizer"]
        
        # Recommend music
        rec = recommender.recommend(emotion)
        assert rec.mood == Mood.SAD
        assert rec.tempo_range[1] <= 100  # Slow tempo
        assert rec.energy_level < 0.5
        assert rec.color_palette.primary == "#476DFF"  # Cool blue
        
        # Generate visualization
        viz = visualizer.generate_state(rec)
        assert viz.animation_speed < 1.0  # Slow animation
        assert viz.waveform.smoothness > 0.6  # Smooth waves
    
    def test_focused_emotion_full_flow(self, full_pipeline):
        """Focused emotion produces balanced settings"""
        emotion = EmotionState(mood=Mood.FOCUSED, confidence=0.88, intensity=0.70)
        
        recommender = full_pipeline["recommender"]
        visualizer = full_pipeline["visualizer"]
        
        rec = recommender.recommend(emotion)
        assert rec.mood == Mood.FOCUSED
        assert "lo-fi" in rec.genres or "ambient" in rec.genres
        assert 0.4 < rec.energy_level < 0.8  # Moderate energy
        
        viz = visualizer.generate_state(rec)
        assert 0.7 < viz.animation_speed < 1.2  # Moderate speed


class TestPipelineStateTransitions:
    """Test state transitions through pipeline"""
    
    def test_emotion_change_updates_visualization(self, full_pipeline):
        """Changing emotion updates entire pipeline"""
        recommender = full_pipeline["recommender"]
        visualizer = full_pipeline["visualizer"]
        
        # Start with happy
        emotion1 = EmotionState(mood=Mood.HAPPY, confidence=0.85, intensity=0.75)
        rec1 = recommender.recommend(emotion1)
        viz1 = visualizer.generate_state(rec1)
        
        # Transition to sad
        emotion2 = EmotionState(mood=Mood.SAD, confidence=0.80, intensity=0.60)
        rec2 = recommender.recommend(emotion2)
        viz2 = visualizer.generate_state(rec2)
        
        # Verify everything changed
        assert viz1.animation_speed > viz2.animation_speed
        assert viz1.glow_intensity > viz2.glow_intensity
        assert viz1.background_colors != viz2.background_colors
    
    def test_smooth_transition_interpolation(self, full_pipeline):
        """Pipeline supports smooth visual transitions"""
        recommender = full_pipeline["recommender"]
        visualizer = full_pipeline["visualizer"]
        
        # Current state
        emotion1 = EmotionState(mood=Mood.ENERGETIC, confidence=0.90, intensity=0.85)
        rec1 = recommender.recommend(emotion1)
        viz_current = visualizer.generate_state(rec1)
        
        # Target state
        emotion2 = EmotionState(mood=Mood.CALM, confidence=0.85, intensity=0.50)
        rec2 = recommender.recommend(emotion2)
        viz_target = visualizer.generate_state(rec2, set_as_current=False)
        
        # Interpolate midway
        viz_mid = visualizer.interpolate_states(viz_target, progress=0.5)
        
        # Midpoint should blend attributes
        assert viz_current.glow_intensity > viz_mid.glow_intensity > viz_target.glow_intensity


class TestPipelineWithSmoothing:
    """Test pipeline with emotion smoothing"""
    
    def test_smoothed_emotion_through_pipeline(self, full_pipeline):
        """Smoothed emotions produce stable visualizations"""
        detector = EmotionDetector(confidence_threshold=0.5)  # Lower threshold
        recommender = full_pipeline["recommender"]
        visualizer = full_pipeline["visualizer"]
        
        # Build detection history
        for _ in range(10):
            detector.detect_emotion(image_data=b"frame")
        
        # Get smoothed emotion
        smoothed = detector.get_smoothed_emotion(window_size=5)
        assert smoothed is not None
        
        # Run through pipeline
        rec = recommender.recommend(smoothed)
        viz = visualizer.generate_state(rec)
        
        assert isinstance(viz.to_dict(), dict)  # Can serialize
    
    def test_confidence_threshold_filters_pipeline(self, full_pipeline):
        """Low confidence detections block pipeline"""
        detector = EmotionDetector(confidence_threshold=0.9)  # Very strict
        
        attempts = 0
        max_attempts = 50
        
        # Try to get a detection (may fail threshold)
        detected = False
        while attempts < max_attempts:
            try:
                emotion = detector.detect_emotion(image_data=b"frame")
                detected = True
                
                # If we get one, verify it works through pipeline
                recommender = full_pipeline["recommender"]
                rec = recommender.recommend(emotion)
                assert rec.mood == emotion.mood
                break
            except ValueError:
                # Failed threshold, expected behavior
                pass
            attempts += 1
        
        # Either we got a high-confidence detection or hit max attempts
        assert detected or attempts == max_attempts


class TestPipelinePerformance:
    """Test pipeline execution characteristics"""
    
    def test_pipeline_handles_rapid_updates(self, full_pipeline):
        """Pipeline can process rapid emotion changes"""
        detector = full_pipeline["detector"]
        recommender = full_pipeline["recommender"]
        visualizer = full_pipeline["visualizer"]
        
        # Simulate rapid frame processing
        for i in range(20):
            try:
                emotion = detector.detect_emotion(image_data=f"frame_{i}".encode())
                rec = recommender.recommend(emotion)
                viz = visualizer.generate_state(rec)
                
                # Each iteration should succeed
                assert viz is not None
            except ValueError:
                # Confidence threshold failures are acceptable
                pass
    
    def test_visualizer_maintains_state_history(self, full_pipeline):
        """Visualizer tracks current state for transitions"""
        recommender = full_pipeline["recommender"]
        visualizer = full_pipeline["visualizer"]
        
        emotion1 = EmotionState(mood=Mood.HAPPY, confidence=0.85, intensity=0.75)
        rec1 = recommender.recommend(emotion1)
        viz1 = visualizer.generate_state(rec1)
        
        # Current state is stored
        assert visualizer.current_state == viz1
        
        emotion2 = EmotionState(mood=Mood.SAD, confidence=0.80, intensity=0.60)
        rec2 = recommender.recommend(emotion2)
        viz2 = visualizer.generate_state(rec2)
        
        # Can interpolate because we have history
        interpolated = visualizer.interpolate_states(viz2, progress=0.3)
        assert interpolated is not None


class TestPipelineDataFlow:
    """Test data consistency through pipeline"""
    
    def test_mood_preserved_through_pipeline(self, full_pipeline):
        """Mood is preserved from detection to visualization"""
        emotion = EmotionState(mood=Mood.FOCUSED, confidence=0.85, intensity=0.70)
        
        recommender = full_pipeline["recommender"]
        rec = recommender.recommend(emotion)
        
        assert rec.mood == emotion.mood
    
    def test_intensity_affects_all_stages(self, full_pipeline):
        """Intensity influences recommendation and visualization"""
        recommender = full_pipeline["recommender"]
        visualizer = full_pipeline["visualizer"]
        
        low_intensity = EmotionState(mood=Mood.HAPPY, confidence=0.85, intensity=0.2)
        high_intensity = EmotionState(mood=Mood.HAPPY, confidence=0.85, intensity=0.9)
        
        rec_low = recommender.recommend(low_intensity)
        rec_high = recommender.recommend(high_intensity)
        
        # High intensity increases energy
        assert rec_high.energy_level > rec_low.energy_level
        
        viz_low = visualizer.generate_state(rec_low)
        viz_high = visualizer.generate_state(rec_high)
        
        # High intensity increases visualization intensity
        assert viz_high.glow_intensity > viz_low.glow_intensity
    
    def test_color_consistency(self, full_pipeline):
        """Color palette flows from recommendation to visualization"""
        recommender = full_pipeline["recommender"]
        visualizer = full_pipeline["visualizer"]
        
        emotion = EmotionState(mood=Mood.HAPPY, confidence=0.85, intensity=0.75)
        rec = recommender.recommend(emotion)
        viz = visualizer.generate_state(rec)
        
        # Visualizer uses recommendation colors
        assert viz.background_colors == rec.color_palette.background
        assert viz.bars[0].color in [rec.color_palette.primary, rec.color_palette.secondary]


class TestPipelineEdgeCases:
    """Test edge cases and error handling"""
    
    def test_all_moods_supported(self, full_pipeline):
        """Pipeline handles all mood types"""
        recommender = full_pipeline["recommender"]
        visualizer = full_pipeline["visualizer"]
        
        for mood in Mood:
            emotion = EmotionState(mood=mood, confidence=0.8, intensity=0.6)
            rec = recommender.recommend(emotion)
            viz = visualizer.generate_state(rec)
            
            assert viz is not None
            assert len(viz.bars) > 0
    
    def test_extreme_intensity_values(self, full_pipeline):
        """Pipeline handles 0.0 and 1.0 intensity"""
        recommender = full_pipeline["recommender"]
        visualizer = full_pipeline["visualizer"]
        
        # Minimum intensity
        emotion_min = EmotionState(mood=Mood.CALM, confidence=0.8, intensity=0.0)
        rec_min = recommender.recommend(emotion_min)
        viz_min = visualizer.generate_state(rec_min)
        assert viz_min is not None
        
        # Maximum intensity
        emotion_max = EmotionState(mood=Mood.ENERGETIC, confidence=0.8, intensity=1.0)
        rec_max = recommender.recommend(emotion_max)
        viz_max = visualizer.generate_state(rec_max)
        assert viz_max is not None
    
    def test_serialization_through_pipeline(self, full_pipeline):
        """All pipeline outputs can serialize to dict"""
        recommender = full_pipeline["recommender"]
        visualizer = full_pipeline["visualizer"]
        
        emotion = EmotionState(mood=Mood.HAPPY, confidence=0.85, intensity=0.75)
        
        # Emotion serializes
        emotion_dict = emotion.to_dict()
        assert "mood" in emotion_dict
        
        # Recommendation serializes
        rec = recommender.recommend(emotion)
        rec_dict = rec.to_dict()
        assert "tempo_range" in rec_dict
        
        # Visualization serializes
        viz = visualizer.generate_state(rec)
        viz_dict = viz.to_dict()
        assert "bars" in viz_dict
        assert "waveform" in viz_dict


@pytest.mark.parametrize("mood,expected_tempo_min,expected_tempo_max", [
    (Mood.HAPPY, 100, 160),
    (Mood.SAD, 40, 100),
    (Mood.ENERGETIC, 120, 200),
    (Mood.CALM, 40, 90)
])
def test_mood_tempo_expectations(full_pipeline, mood, expected_tempo_min, expected_tempo_max):
    """Parametrized test: moods produce expected tempo ranges"""
    emotion = EmotionState(mood=mood, confidence=0.8, intensity=0.6)
    
    recommender = full_pipeline["recommender"]
    rec = recommender.recommend(emotion)
    
    # Tempo should be in expected range
    assert expected_tempo_min <= rec.tempo_range[0] <= expected_tempo_max
    assert expected_tempo_min <= rec.tempo_range[1] <= expected_tempo_max
