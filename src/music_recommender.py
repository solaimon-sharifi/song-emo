"""
Music Recommendation Engine for AI Emotion-Reactive Player

Maps detected emotions to music attributes (tempo, genre, playlist),
color palettes, and visualizer configurations.
"""
from dataclasses import dataclass, field
from typing import List, Dict, Tuple
from src.emotion_detector import Mood, EmotionState


@dataclass
class ColorPalette:
    """RGB color palette for mood visualization"""
    primary: str  # hex color
    secondary: str
    accent: str
    glow: str
    background: List[str] = field(default_factory=list)  # gradient stops
    
    def to_dict(self) -> dict:
        return {
            "primary": self.primary,
            "secondary": self.secondary,
            "accent": self.accent,
            "glow": self.glow,
            "background": self.background
        }


@dataclass
class MusicRecommendation:
    """Music attributes and visual config for a mood"""
    mood: Mood
    tempo_range: Tuple[int, int]  # BPM min/max
    genres: List[str]
    energy_level: float  # 0.0 to 1.0
    color_palette: ColorPalette
    visualizer_speed: float  # animation speed multiplier
    playlist_ids: List[str] = field(default_factory=list)
    
    def to_dict(self) -> dict:
        return {
            "mood": self.mood.value,
            "tempo_range": list(self.tempo_range),
            "genres": self.genres,
            "energy_level": self.energy_level,
            "color_palette": self.color_palette.to_dict(),
            "visualizer_speed": self.visualizer_speed,
            "playlist_ids": self.playlist_ids
        }


class MusicRecommender:
    """
    Recommends music and visual settings based on detected emotion.
    """
    
    # Mood-to-music mapping database
    MOOD_CONFIGS: Dict[Mood, dict] = {
        Mood.HAPPY: {
            "tempo_range": (120, 140),
            "genres": ["pop", "dance", "funk", "indie"],
            "energy_level": 0.85,
            "visualizer_speed": 1.4,
            "color_palette": ColorPalette(
                primary="#FFB300",
                secondary="#FF6EC7",
                accent="#FF7A00",
                glow="#FF9940",
                background=["#1a0b00", "#3b1200"]
            )
        },
        Mood.SAD: {
            "tempo_range": (60, 85),
            "genres": ["ambient", "acoustic", "lo-fi", "classical"],
            "energy_level": 0.3,
            "visualizer_speed": 0.5,
            "color_palette": ColorPalette(
                primary="#476DFF",
                secondary="#7A42FF",
                accent="#3F2B96",
                glow="#6688FF",
                background=["#05051a", "#0b1033"]
            )
        },
        Mood.FOCUSED: {
            "tempo_range": (90, 110),
            "genres": ["lo-fi", "electronic", "ambient", "instrumental"],
            "energy_level": 0.6,
            "visualizer_speed": 0.9,
            "color_palette": ColorPalette(
                primary="#00D9FF",
                secondary="#0099FF",
                accent="#006BB3",
                glow="#33E0FF",
                background=["#001a1f", "#002833"]
            )
        },
        Mood.ENERGETIC: {
            "tempo_range": (140, 180),
            "genres": ["EDM", "drum and bass", "rock", "hip-hop"],
            "energy_level": 0.95,
            "visualizer_speed": 1.8,
            "color_palette": ColorPalette(
                primary="#FF2E63",
                secondary="#FE6D00",
                accent="#FFED00",
                glow="#FF5588",
                background=["#1a0000", "#330011"]
            )
        },
        Mood.CALM: {
            "tempo_range": (50, 75),
            "genres": ["ambient", "new age", "nature sounds", "meditation"],
            "energy_level": 0.25,
            "visualizer_speed": 0.6,
            "color_palette": ColorPalette(
                primary="#80E0A0",
                secondary="#60C090",
                accent="#40A070",
                glow="#A0FFD0",
                background=["#0a1a0a", "#152815"]
            )
        },
        Mood.NEUTRAL: {
            "tempo_range": (85, 115),
            "genres": ["pop", "indie", "acoustic", "jazz"],
            "energy_level": 0.5,
            "visualizer_speed": 1.0,
            "color_palette": ColorPalette(
                primary="#B0B0B0",
                secondary="#909090",
                accent="#707070",
                glow="#D0D0D0",
                background=["#0a0a0a", "#1a1a1a"]
            )
        }
    }
    
    def __init__(self, intensity_weight: float = 0.5):
        """
        Args:
            intensity_weight: How much emotion intensity affects tempo/energy (0.0-1.0)
        """
        if not 0.0 <= intensity_weight <= 1.0:
            raise ValueError("intensity_weight must be 0.0-1.0")
        self.intensity_weight = intensity_weight
    
    def recommend(self, emotion: EmotionState) -> MusicRecommendation:
        """
        Generate music recommendation from emotion state.
        
        Args:
            emotion: Detected emotion state
        
        Returns:
            MusicRecommendation with tempo, genres, colors, etc.
        """
        config = self.MOOD_CONFIGS[emotion.mood].copy()
        
        # Adjust tempo range based on intensity
        tempo_min, tempo_max = config["tempo_range"]
        tempo_spread = tempo_max - tempo_min
        intensity_offset = tempo_spread * self.intensity_weight * (emotion.intensity - 0.5)
        adjusted_tempo = (
            int(tempo_min + intensity_offset),
            int(tempo_max + intensity_offset)
        )
        
        # Adjust energy and visualizer speed based on intensity
        base_energy = config["energy_level"]
        adjusted_energy = min(1.0, max(0.0, base_energy * (0.5 + emotion.intensity)))
        
        base_speed = config["visualizer_speed"]
        adjusted_speed = base_speed * (0.7 + 0.6 * emotion.intensity)
        
        return MusicRecommendation(
            mood=emotion.mood,
            tempo_range=adjusted_tempo,
            genres=config["genres"],
            energy_level=adjusted_energy,
            color_palette=config["color_palette"],
            visualizer_speed=adjusted_speed,
            playlist_ids=self._get_playlist_ids(emotion.mood)
        )
    
    def _get_playlist_ids(self, mood: Mood) -> List[str]:
        """
        Fetch playlist IDs for a mood (stub).
        In production: query Spotify/Apple Music API.
        """
        playlist_map = {
            Mood.HAPPY: ["happy-pop-2024", "feel-good-vibes", "sunshine-mix"],
            Mood.SAD: ["rainy-day-acoustic", "melancholy-piano", "sad-songs-2024"],
            Mood.FOCUSED: ["deep-focus", "study-beats", "concentration-flow"],
            Mood.ENERGETIC: ["workout-energy", "hype-mix", "adrenaline-rush"],
            Mood.CALM: ["peaceful-sleep", "zen-meditation", "calm-waves"],
            Mood.NEUTRAL: ["daily-mix", "chill-vibes", "coffeehouse-acoustic"]
        }
        return playlist_map.get(mood, ["default-mix"])
    
    def blend_moods(
        self, 
        primary: EmotionState, 
        secondary: EmotionState, 
        blend_ratio: float = 0.7
    ) -> MusicRecommendation:
        """
        Create blended recommendation from two emotions.
        
        Args:
            primary: Dominant emotion
            secondary: Secondary emotion
            blend_ratio: Weight of primary (0.5 = equal, 1.0 = primary only)
        
        Returns:
            Blended MusicRecommendation
        """
        if not 0.0 <= blend_ratio <= 1.0:
            raise ValueError("blend_ratio must be 0.0-1.0")
        
        rec1 = self.recommend(primary)
        rec2 = self.recommend(secondary)
        
        # Blend tempo
        tempo_min = int(rec1.tempo_range[0] * blend_ratio + rec2.tempo_range[0] * (1 - blend_ratio))
        tempo_max = int(rec1.tempo_range[1] * blend_ratio + rec2.tempo_range[1] * (1 - blend_ratio))
        
        # Blend energy
        energy = rec1.energy_level * blend_ratio + rec2.energy_level * (1 - blend_ratio)
        
        # Blend visualizer speed
        speed = rec1.visualizer_speed * blend_ratio + rec2.visualizer_speed * (1 - blend_ratio)
        
        # Merge genres
        genres = list(set(rec1.genres[:2] + rec2.genres[:2]))
        
        # Use primary palette (could interpolate colors for advanced blend)
        palette = rec1.color_palette
        
        return MusicRecommendation(
            mood=primary.mood,  # Use dominant mood
            tempo_range=(tempo_min, tempo_max),
            genres=genres,
            energy_level=energy,
            color_palette=palette,
            visualizer_speed=speed,
            playlist_ids=rec1.playlist_ids + rec2.playlist_ids[:1]
        )
