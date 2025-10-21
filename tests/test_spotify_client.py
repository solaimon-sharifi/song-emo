"""
Tests for Spotify streaming client
"""
import pytest
from datetime import datetime, timedelta
from unittest.mock import Mock, patch, MagicMock
import requests

from src.streaming.spotify_client import SpotifyClient
from src.streaming.config import SpotifyConfig
from src.streaming.base import (
    AuthenticationError,
    ServiceUnavailableError,
    RateLimitError
)


@pytest.fixture
def spotify_config():
    """Valid Spotify configuration"""
    return SpotifyConfig(
        client_id="test_client_id",
        client_secret="test_client_secret",
        market="US"
    )


@pytest.fixture
def unauthenticated_client(spotify_config):
    """Spotify client before authentication"""
    return SpotifyClient(spotify_config)


@pytest.fixture
def authenticated_client(spotify_config):
    """Authenticated Spotify client"""
    client = SpotifyClient(spotify_config)
    client._access_token = "mock_token"
    client._token_expires_at = datetime.now() + timedelta(hours=1)
    client._authenticated = True
    return client


@pytest.fixture
def mock_track_response():
    """Mock Spotify track API response"""
    return {
        "id": "track123",
        "name": "Test Track",
        "artists": [
            {"name": "Artist 1"},
            {"name": "Artist 2"}
        ],
        "album": {"name": "Test Album"},
        "duration_ms": 240000,
        "uri": "spotify:track:track123",
        "external_urls": {"spotify": "https://open.spotify.com/track/track123"},
        "preview_url": "https://preview.spotify.com/track123.mp3",
        "popularity": 85
    }


@pytest.fixture
def mock_playlist_response():
    """Mock Spotify playlist API response"""
    return {
        "id": "playlist123",
        "name": "Test Playlist",
        "description": "A test playlist",
        "uri": "spotify:playlist:playlist123",
        "tracks": {"total": 50},
        "external_urls": {"spotify": "https://open.spotify.com/playlist/playlist123"},
        "images": [{"url": "https://image.spotify.com/playlist123.jpg"}],
        "owner": {"display_name": "Test User"}
    }


class TestSpotifyClientInit:
    """Test client initialization"""
    
    def test_init_with_valid_config(self, spotify_config):
        """Should initialize with valid config"""
        client = SpotifyClient(spotify_config)
        assert client.service_name == "spotify"
        assert client.config == spotify_config
        assert not client.is_authenticated()
    
    def test_service_name(self, unauthenticated_client):
        """Should return correct service name"""
        assert unauthenticated_client.service_name == "spotify"


class TestAuthentication:
    """Test authentication flow"""
    
    @patch('src.streaming.spotify_client.requests.post')
    def test_authenticate_success(self, mock_post, unauthenticated_client):
        """Should authenticate successfully"""
        mock_response = Mock()
        mock_response.json.return_value = {
            "access_token": "new_token",
            "token_type": "Bearer",
            "expires_in": 3600
        }
        mock_post.return_value = mock_response
        
        result = unauthenticated_client.authenticate()
        
        assert result is True
        assert unauthenticated_client.is_authenticated()
        assert unauthenticated_client._access_token == "new_token"
        assert mock_post.call_count == 1
    
    @patch('src.streaming.spotify_client.requests.post')
    def test_authenticate_invalid_credentials(self, mock_post, unauthenticated_client):
        """Should raise error on invalid credentials"""
        mock_post.side_effect = requests.HTTPError("401 Unauthorized")
        
        with pytest.raises(AuthenticationError):
            unauthenticated_client.authenticate()
    
    def test_authenticate_missing_credentials(self):
        """Should raise error when credentials not configured"""
        config = SpotifyConfig(client_id="", client_secret="")
        client = SpotifyClient(config)
        
        with pytest.raises(AuthenticationError, match="not configured"):
            client.authenticate()
    
    @patch('src.streaming.spotify_client.requests.post')
    def test_authenticate_network_error(self, mock_post, unauthenticated_client):
        """Should raise error on network failure"""
        mock_post.side_effect = requests.ConnectionError()
        
        with pytest.raises(AuthenticationError):
            unauthenticated_client.authenticate()
    
    def test_ensure_authenticated_calls_authenticate(self, unauthenticated_client):
        """Should call authenticate if not authenticated"""
        with patch.object(unauthenticated_client, 'authenticate') as mock_auth:
            unauthenticated_client.ensure_authenticated()
            mock_auth.assert_called_once()
    
    def test_ensure_authenticated_skips_if_authenticated(self, authenticated_client):
        """Should not authenticate if already authenticated"""
        with patch.object(authenticated_client, 'authenticate') as mock_auth:
            authenticated_client.ensure_authenticated()
            mock_auth.assert_not_called()


class TestSearchTracks:
    """Test track search"""
    
    @patch('src.streaming.spotify_client.requests.request')
    def test_search_tracks_success(self, mock_request, authenticated_client, mock_track_response):
        """Should search tracks successfully"""
        mock_response = Mock()
        mock_response.json.return_value = {
            "tracks": {
                "items": [mock_track_response]
            }
        }
        mock_request.return_value = mock_response
        
        tracks = authenticated_client.search_tracks("happy music")
        
        assert len(tracks) == 1
        assert tracks[0].id == "track123"
        assert tracks[0].name == "Test Track"
        assert tracks[0].service == "spotify"
        assert len(tracks[0].artists) == 2
    
    @patch('src.streaming.spotify_client.requests.request')
    def test_search_tracks_with_genres(self, mock_request, authenticated_client, mock_track_response):
        """Should include genres in search query"""
        mock_response = Mock()
        mock_response.json.return_value = {"tracks": {"items": [mock_track_response]}}
        mock_request.return_value = mock_response
        
        authenticated_client.search_tracks("happy", genres=["pop", "dance", "electronic"])
        
        # Check query includes genres
        call_args = mock_request.call_args
        query = call_args.kwargs['params']['q']
        assert "genre:pop" in query
        assert "genre:dance" in query
    
    @patch('src.streaming.spotify_client.requests.request')
    def test_search_tracks_empty_results(self, mock_request, authenticated_client):
        """Should handle empty results"""
        mock_response = Mock()
        mock_response.json.return_value = {"tracks": {"items": []}}
        mock_request.return_value = mock_response
        
        tracks = authenticated_client.search_tracks("nonexistent")
        
        assert tracks == []
    
    @patch('src.streaming.spotify_client.requests.request')
    def test_search_tracks_limit(self, mock_request, authenticated_client, mock_track_response):
        """Should respect limit parameter"""
        mock_response = Mock()
        mock_response.json.return_value = {
            "tracks": {"items": [mock_track_response] * 10}
        }
        mock_request.return_value = mock_response
        
        tracks = authenticated_client.search_tracks("test", limit=5)
        
        assert len(tracks) == 5
    
    @patch('src.streaming.spotify_client.requests.request')
    def test_search_tracks_rate_limit(self, mock_request, authenticated_client):
        """Should raise RateLimitError on 429"""
        mock_response = Mock()
        mock_response.status_code = 429
        mock_response.headers = {"Retry-After": "60"}
        mock_request.return_value = mock_response
        
        with pytest.raises(RateLimitError):
            authenticated_client.search_tracks("test")
    
    @patch('src.streaming.spotify_client.requests.request')
    def test_search_tracks_service_error(self, mock_request, authenticated_client):
        """Should raise ServiceUnavailableError on 500+"""
        mock_error = requests.HTTPError()
        mock_error.response = Mock(status_code=503)
        mock_request.side_effect = mock_error
        
        with pytest.raises(ServiceUnavailableError):
            authenticated_client.search_tracks("test")


class TestSearchPlaylists:
    """Test playlist search"""
    
    @patch('src.streaming.spotify_client.requests.request')
    def test_search_playlists_success(self, mock_request, authenticated_client, mock_playlist_response):
        """Should search playlists successfully"""
        mock_response = Mock()
        mock_response.json.return_value = {
            "playlists": {"items": [mock_playlist_response]}
        }
        mock_request.return_value = mock_response
        
        playlists = authenticated_client.search_playlists("chill vibes")
        
        assert len(playlists) == 1
        assert playlists[0].id == "playlist123"
        assert playlists[0].name == "Test Playlist"
        assert playlists[0].track_count == 50
    
    @patch('src.streaming.spotify_client.requests.request')
    def test_search_playlists_limit(self, mock_request, authenticated_client, mock_playlist_response):
        """Should respect limit"""
        mock_response = Mock()
        mock_response.json.return_value = {
            "playlists": {"items": [mock_playlist_response] * 10}
        }
        mock_request.return_value = mock_response
        
        playlists = authenticated_client.search_playlists("test", limit=3)
        
        assert len(playlists) == 3


class TestGetPlaylistTracks:
    """Test getting playlist tracks"""
    
    @patch('src.streaming.spotify_client.requests.request')
    def test_get_playlist_tracks_success(self, mock_request, authenticated_client, mock_track_response):
        """Should get playlist tracks"""
        mock_response = Mock()
        mock_response.json.return_value = {
            "items": [{"track": mock_track_response}]
        }
        mock_request.return_value = mock_response
        
        tracks = authenticated_client.get_playlist_tracks("playlist123")
        
        assert len(tracks) == 1
        assert tracks[0].id == "track123"
    
    @patch('src.streaming.spotify_client.requests.request')
    def test_get_playlist_tracks_empty(self, mock_request, authenticated_client):
        """Should handle empty playlist"""
        mock_response = Mock()
        mock_response.json.return_value = {"items": []}
        mock_request.return_value = mock_response
        
        tracks = authenticated_client.get_playlist_tracks("empty_playlist")
        
        assert tracks == []


class TestGetRecommendations:
    """Test recommendations API"""
    
    @patch('src.streaming.spotify_client.requests.request')
    def test_get_recommendations_with_seeds(self, mock_request, authenticated_client, mock_track_response):
        """Should get recommendations with seed genres"""
        mock_response = Mock()
        mock_response.json.return_value = {
            "tracks": [mock_track_response]
        }
        mock_request.return_value = mock_response
        
        tracks = authenticated_client.get_recommendations(
            seed_genres=["pop", "rock"],
            target_tempo=120,
            target_energy=0.8,
            target_valence=0.7
        )
        
        assert len(tracks) == 1
        call_args = mock_request.call_args
        params = call_args.kwargs['params']
        assert params['seed_genres'] == "pop,rock"
        assert params['target_tempo'] == 120
        assert params['target_energy'] == 0.8
        assert params['target_valence'] == 0.7
    
    @patch('src.streaming.spotify_client.requests.request')
    def test_get_recommendations_no_seeds(self, mock_request, authenticated_client, mock_track_response):
        """Should use default seed if none provided"""
        mock_response = Mock()
        mock_response.json.return_value = {"tracks": [mock_track_response]}
        mock_request.return_value = mock_response
        
        tracks = authenticated_client.get_recommendations()
        
        call_args = mock_request.call_args
        params = call_args.kwargs['params']
        assert "seed_genres" in params


class TestAudioFeatures:
    """Test audio features fetching"""
    
    @patch('src.streaming.spotify_client.requests.request')
    def test_get_audio_features_success(self, mock_request, authenticated_client):
        """Should fetch audio features"""
        mock_response = Mock()
        mock_response.json.return_value = {
            "audio_features": [
                {
                    "id": "track1",
                    "tempo": 120.5,
                    "energy": 0.8,
                    "valence": 0.6
                },
                {
                    "id": "track2",
                    "tempo": 90.0,
                    "energy": 0.4,
                    "valence": 0.3
                }
            ]
        }
        mock_request.return_value = mock_response
        
        features = authenticated_client.get_audio_features(["track1", "track2"])
        
        assert len(features) == 2
        assert features["track1"]["tempo"] == 120.5
        assert features["track2"]["energy"] == 0.4
    
    def test_get_audio_features_empty_list(self, authenticated_client):
        """Should handle empty track list"""
        features = authenticated_client.get_audio_features([])
        assert features == {}


class TestFiltering:
    """Test audio feature filtering"""
    
    @patch.object(SpotifyClient, 'get_audio_features')
    def test_filter_by_tempo(self, mock_features, authenticated_client, mock_track_response):
        """Should filter tracks by tempo range"""
        mock_features.return_value = {
            "track123": {"tempo": 120, "energy": 0.8, "valence": 0.7}
        }
        
        from src.streaming.base import Track
        tracks = [authenticated_client._parse_track(mock_track_response)]
        
        filtered = authenticated_client._filter_by_audio_features(
            tracks,
            tempo_range=(100, 130),
            energy_range=None
        )
        
        assert len(filtered) == 1
        assert filtered[0].tempo == 120
    
    @patch.object(SpotifyClient, 'get_audio_features')
    def test_filter_by_energy(self, mock_features, authenticated_client, mock_track_response):
        """Should filter tracks by energy range"""
        mock_features.return_value = {
            "track123": {"tempo": 120, "energy": 0.3, "valence": 0.7}
        }
        
        tracks = [authenticated_client._parse_track(mock_track_response)]
        
        filtered = authenticated_client._filter_by_audio_features(
            tracks,
            tempo_range=None,
            energy_range=(0.5, 1.0)
        )
        
        assert len(filtered) == 0  # Energy 0.3 is below range
    
    @patch.object(SpotifyClient, 'get_audio_features')
    def test_filter_enriches_tracks(self, mock_features, authenticated_client, mock_track_response):
        """Should enrich tracks with audio features"""
        mock_features.return_value = {
            "track123": {"tempo": 120, "energy": 0.8, "valence": 0.7}
        }
        
        tracks = [authenticated_client._parse_track(mock_track_response)]
        
        filtered = authenticated_client._filter_by_audio_features(
            tracks,
            tempo_range=(100, 140),
            energy_range=None
        )
        
        assert filtered[0].tempo == 120
        assert filtered[0].energy == 0.8
        assert filtered[0].valence == 0.7
    
    @patch.object(SpotifyClient, 'get_audio_features')
    def test_filter_missing_features(self, mock_features, authenticated_client, mock_track_response):
        """Should skip tracks with missing audio features"""
        mock_features.return_value = {}  # No features returned
        
        tracks = [authenticated_client._parse_track(mock_track_response)]
        
        filtered = authenticated_client._filter_by_audio_features(
            tracks,
            tempo_range=(100, 140),
            energy_range=None
        )
        
        assert len(filtered) == 0  # Track skipped due to missing features


class TestRequestHandling:
    """Test HTTP request handling and errors"""
    
    @patch('src.streaming.spotify_client.requests.request')
    def test_request_non_http_error(self, mock_request, authenticated_client):
        """Should raise non-HTTP errors"""
        mock_request.side_effect = requests.ConnectionError("Network error")
        
        with pytest.raises(requests.ConnectionError):
            authenticated_client._request("GET", "test")
    
    @patch('src.streaming.spotify_client.requests.request')
    def test_search_with_filtering(self, mock_request, authenticated_client, mock_track_response):
        """Should apply filters to search results"""
        mock_response = Mock()
        mock_response.json.return_value = {"tracks": {"items": [mock_track_response]}}
        mock_request.return_value = mock_response
        
        with patch.object(authenticated_client, '_filter_by_audio_features') as mock_filter:
            mock_filter.return_value = []
            
            tracks = authenticated_client.search_tracks(
                "test",
                tempo_range=(120, 140)
            )
            
            mock_filter.assert_called_once()
    
    @patch('src.streaming.spotify_client.requests.request')
    def test_get_recommendations_with_seed_tracks(self, mock_request, authenticated_client, mock_track_response):
        """Should include seed tracks in recommendations"""
        mock_response = Mock()
        mock_response.json.return_value = {"tracks": [mock_track_response]}
        mock_request.return_value = mock_response
        
        tracks = authenticated_client.get_recommendations(
            seed_tracks=["track1", "track2"],
            seed_genres=["pop"]
        )
        
        call_args = mock_request.call_args
        params = call_args.kwargs['params']
        assert "seed_tracks" in params
        assert params["seed_tracks"] == "track1,track2"
    
    @patch.object(SpotifyClient, 'get_audio_features')
    def test_filter_empty_tracks_list(self, mock_features, authenticated_client):
        """Should handle empty tracks list"""
        result = authenticated_client._filter_by_audio_features(
            [],
            tempo_range=(100, 140),
            energy_range=None
        )
        
        assert result == []
        mock_features.assert_not_called()
    
    @patch.object(SpotifyClient, 'get_audio_features')
    def test_filter_tempo_out_of_range(self, mock_features, authenticated_client, mock_track_response):
        """Should filter out tracks with tempo outside range"""
        mock_features.return_value = {
            "track123": {"tempo": 200, "energy": 0.8, "valence": 0.7}
        }
        
        tracks = [authenticated_client._parse_track(mock_track_response)]
        
        filtered = authenticated_client._filter_by_audio_features(
            tracks,
            tempo_range=(100, 140),
            energy_range=None
        )
        
        assert len(filtered) == 0  # Tempo 200 is above range
