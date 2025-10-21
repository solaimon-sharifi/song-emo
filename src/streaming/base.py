"""
Base classes for streaming service integrations.

Defines common interfaces for authentication, search, and playlist operations.
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Optional, Dict, Any
from datetime import datetime


@dataclass
class Track:
    """Unified track representation across streaming services"""
    id: str
    name: str
    artists: List[str]
    album: str
    duration_ms: int
    service: str  # spotify, apple_music, youtube_music, tidal
    uri: str  # Service-specific playable URI
    external_url: Optional[str] = None
    preview_url: Optional[str] = None
    popularity: Optional[int] = None  # 0-100
    tempo: Optional[float] = None  # BPM
    energy: Optional[float] = None  # 0.0-1.0
    valence: Optional[float] = None  # 0.0-1.0 (happiness/mood)
    
    def to_dict(self) -> dict:
        """Serialize to dict"""
        return {
            "id": self.id,
            "name": self.name,
            "artists": self.artists,
            "album": self.album,
            "duration_ms": self.duration_ms,
            "service": self.service,
            "uri": self.uri,
            "external_url": self.external_url,
            "preview_url": self.preview_url,
            "popularity": self.popularity,
            "tempo": self.tempo,
            "energy": self.energy,
            "valence": self.valence
        }


@dataclass
class Playlist:
    """Unified playlist representation"""
    id: str
    name: str
    description: str
    service: str
    uri: str
    track_count: int
    external_url: Optional[str] = None
    image_url: Optional[str] = None
    owner: Optional[str] = None
    
    def to_dict(self) -> dict:
        """Serialize to dict"""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "service": self.service,
            "uri": self.uri,
            "track_count": self.track_count,
            "external_url": self.external_url,
            "image_url": self.image_url,
            "owner": self.owner
        }


@dataclass
class SearchResult:
    """Aggregated search results"""
    tracks: List[Track]
    playlists: List[Playlist]
    query: str
    service: str
    total_tracks: int
    total_playlists: int
    
    def to_dict(self) -> dict:
        """Serialize to dict"""
        return {
            "tracks": [t.to_dict() for t in self.tracks],
            "playlists": [p.to_dict() for p in self.playlists],
            "query": self.query,
            "service": self.service,
            "total_tracks": self.total_tracks,
            "total_playlists": self.total_playlists
        }


class StreamingServiceBase(ABC):
    """
    Abstract base class for streaming service clients.
    
    All service implementations must inherit from this class.
    """
    
    def __init__(self, config: Any):
        """
        Args:
            config: Service-specific configuration object
        """
        self.config = config
        self._authenticated = False
        self._access_token: Optional[str] = None
        self._token_expires_at: Optional[datetime] = None
    
    @property
    @abstractmethod
    def service_name(self) -> str:
        """Return service identifier (e.g., 'spotify')"""
        pass
    
    @abstractmethod
    def authenticate(self) -> bool:
        """
        Authenticate with the service.
        
        Returns:
            True if authentication successful
        
        Raises:
            AuthenticationError: If credentials invalid or auth fails
        """
        pass
    
    @abstractmethod
    def search_tracks(
        self, 
        query: str, 
        limit: int = 20,
        genres: Optional[List[str]] = None,
        tempo_range: Optional[tuple[int, int]] = None,
        energy_range: Optional[tuple[float, float]] = None
    ) -> List[Track]:
        """
        Search for tracks matching criteria.
        
        Args:
            query: Search query string
            limit: Maximum number of results
            genres: Filter by genres
            tempo_range: (min_bpm, max_bpm) tuple
            energy_range: (min_energy, max_energy) tuple (0.0-1.0)
        
        Returns:
            List of Track objects
        """
        pass
    
    @abstractmethod
    def search_playlists(
        self,
        query: str,
        limit: int = 20
    ) -> List[Playlist]:
        """
        Search for playlists matching query.
        
        Args:
            query: Search query (e.g., "happy vibes", "workout")
            limit: Maximum number of results
        
        Returns:
            List of Playlist objects
        """
        pass
    
    @abstractmethod
    def get_playlist_tracks(self, playlist_id: str) -> List[Track]:
        """
        Get tracks from a playlist.
        
        Args:
            playlist_id: Service-specific playlist ID
        
        Returns:
            List of Track objects
        """
        pass
    
    @abstractmethod
    def get_recommendations(
        self,
        seed_genres: Optional[List[str]] = None,
        seed_tracks: Optional[List[str]] = None,
        target_tempo: Optional[int] = None,
        target_energy: Optional[float] = None,
        target_valence: Optional[float] = None,
        limit: int = 20
    ) -> List[Track]:
        """
        Get personalized track recommendations.
        
        Args:
            seed_genres: List of genre seeds
            seed_tracks: List of track IDs as seeds
            target_tempo: Target BPM
            target_energy: Target energy (0.0-1.0)
            target_valence: Target mood/happiness (0.0-1.0)
            limit: Maximum results
        
        Returns:
            List of recommended Track objects
        """
        pass
    
    def is_authenticated(self) -> bool:
        """Check if currently authenticated"""
        if not self._authenticated:
            return False
        
        # Check token expiry if applicable
        if self._token_expires_at:
            return datetime.now() < self._token_expires_at
        
        return True
    
    def ensure_authenticated(self):
        """Ensure authentication, refresh if needed"""
        if not self.is_authenticated():
            self.authenticate()


class AuthenticationError(Exception):
    """Raised when authentication fails"""
    pass


class ServiceUnavailableError(Exception):
    """Raised when service is temporarily unavailable"""
    pass


class RateLimitError(Exception):
    """Raised when rate limit exceeded"""
    pass
