"""
Visualizer State Manager for AI Emotion-Reactive Music Player

Computes animation parameters, bar heights, waveform attributes,
and UI state transitions based on music recommendation.
"""
from dataclasses import dataclass, field
from typing import List, Tuple
import math
from src.music_recommender import MusicRecommendation


@dataclass
class BarState:
    """Single visualizer bar configuration"""
    index: int
    height: float  # 0.0 to 1.0
    animation_delay_ms: int
    color: str  # hex


@dataclass
class WaveformState:
    """Waveform visualization parameters"""
    smoothness: float  # 0.0 (sharp) to 1.0 (very smooth)
    amplitude: float  # 0.0 to 1.0
    frequency: float  # oscillation speed
    drift_speed: float  # vertical drift animation speed


@dataclass
class VisualizerState:
    """Complete visualizer configuration"""
    bars: List[BarState]
    waveform: WaveformState
    glow_intensity: float  # 0.0 to 1.0
    background_colors: List[str]
    animation_speed: float
    transition_duration_ms: int = 800
    
    def to_dict(self) -> dict:
        return {
            "bars": [
                {
                    "index": b.index,
                    "height": b.height,
                    "animation_delay_ms": b.animation_delay_ms,
                    "color": b.color
                }
                for b in self.bars
            ],
            "waveform": {
                "smoothness": self.waveform.smoothness,
                "amplitude": self.waveform.amplitude,
                "frequency": self.waveform.frequency,
                "drift_speed": self.waveform.drift_speed
            },
            "glow_intensity": self.glow_intensity,
            "background_colors": self.background_colors,
            "animation_speed": self.animation_speed,
            "transition_duration_ms": self.transition_duration_ms
        }


class Visualizer:
    """
    Generates visualizer state from music recommendations.
    """
    
    def __init__(self, num_bars: int = 36, fps: int = 60):
        """
        Args:
            num_bars: Number of audio bars to render
            fps: Target frame rate for animations
        """
        if num_bars < 1:
            raise ValueError("num_bars must be positive")
        if fps < 1:
            raise ValueError("fps must be positive")
        
        self.num_bars = num_bars
        self.fps = fps
        self._current_state: VisualizerState | None = None
    
    def generate_state(self, recommendation: MusicRecommendation, set_as_current: bool = True) -> VisualizerState:
        """
        Create visualizer state from music recommendation.
        
        Args:
            recommendation: Music attributes and color palette
            set_as_current: Whether to set this as the current state (default True)
        
        Returns:
            VisualizerState with bars, waveform, colors
        """
        bars = self._generate_bars(recommendation)
        waveform = self._generate_waveform(recommendation)
        
        # Glow intensity correlates with energy
        glow = min(1.0, recommendation.energy_level * 1.2)
        
        state = VisualizerState(
            bars=bars,
            waveform=waveform,
            glow_intensity=glow,
            background_colors=recommendation.color_palette.background,
            animation_speed=recommendation.visualizer_speed,
            transition_duration_ms=800
        )
        
        if set_as_current:
            self._current_state = state
        return state
    
    def _generate_bars(self, rec: MusicRecommendation) -> List[BarState]:
        """
        Generate bar configurations with rhythm-based heights and delays.
        
        Higher energy = more variation and faster delays.
        """
        bars = []
        energy = rec.energy_level
        palette = rec.color_palette
        
        # Base animation period in ms
        base_period_ms = int(1000 / rec.visualizer_speed)
        
        for i in range(self.num_bars):
            # Create rhythmic height pattern using sin wave
            phase = (i / self.num_bars) * math.pi * 2
            base_height = 0.3 + 0.4 * abs(math.sin(phase))
            
            # Add energy-based variation
            variation = 0.3 * energy * abs(math.sin(phase * 3 + i))
            height = min(1.0, base_height + variation)
            
            # Stagger delays for wave effect
            delay = int((i / self.num_bars) * base_period_ms)
            
            # Alternate primary/secondary colors
            color = palette.primary if i % 2 == 0 else palette.secondary
            
            bars.append(BarState(
                index=i,
                height=height,
                animation_delay_ms=delay,
                color=color
            ))
        
        return bars
    
    def _generate_waveform(self, rec: MusicRecommendation) -> WaveformState:
        """
        Generate waveform parameters.
        
        Low energy = smooth, slow waves
        High energy = sharper, faster waves
        """
        energy = rec.energy_level
        
        # Inverse relationship: low energy = high smoothness
        smoothness = 1.0 - (energy * 0.6)
        
        # Amplitude scales with energy
        amplitude = 0.4 + (energy * 0.5)
        
        # Frequency (oscillations per second)
        frequency = 0.3 + (energy * 1.2)
        
        # Drift speed (vertical animation)
        drift_speed = 0.1 + (energy * 0.4)
        
        return WaveformState(
            smoothness=smoothness,
            amplitude=amplitude,
            frequency=frequency,
            drift_speed=drift_speed
        )
    
    def interpolate_states(
        self, 
        target: VisualizerState, 
        progress: float
    ) -> VisualizerState:
        """
        Smoothly interpolate from current to target state.
        
        Args:
            target: Target visualizer state
            progress: Interpolation progress (0.0 to 1.0)
        
        Returns:
            Interpolated VisualizerState
        
        Raises:
            ValueError: If no current state or invalid progress
        """
        if self._current_state is None:
            raise ValueError("No current state to interpolate from")
        
        if not 0.0 <= progress <= 1.0:
            raise ValueError("progress must be 0.0-1.0")
        
        current = self._current_state
        
        # Interpolate bars
        interpolated_bars = []
        for curr_bar, targ_bar in zip(current.bars, target.bars):
            height = curr_bar.height + (targ_bar.height - curr_bar.height) * progress
            delay = int(
                curr_bar.animation_delay_ms + 
                (targ_bar.animation_delay_ms - curr_bar.animation_delay_ms) * progress
            )
            # Snap color at midpoint
            color = targ_bar.color if progress > 0.5 else curr_bar.color
            
            interpolated_bars.append(BarState(
                index=curr_bar.index,
                height=height,
                animation_delay_ms=delay,
                color=color
            ))
        
        # Interpolate waveform
        curr_wave = current.waveform
        targ_wave = target.waveform
        interpolated_wave = WaveformState(
            smoothness=curr_wave.smoothness + (targ_wave.smoothness - curr_wave.smoothness) * progress,
            amplitude=curr_wave.amplitude + (targ_wave.amplitude - curr_wave.amplitude) * progress,
            frequency=curr_wave.frequency + (targ_wave.frequency - curr_wave.frequency) * progress,
            drift_speed=curr_wave.drift_speed + (targ_wave.drift_speed - curr_wave.drift_speed) * progress
        )
        
        # Interpolate glow
        glow = current.glow_intensity + (target.glow_intensity - current.glow_intensity) * progress
        
        # Snap background colors at midpoint
        bg = target.background_colors if progress > 0.5 else current.background_colors
        
        # Interpolate animation speed
        speed = current.animation_speed + (target.animation_speed - current.animation_speed) * progress
        
        return VisualizerState(
            bars=interpolated_bars,
            waveform=interpolated_wave,
            glow_intensity=glow,
            background_colors=bg,
            animation_speed=speed,
            transition_duration_ms=target.transition_duration_ms
        )
    
    def get_bar_heights_at_time(self, time_ms: int) -> List[float]:
        """
        Compute bar heights at a specific animation timestamp.
        
        Args:
            time_ms: Animation time in milliseconds
        
        Returns:
            List of heights (0.0 to 1.0) for each bar
        
        Raises:
            ValueError: If no current state
        """
        if self._current_state is None:
            raise ValueError("No current visualizer state")
        
        heights = []
        for bar in self._current_state.bars:
            # Calculate phase of bounce animation
            period_ms = 1200  # Base bounce period
            adjusted_period = period_ms / self._current_state.animation_speed
            
            # Account for delay
            effective_time = max(0, time_ms - bar.animation_delay_ms)
            phase = (effective_time % adjusted_period) / adjusted_period
            
            # Bounce curve (ease-in-out)
            if phase < 0.5:
                bounce = phase * 2
            else:
                bounce = 2 - (phase * 2)
            
            # Apply to base height
            animated_height = bar.height * (0.4 + 0.6 * bounce)
            heights.append(animated_height)
        
        return heights
    
    @property
    def current_state(self) -> VisualizerState | None:
        """Get current visualizer state"""
        return self._current_state
