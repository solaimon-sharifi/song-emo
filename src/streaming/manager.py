"""
Streaming Service Manager

Aggregates and manages multiple streaming service clients.
Routes requests to appropriate services and combines results.
"""
from typing import List, Optional, Dict, Any
import logging

from src.streaming.base import Track, Playlist, StreamingServiceBase
from src.streaming.config import StreamingServicesConfig
from src.streaming.spotify_client import SpotifyClient


logger = logging.getLogger(__name__)


class StreamingServiceManager:
    """
    Manages multiple streaming service clients.
    
    Handles authentication, request routing, result aggregation,
    and fallback to available services.
    """
    
    def __init__(self, config: StreamingServicesConfig):
        """
        Args:
            config: Configuration for all streaming services
        """
        self.config = config
        self._clients: Dict[str, StreamingServiceBase] = {}
        self._initialize_clients()
    
    def _initialize_clients(self) -> None:
        """Initialize all configured streaming service clients"""
        enabled = self.config.get_enabled_services()
        
        if self.config.spotify.is_configured():
            self._clients["spotify"] = SpotifyClient(self.config.spotify)
            logger.info("Initialized Spotify client")
        
        # Placeholder for future services
        # if self.config.apple_music.is_configured():
        #     self._clients["apple_music"] = AppleMusicClient(self.config.apple_music)
        
        # if self.config.youtube_music.is_configured():
        #     self._clients["youtube_music"] = YouTubeMusicClient(self.config.youtube_music)
        
        # if self.config.tidal.is_configured():
        #     self._clients["tidal"] = TidalClient(self.config.tidal)
        
        logger.info(f"Initialized {len(self._clients)} streaming service(s): {list(self._clients.keys())}")
    
    def get_enabled_services(self) -> List[str]:
        """Get list of enabled service names"""
        return list(self._clients.keys())
    
    def has_services(self) -> bool:
        """Check if any services are available"""
        return len(self._clients) > 0
    
    def search_tracks(
        self,
        query: str,
        limit: int = 20,
        services: Optional[List[str]] = None,
        **kwargs
    ) -> List[Track]:
        """
        Search for tracks across enabled services.
        
        Args:
            query: Search query
            limit: Max results per service
            services: Specific services to use (None = all)
            **kwargs: Additional search parameters (genres, tempo_range, etc.)
        
        Returns:
            Aggregated track results from all services
        """
        if not self.has_services():
            logger.warning("No streaming services configured")
            return []
        
        tracks = []
        target_services = services or self.get_enabled_services()
        
        for service_name in target_services:
            client = self._clients.get(service_name)
            if not client:
                continue
            
            try:
                service_tracks = client.search_tracks(query, limit=limit, **kwargs)
                tracks.extend(service_tracks)
                logger.info(f"Got {len(service_tracks)} tracks from {service_name}")
            except Exception as e:
                logger.error(f"Failed to search tracks on {service_name}: {e}")
        
        # Remove duplicates based on name+artist (basic deduplication)
        return self._deduplicate_tracks(tracks)[:limit * len(target_services)]
    
    def search_playlists(
        self,
        query: str,
        limit: int = 20,
        services: Optional[List[str]] = None
    ) -> List[Playlist]:
        """
        Search for playlists across enabled services.
        
        Args:
            query: Search query
            limit: Max results per service
            services: Specific services to use (None = all)
        
        Returns:
            Aggregated playlist results
        """
        if not self.has_services():
            return []
        
        playlists = []
        target_services = services or self.get_enabled_services()
        
        for service_name in target_services:
            client = self._clients.get(service_name)
            if not client:
                continue
            
            try:
                service_playlists = client.search_playlists(query, limit=limit)
                playlists.extend(service_playlists)
                logger.info(f"Got {len(service_playlists)} playlists from {service_name}")
            except Exception as e:
                logger.error(f"Failed to search playlists on {service_name}: {e}")
        
        return playlists[:limit * len(target_services)]
    
    def get_recommendations(
        self,
        mood: str,
        target_tempo: Optional[int] = None,
        target_energy: Optional[float] = None,
        target_valence: Optional[float] = None,
        limit: int = 20,
        services: Optional[List[str]] = None
    ) -> List[Track]:
        """
        Get music recommendations based on mood/audio features.
        
        Args:
            mood: Target mood (used to derive seed genres)
            target_tempo: Target BPM
            target_energy: Target energy level (0-1)
            target_valence: Target valence/positivity (0-1)
            limit: Max results per service
            services: Specific services to use
        
        Returns:
            Recommended tracks from all services
        """
        if not self.has_services():
            return []
        
        # Map mood to seed genres
        seed_genres = self._mood_to_genres(mood)
        
        tracks = []
        target_services = services or self.get_enabled_services()
        
        for service_name in target_services:
            client = self._clients.get(service_name)
            if not client:
                continue
            
            try:
                recommendations = client.get_recommendations(
                    seed_genres=seed_genres,
                    target_tempo=target_tempo,
                    target_energy=target_energy,
                    target_valence=target_valence,
                    limit=limit
                )
                tracks.extend(recommendations)
                logger.info(f"Got {len(recommendations)} recommendations from {service_name}")
            except Exception as e:
                logger.error(f"Failed to get recommendations from {service_name}: {e}")
        
        return self._deduplicate_tracks(tracks)[:limit * len(target_services)]
    
    def get_playlist_tracks(
        self,
        playlist_id: str,
        service: str
    ) -> List[Track]:
        """
        Get tracks from a specific playlist.
        
        Args:
            playlist_id: Playlist ID
            service: Service name (spotify, apple_music, etc.)
        
        Returns:
            List of tracks in the playlist
        """
        client = self._clients.get(service)
        if not client:
            logger.warning(f"Service {service} not available")
            return []
        
        try:
            return client.get_playlist_tracks(playlist_id)
        except Exception as e:
            logger.error(f"Failed to get playlist tracks from {service}: {e}")
            return []
    
    def _mood_to_genres(self, mood: str) -> List[str]:
        """Map mood to appropriate seed genres"""
        mood_genre_map = {
            "happy": ["pop", "dance", "happy"],
            "sad": ["sad", "acoustic", "blues"],
            "energetic": ["edm", "rock", "workout"],
            "calm": ["ambient", "chill", "acoustic"],
            "focused": ["classical", "study", "ambient"],
            "romantic": ["romance", "rnb", "soul"]
        }
        return mood_genre_map.get(mood.lower(), ["pop"])
    
    def _deduplicate_tracks(self, tracks: List[Track]) -> List[Track]:
        """
        Remove duplicate tracks based on name and artist.
        
        Keeps first occurrence and prioritizes by service order.
        """
        seen = set()
        unique_tracks = []
        
        for track in tracks:
            # Create signature: lowercase name + first artist
            artist = track.artists[0].lower() if track.artists else ""
            signature = f"{track.name.lower()}_{artist}"
            
            if signature not in seen:
                seen.add(signature)
                unique_tracks.append(track)
        
        return unique_tracks
    
    def authenticate_all(self) -> Dict[str, bool]:
        """
        Authenticate all configured services.
        
        Returns:
            Dict mapping service name to authentication success
        """
        results = {}
        
        for service_name, client in self._clients.items():
            try:
                success = client.authenticate()
                results[service_name] = success
                logger.info(f"Authenticated with {service_name}: {success}")
            except Exception as e:
                results[service_name] = False
                logger.error(f"Failed to authenticate with {service_name}: {e}")
        
        return results
    
    def get_client(self, service: str) -> Optional[StreamingServiceBase]:
        """Get a specific service client"""
        return self._clients.get(service)
