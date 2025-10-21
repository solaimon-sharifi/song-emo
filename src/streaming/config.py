"""
Streaming Service Configuration

Manages API credentials and service-specific settings.
Supports environment variables and fallback defaults.
"""
import os
from dataclasses import dataclass, field
from typing import Optional
from dotenv import load_dotenv

load_dotenv()


@dataclass
class SpotifyConfig:
    """Spotify API configuration"""
    client_id: str = field(default_factory=lambda: os.getenv("SPOTIFY_CLIENT_ID", ""))
    client_secret: str = field(default_factory=lambda: os.getenv("SPOTIFY_CLIENT_SECRET", ""))
    redirect_uri: str = field(default_factory=lambda: os.getenv("SPOTIFY_REDIRECT_URI", "http://localhost:8888/callback"))
    market: str = "US"
    
    def is_configured(self) -> bool:
        """Check if credentials are set"""
        return bool(self.client_id and self.client_secret)


@dataclass
class AppleMusicConfig:
    """Apple Music API configuration"""
    key_id: str = field(default_factory=lambda: os.getenv("APPLE_MUSIC_KEY_ID", ""))
    team_id: str = field(default_factory=lambda: os.getenv("APPLE_MUSIC_TEAM_ID", ""))
    private_key_path: str = field(default_factory=lambda: os.getenv("APPLE_MUSIC_KEY_PATH", ""))
    storefront: str = "us"
    
    def is_configured(self) -> bool:
        """Check if credentials are set"""
        return bool(self.key_id and self.team_id and self.private_key_path)


@dataclass
class YouTubeMusicConfig:
    """YouTube Music API configuration"""
    api_key: str = field(default_factory=lambda: os.getenv("YOUTUBE_API_KEY", ""))
    region_code: str = "US"
    
    def is_configured(self) -> bool:
        """Check if credentials are set"""
        return bool(self.api_key)


@dataclass
class TidalConfig:
    """Tidal API configuration"""
    client_id: str = field(default_factory=lambda: os.getenv("TIDAL_CLIENT_ID", ""))
    client_secret: str = field(default_factory=lambda: os.getenv("TIDAL_CLIENT_SECRET", ""))
    quality: str = "LOSSLESS"  # LOSSLESS, HIGH, LOW
    country_code: str = "US"
    
    def is_configured(self) -> bool:
        """Check if credentials are set"""
        return bool(self.client_id and self.client_secret)


@dataclass
class StreamingServicesConfig:
    """Aggregate configuration for all streaming services"""
    spotify: SpotifyConfig = field(default_factory=SpotifyConfig)
    apple_music: AppleMusicConfig = field(default_factory=AppleMusicConfig)
    youtube_music: YouTubeMusicConfig = field(default_factory=YouTubeMusicConfig)
    tidal: TidalConfig = field(default_factory=TidalConfig)
    
    # Global settings
    timeout: int = 30  # Request timeout in seconds
    max_retries: int = 3
    rate_limit_delay: float = 0.5  # Seconds between requests
    
    def get_enabled_services(self) -> list[str]:
        """Return list of configured service names"""
        enabled = []
        if self.spotify.is_configured():
            enabled.append("spotify")
        if self.apple_music.is_configured():
            enabled.append("apple_music")
        if self.youtube_music.is_configured():
            enabled.append("youtube_music")
        if self.tidal.is_configured():
            enabled.append("tidal")
        return enabled
    
    def any_configured(self) -> bool:
        """Check if at least one service is configured"""
        return len(self.get_enabled_services()) > 0


def load_config() -> StreamingServicesConfig:
    """Load configuration from environment"""
    return StreamingServicesConfig()
