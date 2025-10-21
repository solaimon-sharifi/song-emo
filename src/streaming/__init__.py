"""Streaming service package initialization"""
from src.streaming.config import (
    StreamingServicesConfig,
    SpotifyConfig,
    AppleMusicConfig,
    YouTubeMusicConfig,
    TidalConfig,
    load_config
)
from src.streaming.base import (
    StreamingServiceBase,
    Track,
    Playlist,
    SearchResult,
    AuthenticationError,
    ServiceUnavailableError,
    RateLimitError
)
from src.streaming.spotify_client import SpotifyClient
from src.streaming.manager import StreamingServiceManager

__all__ = [
    # Config
    "StreamingServicesConfig",
    "SpotifyConfig", 
    "AppleMusicConfig",
    "YouTubeMusicConfig",
    "TidalConfig",
    "load_config",
    # Base classes
    "StreamingServiceBase",
    "Track",
    "Playlist",
    "SearchResult",
    # Exceptions
    "AuthenticationError",
    "ServiceUnavailableError",
    "RateLimitError",
    # Clients
    "SpotifyClient",
    # Manager
    "StreamingServiceManager",
]
