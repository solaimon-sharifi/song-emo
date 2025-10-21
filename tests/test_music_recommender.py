"""
Tests for MusicRecommender module.

Validates mood-to-music mapping, color palettes, tempo calculation,
intensity adjustments, and mood blending.
"""
import pytest
import json
from pathlib import Path
from src.music_recommender import MusicRecommender, MusicRecommendation, ColorPalette
from src.emotion_detector import EmotionState, Mood


@pytest.fixture
def emotion_fixtures():
    """Load emotion test fixtures"""
    fixture_path = Path(__file__).parent / "fixtures" / "emotion_samples.json"
    with open(fixture_path) as f:
        return json.load(f)


@pytest.fixture
def recommender():
    """Standard MusicRecommender instance"""
    return MusicRecommender(intensity_weight=0.5)


class TestColorPalette:
    """Test ColorPalette dataclass"""
    
    def test_color_palette_creation(self):
        """Create ColorPalette with hex colors"""
        palette = ColorPalette(
            primary="#FFB300",
            secondary="#FF6EC7",
            accent="#FF7A00",
            glow="#FF9940",
            background=["#1a0b00", "#3b1200"]
        )
        assert palette.primary == "#FFB300"
        assert len(palette.background) == 2
    
    def test_color_palette_to_dict(self):
        """Serialize ColorPalette to dict"""
        palette = ColorPalette(
            primary="#FFB300",
            secondary="#FF6EC7",
            accent="#FF7A00",
            glow="#FF9940"
        )
        data = palette.to_dict()
        assert data["primary"] == "#FFB300"
        assert "glow" in data


class TestMusicRecommendation:
    """Test MusicRecommendation dataclass"""
    
    def test_recommendation_creation(self):
        """Create MusicRecommendation with all attributes"""
        palette = ColorPalette(
            primary="#FFB300",
            secondary="#FF6EC7",
            accent="#FF7A00",
            glow="#FF9940"
        )
        
        rec = MusicRecommendation(
            mood=Mood.HAPPY,
            tempo_range=(120, 140),
            genres=["pop", "dance"],
            energy_level=0.85,
            color_palette=palette,
            visualizer_speed=1.4,
            playlist_ids=["happy-pop-2024"]
        )
        
        assert rec.mood == Mood.HAPPY
        assert rec.tempo_range == (120, 140)
        assert rec.energy_level == 0.85
        assert rec.visualizer_speed == 1.4
    
    def test_recommendation_to_dict(self):
        """Serialize MusicRecommendation to dict"""
        palette = ColorPalette(
            primary="#FFB300",
            secondary="#FF6EC7",
            accent="#FF7A00",
            glow="#FF9940"
        )
        
        rec = MusicRecommendation(
            mood=Mood.HAPPY,
            tempo_range=(120, 140),
            genres=["pop"],
            energy_level=0.85,
            color_palette=palette,
            visualizer_speed=1.4
        )
        
        data = rec.to_dict()
        assert data["mood"] == "happy"
        assert data["tempo_range"] == [120, 140]
        assert "color_palette" in data
        assert data["color_palette"]["primary"] == "#FFB300"


class TestMusicRecommender:
    """Test MusicRecommender core functionality"""
    
    def test_recommender_initialization(self):
        """MusicRecommender initializes with intensity_weight"""
        recommender = MusicRecommender(intensity_weight=0.7)
        assert recommender.intensity_weight == 0.7
    
    @pytest.mark.parametrize("weight,should_raise", [
        (0.0, False),
        (0.5, False),
        (1.0, False),
        (-0.1, True),
        (1.5, True)
    ])
    def test_intensity_weight_validation(self, weight, should_raise):
        """intensity_weight must be 0.0-1.0"""
        if should_raise:
            with pytest.raises(ValueError, match="intensity_weight"):
                MusicRecommender(intensity_weight=weight)
        else:
            rec = MusicRecommender(intensity_weight=weight)
            assert rec.intensity_weight == weight
    
    @pytest.mark.parametrize("mood,expected_genres", [
        (Mood.HAPPY, ["pop", "dance", "funk", "indie"]),
        (Mood.SAD, ["ambient", "acoustic", "lo-fi", "classical"]),
        (Mood.FOCUSED, ["lo-fi", "electronic", "ambient", "instrumental"]),
        (Mood.ENERGETIC, ["EDM", "drum and bass", "rock", "hip-hop"]),
        (Mood.CALM, ["ambient", "new age", "nature sounds", "meditation"]),
        (Mood.NEUTRAL, ["pop", "indie", "acoustic", "jazz"])
    ])
    def test_mood_genre_mapping(self, recommender, mood, expected_genres):
        """Each mood maps to correct genres"""
        emotion = EmotionState(mood=mood, confidence=0.8, intensity=0.5)
        rec = recommender.recommend(emotion)
        
        assert rec.genres == expected_genres
    
    @pytest.mark.parametrize("mood,min_tempo,max_tempo", [
        (Mood.HAPPY, 120, 140),
        (Mood.SAD, 60, 85),
        (Mood.FOCUSED, 90, 110),
        (Mood.ENERGETIC, 140, 180),
        (Mood.CALM, 50, 75),
        (Mood.NEUTRAL, 85, 115)
    ])
    def test_mood_tempo_ranges(self, recommender, mood, min_tempo, max_tempo):
        """Each mood has correct base tempo range"""
        emotion = EmotionState(mood=mood, confidence=0.8, intensity=0.5)
        rec = recommender.recommend(emotion)
        
        # Intensity adjustment may shift tempo slightly
        # Check it's in the ballpark
        assert rec.tempo_range[0] >= min_tempo - 20
        assert rec.tempo_range[1] <= max_tempo + 20
    
    def test_high_intensity_increases_tempo(self, recommender):
        """High intensity emotion increases tempo"""
        low_intensity = EmotionState(mood=Mood.HAPPY, confidence=0.8, intensity=0.2)
        high_intensity = EmotionState(mood=Mood.HAPPY, confidence=0.8, intensity=0.9)
        
        rec_low = recommender.recommend(low_intensity)
        rec_high = recommender.recommend(high_intensity)
        
        # High intensity should shift tempo upward
        assert rec_high.tempo_range[0] >= rec_low.tempo_range[0]
        assert rec_high.tempo_range[1] >= rec_low.tempo_range[1]
    
    def test_intensity_affects_energy_level(self, recommender):
        """Intensity modulates energy level"""
        low_intensity = EmotionState(mood=Mood.HAPPY, confidence=0.8, intensity=0.3)
        high_intensity = EmotionState(mood=Mood.HAPPY, confidence=0.8, intensity=0.9)
        
        rec_low = recommender.recommend(low_intensity)
        rec_high = recommender.recommend(high_intensity)
        
        assert rec_high.energy_level > rec_low.energy_level
    
    def test_intensity_affects_visualizer_speed(self, recommender):
        """Intensity modulates visualizer animation speed"""
        low_intensity = EmotionState(mood=Mood.HAPPY, confidence=0.8, intensity=0.3)
        high_intensity = EmotionState(mood=Mood.HAPPY, confidence=0.8, intensity=0.9)
        
        rec_low = recommender.recommend(low_intensity)
        rec_high = recommender.recommend(high_intensity)
        
        assert rec_high.visualizer_speed > rec_low.visualizer_speed
    
    @pytest.mark.parametrize("mood", list(Mood))
    def test_all_moods_have_playlists(self, recommender, mood):
        """Every mood returns playlist IDs"""
        emotion = EmotionState(mood=mood, confidence=0.8, intensity=0.5)
        rec = recommender.recommend(emotion)
        
        assert len(rec.playlist_ids) > 0
        assert all(isinstance(pid, str) for pid in rec.playlist_ids)
    
    def test_happy_color_palette(self, recommender, emotion_fixtures):
        """Happy mood returns warm orange/pink/gold palette"""
        emotion = EmotionState(mood=Mood.HAPPY, confidence=0.8, intensity=0.7)
        rec = recommender.recommend(emotion)
        
        expected = emotion_fixtures["color_palettes"]["happy"]
        assert rec.color_palette.primary == expected["primary"]
        assert rec.color_palette.glow == expected["glow"]
    
    def test_sad_color_palette(self, recommender, emotion_fixtures):
        """Sad mood returns blue/purple palette"""
        emotion = EmotionState(mood=Mood.SAD, confidence=0.8, intensity=0.6)
        rec = recommender.recommend(emotion)
        
        expected = emotion_fixtures["color_palettes"]["sad"]
        assert rec.color_palette.primary == expected["primary"]
    
    def test_recommendation_returns_correct_mood(self, recommender):
        """Recommendation preserves input mood"""
        emotion = EmotionState(mood=Mood.FOCUSED, confidence=0.85, intensity=0.65)
        rec = recommender.recommend(emotion)
        
        assert rec.mood == Mood.FOCUSED


class TestMoodBlending:
    """Test mood blending functionality"""
    
    def test_blend_moods_basic(self, recommender):
        """Blend two emotions with default ratio"""
        primary = EmotionState(mood=Mood.HAPPY, confidence=0.8, intensity=0.7)
        secondary = EmotionState(mood=Mood.CALM, confidence=0.6, intensity=0.5)
        
        blended = recommender.blend_moods(primary, secondary, blend_ratio=0.7)
        
        assert blended.mood == Mood.HAPPY  # Dominant mood
        assert isinstance(blended, MusicRecommendation)
    
    @pytest.mark.parametrize("ratio,should_raise", [
        (0.0, False),
        (0.5, False),
        (1.0, False),
        (-0.1, True),
        (1.2, True)
    ])
    def test_blend_ratio_validation(self, recommender, ratio, should_raise):
        """blend_ratio must be 0.0-1.0"""
        primary = EmotionState(mood=Mood.HAPPY, confidence=0.8, intensity=0.7)
        secondary = EmotionState(mood=Mood.CALM, confidence=0.6, intensity=0.5)
        
        if should_raise:
            with pytest.raises(ValueError, match="blend_ratio"):
                recommender.blend_moods(primary, secondary, blend_ratio=ratio)
        else:
            blended = recommender.blend_moods(primary, secondary, blend_ratio=ratio)
            assert blended is not None
    
    def test_blend_tempo_interpolation(self, recommender):
        """Blended tempo is interpolated between moods"""
        happy = EmotionState(mood=Mood.HAPPY, confidence=0.8, intensity=0.5)
        sad = EmotionState(mood=Mood.SAD, confidence=0.8, intensity=0.5)
        
        rec_happy = recommender.recommend(happy)
        rec_sad = recommender.recommend(sad)
        blended = recommender.blend_moods(happy, sad, blend_ratio=0.5)
        
        # Blended tempo should be between happy and sad
        assert blended.tempo_range[0] < rec_happy.tempo_range[0]
        assert blended.tempo_range[0] > rec_sad.tempo_range[0]
    
    def test_blend_energy_interpolation(self, recommender):
        """Blended energy is interpolated"""
        energetic = EmotionState(mood=Mood.ENERGETIC, confidence=0.8, intensity=0.8)
        calm = EmotionState(mood=Mood.CALM, confidence=0.8, intensity=0.6)
        
        rec_energetic = recommender.recommend(energetic)
        rec_calm = recommender.recommend(calm)
        blended = recommender.blend_moods(energetic, calm, blend_ratio=0.6)
        
        # Blended energy between extremes
        assert rec_calm.energy_level < blended.energy_level < rec_energetic.energy_level
    
    def test_blend_genres_merged(self, recommender):
        """Blended genres combine from both moods"""
        happy = EmotionState(mood=Mood.HAPPY, confidence=0.8, intensity=0.7)
        focused = EmotionState(mood=Mood.FOCUSED, confidence=0.8, intensity=0.6)
        
        blended = recommender.blend_moods(happy, focused, blend_ratio=0.5)
        
        # Should have genres from both (up to 4 total)
        assert len(blended.genres) >= 2
        assert len(blended.genres) <= 4
    
    def test_blend_playlists_combined(self, recommender):
        """Blended playlists include from both moods"""
        happy = EmotionState(mood=Mood.HAPPY, confidence=0.8, intensity=0.7)
        sad = EmotionState(mood=Mood.SAD, confidence=0.8, intensity=0.6)
        
        blended = recommender.blend_moods(happy, sad, blend_ratio=0.7)
        
        # Should include primary playlists + one from secondary
        assert len(blended.playlist_ids) >= 3
    
    def test_high_blend_ratio_favors_primary(self, recommender):
        """High blend_ratio strongly favors primary emotion"""
        happy = EmotionState(mood=Mood.HAPPY, confidence=0.8, intensity=0.7)
        sad = EmotionState(mood=Mood.SAD, confidence=0.8, intensity=0.6)
        
        rec_happy = recommender.recommend(happy)
        blended = recommender.blend_moods(happy, sad, blend_ratio=0.95)
        
        # Should be very close to pure happy recommendation
        assert abs(blended.energy_level - rec_happy.energy_level) < 0.1


class TestRecommenderWithFixtures:
    """Test using loaded JSON fixtures"""
    
    def test_fixture_high_confidence_happy(self, recommender, emotion_fixtures):
        """Test high-confidence happy emotion from fixture"""
        fixture = emotion_fixtures["emotion_states"][0]
        assert fixture["name"] == "high_confidence_happy"
        
        emotion = EmotionState(
            mood=Mood.HAPPY,
            confidence=fixture["confidence"],
            intensity=fixture["intensity"]
        )
        rec = recommender.recommend(emotion)
        
        assert rec.energy_level >= fixture["expected_energy_min"]
        assert set(rec.genres) == set(fixture["expected_genres"])
    
    def test_fixture_moderate_sad(self, recommender, emotion_fixtures):
        """Test moderate sad emotion from fixture"""
        fixture = emotion_fixtures["emotion_states"][1]
        assert fixture["name"] == "moderate_sad"
        
        emotion = EmotionState(
            mood=Mood.SAD,
            confidence=fixture["confidence"],
            intensity=fixture["intensity"]
        )
        rec = recommender.recommend(emotion)
        
        assert rec.energy_level <= fixture["expected_energy_max"]
        assert set(rec.genres) == set(fixture["expected_genres"])
    
    def test_fixture_deep_focus(self, recommender, emotion_fixtures):
        """Test focused emotion from fixture"""
        fixture = emotion_fixtures["emotion_states"][2]
        assert fixture["name"] == "deep_focus"
        
        emotion = EmotionState(
            mood=Mood.FOCUSED,
            confidence=fixture["confidence"],
            intensity=fixture["intensity"]
        )
        rec = recommender.recommend(emotion)
        
        assert rec.visualizer_speed >= fixture["expected_visualizer_speed_min"]
