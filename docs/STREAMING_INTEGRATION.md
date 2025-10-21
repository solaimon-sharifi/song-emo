# Streaming Services Integration

This document describes the streaming services integration for the AI Emotion-Reactive Music Player.

## Overview

The streaming integration enables real-world music recommendations by connecting to major streaming platforms:
- **Spotify** (fully implemented)
- **Apple Music** (planned)
- **YouTube Music** (planned)
- **Tidal** (planned)

## Architecture

```
EmotionDetector → MusicRecommender → StreamingServiceManager → Multiple Streaming APIs
                                              ↓
                                         Track Results
                                              ↓
                                          Visualizer
```

### Key Components

1. **StreamingServiceBase** - Abstract base class defining the common interface
2. **SpotifyClient** - Spotify Web API implementation
3. **StreamingServiceManager** - Aggregates multiple services, handles deduplication
4. **StreamingServicesConfig** - Configuration management with environment variables

## Setup

### Spotify Configuration

1. **Create a Spotify App:**
   - Go to https://developer.spotify.com/dashboard
   - Click "Create an App"
   - Fill in app name and description
   - Copy Client ID and Client Secret

2. **Set Environment Variables:**

```bash
export SPOTIFY_CLIENT_ID='your_spotify_client_id'
export SPOTIFY_CLIENT_SECRET='your_spotify_client_secret'
export SPOTIFY_MARKET='US'  # Optional, defaults to US
```

Or create a `.env` file in the project root:

```
SPOTIFY_CLIENT_ID=your_spotify_client_id
SPOTIFY_CLIENT_SECRET=your_spotify_client_secret
SPOTIFY_MARKET=US
```

## Usage

### Basic Example

```python
from src.streaming import StreamingServiceManager, load_config
from src.emotion_detector import EmotionState, Mood

# Load configuration from environment
config = load_config()
manager = StreamingServiceManager(config)

# Authenticate
manager.authenticate_all()

# Get recommendations based on mood
tracks = manager.get_recommendations(
    mood="happy",
    target_tempo=120,
    target_energy=0.8,
    target_valence=0.7,
    limit=20
)

# Search for specific tracks
tracks = manager.search_tracks(
    "upbeat dance music",
    genres=["pop", "dance"],
    tempo_range=(120, 140),
    energy_range=(0.7, 1.0),
    limit=20
)

# Search for playlists
playlists = manager.search_playlists("workout motivation", limit=10)
```

### Full Pipeline Integration

```python
from src.emotion_detector import EmotionDetector, EmotionState, Mood
from src.music_recommender import MusicRecommender
from src.visualizer import Visualizer
from src.streaming import StreamingServiceManager, load_config

# 1. Detect emotion
emotion = EmotionState(mood=Mood.HAPPY, confidence=0.9, intensity=0.85, timestamp=0.0)

# 2. Map to music attributes
recommender = MusicRecommender()
recommendation = recommender.recommend(emotion)

# 3. Search streaming services
config = load_config()
streaming = StreamingServiceManager(config)
streaming.authenticate_all()

tracks = streaming.get_recommendations(
    mood=emotion.mood.value,
    target_tempo=(recommendation.tempo_min + recommendation.tempo_max) // 2,
    target_energy=recommendation.energy,
    limit=20
)

# 4. Generate visualization
visualizer = Visualizer()
vis_state = visualizer.generate_state(recommendation, intensity_multiplier=emotion.intensity)

# Now you have:
# - emotion: Detected emotional state
# - recommendation: Music attributes (tempo, genres, colors)
# - tracks: Real music from streaming services
# - vis_state: Visualization animation state
```

## API Reference

### StreamingServiceManager

```python
manager = StreamingServiceManager(config: StreamingServicesConfig)
```

#### Methods

**`search_tracks(query, limit=20, services=None, **kwargs)`**
- Search for tracks across enabled services
- `kwargs` can include: `genres`, `tempo_range`, `energy_range`
- Returns: `List[Track]`

**`search_playlists(query, limit=20, services=None)`**
- Search for playlists
- Returns: `List[Playlist]`

**`get_recommendations(mood, target_tempo, target_energy, target_valence, limit=20, services=None)`**
- Get mood-based recommendations
- Returns: `List[Track]`

**`get_playlist_tracks(playlist_id, service)`**
- Get all tracks from a playlist
- Returns: `List[Track]`

**`authenticate_all()`**
- Authenticate with all configured services
- Returns: `Dict[str, bool]` (service → success)

### Track Dataclass

```python
@dataclass
class Track:
    id: str                          # Service-specific ID
    name: str                        # Track name
    artists: List[str]               # Artist names
    album: str                       # Album name
    duration_ms: int                 # Duration in milliseconds
    service: str                     # Source service (spotify, apple_music, etc.)
    uri: str                         # Service URI (spotify:track:...)
    external_url: Optional[str]      # Web player URL
    preview_url: Optional[str]       # 30s preview MP3
    popularity: Optional[int]        # 0-100 popularity score
    tempo: Optional[float]           # BPM (if audio features fetched)
    energy: Optional[float]          # 0-1 energy level
    valence: Optional[float]         # 0-1 positivity/valence
```

### Playlist Dataclass

```python
@dataclass
class Playlist:
    id: str
    name: str
    description: str
    service: str
    uri: str
    track_count: int
    external_url: Optional[str]
    image_url: Optional[str]
    owner: Optional[str]
```

## Testing

The streaming integration includes comprehensive tests with mocked API responses:

```bash
# Run all streaming tests
pytest tests/test_spotify_client.py tests/test_streaming_manager.py -v

# Run with coverage
pytest tests/test_spotify_client.py tests/test_streaming_manager.py --cov=src/streaming
```

Current test coverage:
- **SpotifyClient**: 96% (25 tests)
- **StreamingServiceManager**: 95% (29 tests)
- **Total**: 274 tests passing, 98% overall coverage

## Features

### Spotify Client Features

✅ OAuth 2.0 Client Credentials authentication  
✅ Track search with genre filtering  
✅ Playlist search  
✅ Audio features enrichment (tempo, energy, valence)  
✅ Mood-based recommendations  
✅ Rate limiting handling  
✅ Error handling and retries  
✅ Market/region support  

### Manager Features

✅ Multi-service aggregation  
✅ Track deduplication (name + artist)  
✅ Mood-to-genre mapping  
✅ Service fallback  
✅ Parallel authentication  
✅ Logging and error handling  

## Mood-to-Genre Mapping

The manager automatically maps emotions to appropriate seed genres:

| Mood | Genres |
|------|--------|
| Happy | pop, dance, happy |
| Sad | sad, acoustic, blues |
| Energetic | edm, rock, workout |
| Calm | ambient, chill, acoustic |
| Focused | classical, study, ambient |
| Romantic | romance, rnb, soul |

## Error Handling

The integration includes custom exceptions:

```python
from src.streaming import (
    AuthenticationError,      # Invalid credentials
    ServiceUnavailableError,  # Service down (5xx errors)
    RateLimitError           # API rate limit exceeded
)
```

All methods gracefully handle errors and log them, returning empty results rather than crashing.

## Performance Considerations

- **Authentication**: Tokens are cached and auto-refreshed
- **Rate Limiting**: Automatic retry-after header handling
- **Deduplication**: Efficient hash-based deduplication
- **Parallel Requests**: Services queried in parallel (when available)
- **Audio Features**: Batch fetching (up to 100 tracks at once)

## Future Enhancements

### Planned Features

- [ ] Apple Music integration
- [ ] YouTube Music integration
- [ ] Tidal integration
- [ ] Caching layer for frequent queries
- [ ] User preferences and favorites
- [ ] Playlist generation from mood history
- [ ] Cross-service playlist export
- [ ] Real-time playback integration

### Contribution Guide

To add a new streaming service:

1. Create client class inheriting from `StreamingServiceBase`
2. Implement all abstract methods
3. Add configuration to `StreamingServicesConfig`
4. Update `StreamingServiceManager._initialize_clients()`
5. Write comprehensive mocked tests
6. Update this documentation

## Example Demo

Run the included demo script:

```bash
python demo_emotion_music.py
```

This demonstrates the full pipeline:
1. Emotion detection (simulated)
2. Music attribute mapping
3. Streaming service search
4. Visualization generation

## Troubleshooting

### "No streaming services configured"

**Solution**: Set environment variables for at least one service (see Setup section)

### Authentication fails

**Solution**: 
- Verify credentials are correct
- Check API quotas/limits
- Ensure app has required permissions

### Empty search results

**Solution**:
- Try broader search terms
- Remove restrictive filters
- Check service-specific search syntax

### Rate limit errors

**Solution**:
- Implement request throttling
- Use caching for frequent queries
- Upgrade API plan if needed

## Resources

- [Spotify Web API Documentation](https://developer.spotify.com/documentation/web-api)
- [Audio Features Reference](https://developer.spotify.com/documentation/web-api/reference/get-audio-features)
- [Recommendations API](https://developer.spotify.com/documentation/web-api/reference/get-recommendations)

## License

This streaming integration is part of the AI Emotion-Reactive Music Player project.
