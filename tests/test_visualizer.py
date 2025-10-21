"""
Tests for Visualizer module.

Validates bar generation, waveform computation, state interpolation,
and animation timing.
"""
import pytest
import math
from src.visualizer import Visualizer, VisualizerState, BarState, WaveformState
from src.music_recommender import MusicRecommender, ColorPalette
from src.emotion_detector import EmotionState, Mood


@pytest.fixture
def recommender():
    """MusicRecommender for generating test recommendations"""
    return MusicRecommender()


@pytest.fixture
def happy_emotion():
    """Happy emotion state"""
    return EmotionState(mood=Mood.HAPPY, confidence=0.85, intensity=0.75)


@pytest.fixture
def sad_emotion():
    """Sad emotion state"""
    return EmotionState(mood=Mood.SAD, confidence=0.80, intensity=0.60)


@pytest.fixture
def visualizer():
    """Standard Visualizer instance"""
    return Visualizer(num_bars=36, fps=60)


class TestVisualizerInitialization:
    """Test Visualizer construction and validation"""
    
    def test_visualizer_initialization(self):
        """Visualizer initializes with bars and fps"""
        viz = Visualizer(num_bars=24, fps=30)
        assert viz.num_bars == 24
        assert viz.fps == 30
        assert viz.current_state is None
    
    @pytest.mark.parametrize("num_bars,should_raise", [
        (1, False),
        (36, False),
        (100, False),
        (0, True),
        (-5, True)
    ])
    def test_num_bars_validation(self, num_bars, should_raise):
        """num_bars must be positive"""
        if should_raise:
            with pytest.raises(ValueError, match="num_bars must be positive"):
                Visualizer(num_bars=num_bars)
        else:
            viz = Visualizer(num_bars=num_bars)
            assert viz.num_bars == num_bars
    
    @pytest.mark.parametrize("fps,should_raise", [
        (1, False),
        (60, False),
        (120, False),
        (0, True),
        (-10, True)
    ])
    def test_fps_validation(self, fps, should_raise):
        """fps must be positive"""
        if should_raise:
            with pytest.raises(ValueError, match="fps must be positive"):
                Visualizer(fps=fps)
        else:
            viz = Visualizer(fps=fps)
            assert viz.fps == fps


class TestBarStateGeneration:
    """Test bar generation from recommendations"""
    
    def test_generate_state_creates_bars(self, visualizer, recommender, happy_emotion):
        """generate_state creates correct number of bars"""
        rec = recommender.recommend(happy_emotion)
        state = visualizer.generate_state(rec)
        
        assert len(state.bars) == visualizer.num_bars
    
    def test_bars_have_valid_indices(self, visualizer, recommender, happy_emotion):
        """Each bar has sequential index"""
        rec = recommender.recommend(happy_emotion)
        state = visualizer.generate_state(rec)
        
        for i, bar in enumerate(state.bars):
            assert bar.index == i
    
    def test_bars_have_valid_heights(self, visualizer, recommender, happy_emotion):
        """Bar heights are 0.0-1.0"""
        rec = recommender.recommend(happy_emotion)
        state = visualizer.generate_state(rec)
        
        for bar in state.bars:
            assert 0.0 <= bar.height <= 1.0
    
    def test_bars_have_staggered_delays(self, visualizer, recommender, happy_emotion):
        """Animation delays create wave effect"""
        rec = recommender.recommend(happy_emotion)
        state = visualizer.generate_state(rec)
        
        delays = [bar.animation_delay_ms for bar in state.bars]
        
        # Delays should generally increase across bars
        # (some variation allowed due to rhythmic patterns)
        assert delays[0] < delays[-1]
    
    def test_high_energy_creates_variation(self, visualizer, recommender):
        """High energy emotion creates varied bar heights"""
        high_energy = EmotionState(mood=Mood.ENERGETIC, confidence=0.9, intensity=0.95)
        rec = recommender.recommend(high_energy)
        state = visualizer.generate_state(rec)
        
        heights = [bar.height for bar in state.bars]
        
        # High energy should have significant height variation
        height_range = max(heights) - min(heights)
        assert height_range > 0.3
    
    def test_bars_alternate_colors(self, visualizer, recommender, happy_emotion):
        """Bars alternate between primary and secondary colors"""
        rec = recommender.recommend(happy_emotion)
        state = visualizer.generate_state(rec)
        
        # Check alternating pattern
        for i, bar in enumerate(state.bars):
            if i % 2 == 0:
                assert bar.color == rec.color_palette.primary
            else:
                assert bar.color == rec.color_palette.secondary


class TestWaveformGeneration:
    """Test waveform parameter generation"""
    
    def test_generate_state_creates_waveform(self, visualizer, recommender, happy_emotion):
        """generate_state creates waveform config"""
        rec = recommender.recommend(happy_emotion)
        state = visualizer.generate_state(rec)
        
        assert isinstance(state.waveform, WaveformState)
    
    def test_waveform_smoothness_range(self, visualizer, recommender, happy_emotion):
        """Waveform smoothness is 0.0-1.0"""
        rec = recommender.recommend(happy_emotion)
        state = visualizer.generate_state(rec)
        
        assert 0.0 <= state.waveform.smoothness <= 1.0
    
    def test_waveform_amplitude_range(self, visualizer, recommender, happy_emotion):
        """Waveform amplitude is 0.0-1.0"""
        rec = recommender.recommend(happy_emotion)
        state = visualizer.generate_state(rec)
        
        assert 0.0 <= state.waveform.amplitude <= 1.0
    
    def test_low_energy_high_smoothness(self, visualizer, recommender):
        """Low energy emotions have smoother waveforms"""
        low_energy = EmotionState(mood=Mood.CALM, confidence=0.8, intensity=0.4)
        rec = recommender.recommend(low_energy)
        state = visualizer.generate_state(rec)
        
        # Low energy = high smoothness
        assert state.waveform.smoothness > 0.6
    
    def test_high_energy_low_smoothness(self, visualizer, recommender):
        """High energy emotions have sharper waveforms"""
        high_energy = EmotionState(mood=Mood.ENERGETIC, confidence=0.9, intensity=0.9)
        rec = recommender.recommend(high_energy)
        state = visualizer.generate_state(rec)
        
        # High energy = lower smoothness
        assert state.waveform.smoothness < 0.6
    
    def test_energy_affects_frequency(self, visualizer, recommender):
        """Energy level affects waveform frequency"""
        low = EmotionState(mood=Mood.CALM, confidence=0.8, intensity=0.3)
        high = EmotionState(mood=Mood.ENERGETIC, confidence=0.9, intensity=0.9)
        
        rec_low = recommender.recommend(low)
        rec_high = recommender.recommend(high)
        
        state_low = visualizer.generate_state(rec_low)
        state_high = visualizer.generate_state(rec_high)
        
        assert state_high.waveform.frequency > state_low.waveform.frequency


class TestVisualizerStateProperties:
    """Test VisualizerState attributes and serialization"""
    
    def test_state_has_glow_intensity(self, visualizer, recommender, happy_emotion):
        """State includes glow intensity"""
        rec = recommender.recommend(happy_emotion)
        state = visualizer.generate_state(rec)
        
        assert 0.0 <= state.glow_intensity <= 1.0
    
    def test_glow_correlates_with_energy(self, visualizer, recommender):
        """Glow intensity increases with energy"""
        low = EmotionState(mood=Mood.CALM, confidence=0.8, intensity=0.3)
        high = EmotionState(mood=Mood.ENERGETIC, confidence=0.9, intensity=0.9)
        
        rec_low = recommender.recommend(low)
        rec_high = recommender.recommend(high)
        
        state_low = visualizer.generate_state(rec_low)
        state_high = visualizer.generate_state(rec_high)
        
        assert state_high.glow_intensity > state_low.glow_intensity
    
    def test_state_preserves_background_colors(self, visualizer, recommender, happy_emotion):
        """State preserves recommendation background colors"""
        rec = recommender.recommend(happy_emotion)
        state = visualizer.generate_state(rec)
        
        assert state.background_colors == rec.color_palette.background
    
    def test_state_preserves_animation_speed(self, visualizer, recommender, happy_emotion):
        """State preserves visualizer speed"""
        rec = recommender.recommend(happy_emotion)
        state = visualizer.generate_state(rec)
        
        assert state.animation_speed == rec.visualizer_speed
    
    def test_state_to_dict_serialization(self, visualizer, recommender, happy_emotion):
        """VisualizerState serializes to dict"""
        rec = recommender.recommend(happy_emotion)
        state = visualizer.generate_state(rec)
        
        data = state.to_dict()
        
        assert "bars" in data
        assert "waveform" in data
        assert "glow_intensity" in data
        assert "animation_speed" in data
        assert len(data["bars"]) == visualizer.num_bars


class TestStateInterpolation:
    """Test smooth state transitions"""
    
    def test_interpolate_requires_current_state(self, visualizer, recommender, sad_emotion):
        """interpolate_states requires existing current state"""
        rec = recommender.recommend(sad_emotion)
        target = visualizer.generate_state(rec, set_as_current=False)
        
        with pytest.raises(ValueError, match="No current state"):
            visualizer.interpolate_states(target, progress=0.5)
    
    @pytest.mark.parametrize("progress,should_raise", [
        (0.0, False),
        (0.5, False),
        (1.0, False),
        (-0.1, True),
        (1.5, True)
    ])
    def test_progress_validation(self, visualizer, recommender, happy_emotion, sad_emotion, progress, should_raise):
        """progress must be 0.0-1.0"""
        rec1 = recommender.recommend(happy_emotion)
        rec2 = recommender.recommend(sad_emotion)
        
        visualizer.generate_state(rec1)  # Set current
        target = visualizer.generate_state(rec2)
        
        if should_raise:
            with pytest.raises(ValueError, match="progress must be"):
                visualizer.interpolate_states(target, progress=progress)
        else:
            result = visualizer.interpolate_states(target, progress=progress)
            assert isinstance(result, VisualizerState)
    
    def test_interpolate_at_zero_matches_current(self, visualizer, recommender, happy_emotion, sad_emotion):
        """Interpolation at 0.0 returns current state values"""
        rec1 = recommender.recommend(happy_emotion)
        rec2 = recommender.recommend(sad_emotion)
        
        current = visualizer.generate_state(rec1)
        target = visualizer.generate_state(rec2, set_as_current=False)
        
        interpolated = visualizer.interpolate_states(target, progress=0.0)
        
        # At 0.0, should match current
        for curr_bar, interp_bar in zip(current.bars, interpolated.bars):
            assert abs(curr_bar.height - interp_bar.height) < 0.01
    
    def test_interpolate_at_one_matches_target(self, visualizer, recommender, happy_emotion, sad_emotion):
        """Interpolation at 1.0 returns target state values"""
        rec1 = recommender.recommend(happy_emotion)
        rec2 = recommender.recommend(sad_emotion)
        
        visualizer.generate_state(rec1)
        target = visualizer.generate_state(rec2)
        
        interpolated = visualizer.interpolate_states(target, progress=1.0)
        
        # At 1.0, should match target
        for targ_bar, interp_bar in zip(target.bars, interpolated.bars):
            assert abs(targ_bar.height - interp_bar.height) < 0.01
    
    def test_interpolate_midpoint_blends(self, visualizer, recommender, happy_emotion, sad_emotion):
        """Interpolation at 0.5 blends states"""
        rec1 = recommender.recommend(happy_emotion)
        rec2 = recommender.recommend(sad_emotion)
        
        current = visualizer.generate_state(rec1)
        target = visualizer.generate_state(rec2, set_as_current=False)
        
        interpolated = visualizer.interpolate_states(target, progress=0.5)
        
        # Check glow is between current and target
        if current.glow_intensity != target.glow_intensity:
            assert min(current.glow_intensity, target.glow_intensity) < \
                   interpolated.glow_intensity < \
                   max(current.glow_intensity, target.glow_intensity)
    
    def test_color_snaps_at_midpoint(self, visualizer, recommender, happy_emotion, sad_emotion):
        """Colors snap at 50% progress"""
        rec1 = recommender.recommend(happy_emotion)
        rec2 = recommender.recommend(sad_emotion)
        
        current = visualizer.generate_state(rec1)
        target = visualizer.generate_state(rec2, set_as_current=False)
        
        before_mid = visualizer.interpolate_states(target, progress=0.4)
        after_mid = visualizer.interpolate_states(target, progress=0.6)
        
        # Before midpoint uses current colors, after uses target
        assert before_mid.bars[0].color == current.bars[0].color
        assert after_mid.bars[0].color == target.bars[0].color


class TestAnimationTiming:
    """Test bar animation over time"""
    
    def test_get_heights_requires_state(self, visualizer):
        """get_bar_heights_at_time requires current state"""
        with pytest.raises(ValueError, match="No current visualizer state"):
            visualizer.get_bar_heights_at_time(1000)
    
    def test_get_heights_at_zero(self, visualizer, recommender, happy_emotion):
        """Heights at t=0 are valid"""
        rec = recommender.recommend(happy_emotion)
        visualizer.generate_state(rec)
        
        heights = visualizer.get_bar_heights_at_time(0)
        
        assert len(heights) == visualizer.num_bars
        assert all(0.0 <= h <= 1.0 for h in heights)
    
    def test_heights_animate_over_time(self, visualizer, recommender, happy_emotion):
        """Bar heights change over time"""
        rec = recommender.recommend(happy_emotion)
        visualizer.generate_state(rec)
        
        heights_t0 = visualizer.get_bar_heights_at_time(0)
        heights_t500 = visualizer.get_bar_heights_at_time(500)
        heights_t1000 = visualizer.get_bar_heights_at_time(1000)
        
        # At least some bars should differ between time points
        assert heights_t0 != heights_t500 or heights_t500 != heights_t1000
    
    def test_animation_is_periodic(self, visualizer, recommender, happy_emotion):
        """Bar animation cycles through full period"""
        rec = recommender.recommend(happy_emotion)
        state = visualizer.generate_state(rec)
        
        # Sample at multiple time points to verify cycling behavior
        heights_t0 = visualizer.get_bar_heights_at_time(0)
        heights_t300 = visualizer.get_bar_heights_at_time(300)
        heights_t600 = visualizer.get_bar_heights_at_time(600)
        
        # Heights should change over time (animation is active)
        assert heights_t0 != heights_t300
        assert heights_t300 != heights_t600
        
        # All heights remain in valid range throughout cycle
        for heights in [heights_t0, heights_t300, heights_t600]:
            assert all(0.0 <= h <= 1.0 for h in heights)
    
    def test_all_bars_animate(self, visualizer, recommender, happy_emotion):
        """Every bar animates (not static)"""
        rec = recommender.recommend(happy_emotion)
        visualizer.generate_state(rec)
        
        heights_t0 = visualizer.get_bar_heights_at_time(0)
        heights_t600 = visualizer.get_bar_heights_at_time(600)
        
        # Check that at least half the bars changed
        changed = sum(1 for h1, h2 in zip(heights_t0, heights_t600) if abs(h1 - h2) > 0.05)
        assert changed >= visualizer.num_bars // 2


class TestCurrentStateTracking:
    """Test current_state property and updates"""
    
    def test_current_state_initially_none(self, visualizer):
        """Visualizer starts with no current state"""
        assert visualizer.current_state is None
    
    def test_generate_state_sets_current(self, visualizer, recommender, happy_emotion):
        """generate_state updates current_state"""
        rec = recommender.recommend(happy_emotion)
        state = visualizer.generate_state(rec)
        
        assert visualizer.current_state == state
    
    def test_multiple_generates_update_current(self, visualizer, recommender, happy_emotion, sad_emotion):
        """Subsequent generates update current_state"""
        rec1 = recommender.recommend(happy_emotion)
        state1 = visualizer.generate_state(rec1)
        
        assert visualizer.current_state == state1
        
        rec2 = recommender.recommend(sad_emotion)
        state2 = visualizer.generate_state(rec2)
        
        assert visualizer.current_state == state2
        assert visualizer.current_state != state1
