#!/usr/bin/env python3
"""
AI Emotion-Reactive Music Player Demo

Demonstrates the complete pipeline:
1. Detect user emotion
2. Map emotion to music attributes
3. Search streaming services for matching tracks
4. Generate visualization state

Requires Spotify API credentials in environment variables.
"""
import os
from typing import Dict, Any

# Core modules
from src.emotion_detector import EmotionDetector, EmotionState, Mood
from src.music_recommender import MusicRecommender
from src.visualizer import Visualizer

# Streaming integration
from src.streaming import (
    StreamingServiceManager,
    StreamingServicesConfig,
    load_config
)


def simulate_emotion_detection(mood: Mood, intensity: float = 0.8) -> EmotionState:
    """
    Simulate emotion detection (in production, this would use real facial analysis).
    
    Args:
        mood: The detected mood
        intensity: Emotion intensity (0-1)
    
    Returns:
        EmotionState object
    """
    return EmotionState(
        mood=mood,
        confidence=0.95,
        intensity=intensity,
        timestamp=0.0
    )


def print_track_info(track: Dict[str, Any], index: int) -> None:
    """Pretty print track information"""
    print(f"\n{index}. {track['name']}")
    print(f"   Artists: {', '.join(track['artists'])}")
    print(f"   Album: {track['album']}")
    if track.get('tempo'):
        print(f"   Tempo: {track['tempo']:.0f} BPM")
    if track.get('energy'):
        print(f"   Energy: {track['energy']:.2f}")
    print(f"   Service: {track['service']}")


def main():
    """Run the emotion-reactive music player demo"""
    print("=" * 70)
    print("AI EMOTION-REACTIVE MUSIC PLAYER DEMO")
    print("=" * 70)
    
    # Step 1: Initialize streaming services
    print("\n1. Initializing streaming services...")
    config = load_config()
    streaming_manager = StreamingServiceManager(config)
    
    if not streaming_manager.has_services():
        print("❌ No streaming services configured!")
        print("\nTo use streaming integration, set environment variables:")
        print("  export SPOTIFY_CLIENT_ID='your_client_id'")
        print("  export SPOTIFY_CLIENT_SECRET='your_client_secret'")
        print("\nRunning in demo mode with simulated recommendations...\n")
        demo_without_streaming()
        return
    
    enabled = streaming_manager.get_enabled_services()
    print(f"✓ Enabled services: {', '.join(enabled)}")
    
    # Authenticate
    print("\n2. Authenticating with streaming services...")
    auth_results = streaming_manager.authenticate_all()
    for service, success in auth_results.items():
        status = "✓" if success else "❌"
        print(f"   {status} {service}")
    
    # Step 2: Simulate emotion detection
    print("\n3. Detecting user emotion...")
    test_mood = Mood.HAPPY
    emotion = simulate_emotion_detection(test_mood, intensity=0.85)
    print(f"   Detected: {emotion.mood.value}")
    print(f"   Confidence: {emotion.confidence:.0%}")
    print(f"   Intensity: {emotion.intensity:.0%}")
    
    # Step 3: Get music recommendations
    print("\n4. Mapping emotion to music attributes...")
    recommender = MusicRecommender()
    recommendation = recommender.recommend(emotion)
    print(f"   Tempo: {recommendation.tempo_min}-{recommendation.tempo_max} BPM")
    print(f"   Genres: {', '.join(recommendation.genres[:3])}")
    print(f"   Energy level: {recommendation.energy:.2f}")
    
    # Step 4: Search streaming services
    print(f"\n5. Searching for {emotion.mood.value} music on streaming services...")
    tracks = streaming_manager.get_recommendations(
        mood=emotion.mood.value,
        target_tempo=(recommendation.tempo_min + recommendation.tempo_max) // 2,
        target_energy=recommendation.energy,
        target_valence=0.8 if emotion.mood == Mood.HAPPY else 0.3,
        limit=5
    )
    
    if tracks:
        print(f"   Found {len(tracks)} recommendations:")
        for idx, track in enumerate(tracks[:5], 1):
            print_track_info(track.to_dict(), idx)
    else:
        print("   No tracks found")
    
    # Step 5: Generate visualization
    print("\n6. Generating visualization state...")
    visualizer = Visualizer()
    vis_state = visualizer.generate_state(recommendation, intensity_multiplier=emotion.intensity)
    print(f"   Generated {vis_state.bar_count} animated bars")
    print(f"   Animation duration: {vis_state.animation_duration:.2f}s")
    print(f"   Primary color: {recommendation.color_palette.primary}")
    
    # Summary
    print("\n" + "=" * 70)
    print("PIPELINE COMPLETE")
    print("=" * 70)
    print(f"Emotion ({emotion.mood.value}) → Music Attributes → Streaming Search")
    print(f"→ {len(tracks)} Tracks → Visualization with {vis_state.bar_count} bars")
    print("\nThe system successfully:")
    print("  ✓ Detected and analyzed emotion")
    print("  ✓ Mapped emotion to music parameters")
    print("  ✓ Searched real streaming services")
    print("  ✓ Generated reactive visualization state")
    print("=" * 70)


def demo_without_streaming():
    """Run demo without streaming integration"""
    print("Running pipeline demo without streaming services...\n")
    
    # Test all moods
    moods = [Mood.HAPPY, Mood.SAD, Mood.ENERGETIC, Mood.CALM]
    recommender = MusicRecommender()
    visualizer = Visualizer()
    
    for mood in moods:
        print(f"\n{mood.value.upper()}:")
        emotion = simulate_emotion_detection(mood, intensity=0.8)
        recommendation = recommender.recommend(emotion)
        vis_state = visualizer.generate_state(recommendation, intensity_multiplier=emotion.intensity)
        
        print(f"  Tempo: {recommendation.tempo_min}-{recommendation.tempo_max} BPM")
        print(f"  Genres: {', '.join(recommendation.genres[:3])}")
        print(f"  Color: {recommendation.color_palette.primary}")
        print(f"  Visualization: {vis_state.bar_count} bars, {vis_state.animation_duration:.1f}s animation")


if __name__ == "__main__":
    main()
