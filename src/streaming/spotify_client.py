"""
Spotify Streaming Service Client

Integrates with Spotify Web API for track search, recommendations, and playlists.
Uses OAuth 2.0 Client Credentials flow for authentication.
"""
import base64
import time
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import requests

from src.streaming.base import (
    StreamingServiceBase,
    Track,
    Playlist,
    AuthenticationError,
    ServiceUnavailableError,
    RateLimitError
)
from src.streaming.config import SpotifyConfig


class SpotifyClient(StreamingServiceBase):
    """Spotify Web API client"""
    
    API_BASE_URL = "https://api.spotify.com/v1"
    AUTH_URL = "https://accounts.spotify.com/api/token"
    
    def __init__(self, config: SpotifyConfig):
        """
        Args:
            config: SpotifyConfig with credentials
        """
        super().__init__(config)
        self.config: SpotifyConfig = config
    
    @property
    def service_name(self) -> str:
        return "spotify"
    
    def authenticate(self) -> bool:
        """
        Authenticate using Client Credentials flow.
        
        Returns:
            True if successful
        
        Raises:
            AuthenticationError: If credentials invalid
        """
        if not self.config.is_configured():
            raise AuthenticationError("Spotify credentials not configured")
        
        # Encode credentials
        credentials = f"{self.config.client_id}:{self.config.client_secret}"
        encoded = base64.b64encode(credentials.encode()).decode()
        
        headers = {
            "Authorization": f"Basic {encoded}",
            "Content-Type": "application/x-www-form-urlencoded"
        }
        
        data = {"grant_type": "client_credentials"}
        
        try:
            response = requests.post(self.AUTH_URL, headers=headers, data=data, timeout=10)
            response.raise_for_status()
            
            token_data = response.json()
            self._access_token = token_data["access_token"]
            expires_in = token_data.get("expires_in", 3600)
            self._token_expires_at = datetime.now() + timedelta(seconds=expires_in)
            self._authenticated = True
            
            return True
            
        except requests.RequestException as e:
            raise AuthenticationError(f"Spotify authentication failed: {e}")
    
    def _get_headers(self) -> Dict[str, str]:
        """Get request headers with auth token"""
        self.ensure_authenticated()
        return {
            "Authorization": f"Bearer {self._access_token}",
            "Content-Type": "application/json"
        }
    
    def _request(self, method: str, endpoint: str, **kwargs) -> Dict[str, Any]:
        """
        Make authenticated API request.
        
        Args:
            method: HTTP method
            endpoint: API endpoint (relative to base URL)
            **kwargs: Additional arguments for requests
        
        Returns:
            Response JSON
        
        Raises:
            ServiceUnavailableError: If service down
            RateLimitError: If rate limited
        """
        url = f"{self.API_BASE_URL}/{endpoint.lstrip('/')}"
        headers = self._get_headers()
        
        try:
            response = requests.request(
                method, 
                url, 
                headers=headers,
                timeout=30,
                **kwargs
            )
            
            if response.status_code == 429:
                retry_after = int(response.headers.get("Retry-After", 60))
                raise RateLimitError(f"Rate limited. Retry after {retry_after}s")
            
            response.raise_for_status()
            return response.json()
            
        except requests.RequestException as e:
            if isinstance(e, requests.HTTPError) and e.response.status_code >= 500:
                raise ServiceUnavailableError(f"Spotify service error: {e}")
            raise
    
    def search_tracks(
        self,
        query: str,
        limit: int = 20,
        genres: Optional[List[str]] = None,
        tempo_range: Optional[tuple[int, int]] = None,
        energy_range: Optional[tuple[float, float]] = None
    ) -> List[Track]:
        """
        Search for tracks on Spotify.
        
        Note: Spotify search API doesn't directly support tempo/energy filtering.
        Those filters are applied post-fetch using audio features.
        """
        # Build search query
        search_query = query
        if genres:
            search_query += " " + " ".join(f"genre:{g}" for g in genres[:2])
        
        params = {
            "q": search_query,
            "type": "track",
            "market": self.config.market,
            "limit": min(limit, 50)  # Spotify max 50
        }
        
        data = self._request("GET", "search", params=params)
        tracks = []
        
        for item in data.get("tracks", {}).get("items", []):
            track = self._parse_track(item)
            tracks.append(track)
        
        # Filter by tempo/energy if needed (requires additional API calls)
        if tempo_range or energy_range:
            tracks = self._filter_by_audio_features(tracks, tempo_range, energy_range)
        
        return tracks[:limit]
    
    def search_playlists(self, query: str, limit: int = 20) -> List[Playlist]:
        """Search for playlists"""
        params = {
            "q": query,
            "type": "playlist",
            "market": self.config.market,
            "limit": min(limit, 50)
        }
        
        data = self._request("GET", "search", params=params)
        playlists = []
        
        for item in data.get("playlists", {}).get("items", []):
            playlist = self._parse_playlist(item)
            playlists.append(playlist)
        
        return playlists[:limit]
    
    def get_playlist_tracks(self, playlist_id: str) -> List[Track]:
        """Get tracks from a playlist"""
        endpoint = f"playlists/{playlist_id}/tracks"
        data = self._request("GET", endpoint)
        
        tracks = []
        for item in data.get("items", []):
            if item.get("track"):
                track = self._parse_track(item["track"])
                tracks.append(track)
        
        return tracks
    
    def get_recommendations(
        self,
        seed_genres: Optional[List[str]] = None,
        seed_tracks: Optional[List[str]] = None,
        target_tempo: Optional[int] = None,
        target_energy: Optional[float] = None,
        target_valence: Optional[float] = None,
        limit: int = 20
    ) -> List[Track]:
        """Get recommendations from Spotify"""
        params = {"limit": min(limit, 100)}
        
        if seed_genres:
            params["seed_genres"] = ",".join(seed_genres[:5])
        if seed_tracks:
            params["seed_tracks"] = ",".join(seed_tracks[:5])
        
        # Spotify accepts target audio features
        if target_tempo:
            params["target_tempo"] = target_tempo
        if target_energy is not None:
            params["target_energy"] = target_energy
        if target_valence is not None:
            params["target_valence"] = target_valence
        
        # Need at least one seed
        if not seed_genres and not seed_tracks:
            params["seed_genres"] = "pop"
        
        data = self._request("GET", "recommendations", params=params)
        
        tracks = []
        for item in data.get("tracks", []):
            track = self._parse_track(item)
            tracks.append(track)
        
        return tracks[:limit]
    
    def get_audio_features(self, track_ids: List[str]) -> Dict[str, Dict]:
        """
        Get audio features for multiple tracks.
        
        Args:
            track_ids: List of Spotify track IDs (max 100)
        
        Returns:
            Dict mapping track_id to audio features
        """
        if not track_ids:
            return {}
        
        # Spotify allows up to 100 IDs
        batch = track_ids[:100]
        params = {"ids": ",".join(batch)}
        
        data = self._request("GET", "audio-features", params=params)
        
        features_map = {}
        for feat in data.get("audio_features", []):
            if feat:
                features_map[feat["id"]] = feat
        
        return features_map
    
    def _parse_track(self, item: Dict) -> Track:
        """Parse Spotify track object to Track"""
        return Track(
            id=item["id"],
            name=item["name"],
            artists=[artist["name"] for artist in item.get("artists", [])],
            album=item.get("album", {}).get("name", ""),
            duration_ms=item.get("duration_ms", 0),
            service="spotify",
            uri=item.get("uri", ""),
            external_url=item.get("external_urls", {}).get("spotify"),
            preview_url=item.get("preview_url"),
            popularity=item.get("popularity")
        )
    
    def _parse_playlist(self, item: Dict) -> Playlist:
        """Parse Spotify playlist object to Playlist"""
        images = item.get("images", [])
        image_url = images[0]["url"] if images else None
        
        return Playlist(
            id=item["id"],
            name=item["name"],
            description=item.get("description", ""),
            service="spotify",
            uri=item.get("uri", ""),
            track_count=item.get("tracks", {}).get("total", 0),
            external_url=item.get("external_urls", {}).get("spotify"),
            image_url=image_url,
            owner=item.get("owner", {}).get("display_name")
        )
    
    def _filter_by_audio_features(
        self,
        tracks: List[Track],
        tempo_range: Optional[tuple[int, int]],
        energy_range: Optional[tuple[float, float]]
    ) -> List[Track]:
        """Filter tracks by audio features"""
        if not tracks:
            return tracks
        
        # Get audio features for all tracks
        track_ids = [t.id for t in tracks]
        features = self.get_audio_features(track_ids)
        
        filtered = []
        for track in tracks:
            feat = features.get(track.id)
            if not feat:
                continue
            
            # Apply tempo filter
            if tempo_range:
                tempo = feat.get("tempo", 0)
                if not (tempo_range[0] <= tempo <= tempo_range[1]):
                    continue
            
            # Apply energy filter
            if energy_range:
                energy = feat.get("energy", 0)
                if not (energy_range[0] <= energy <= energy_range[1]):
                    continue
            
            # Enrich track with audio features
            track.tempo = feat.get("tempo")
            track.energy = feat.get("energy")
            track.valence = feat.get("valence")
            
            filtered.append(track)
        
        return filtered
