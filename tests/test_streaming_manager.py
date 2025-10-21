"""
Tests for Streaming Service Manager
"""
import pytest
from unittest.mock import Mock, patch, MagicMock

from src.streaming.manager import StreamingServiceManager
from src.streaming.config import StreamingServicesConfig, SpotifyConfig
from src.streaming.base import Track, Playlist


@pytest.fixture
def spotify_config():
    """Valid Spotify configuration"""
    return SpotifyConfig(
        client_id="test_id",
        client_secret="test_secret"
    )


@pytest.fixture
def services_config(spotify_config):
    """Configuration with Spotify enabled"""
    return StreamingServicesConfig(spotify=spotify_config)


@pytest.fixture
def manager(services_config):
    """Manager with mocked Spotify client"""
    with patch('src.streaming.manager.SpotifyClient') as mock_client_class:
        manager = StreamingServiceManager(services_config)
        # Replace with mock instance
        mock_client = Mock()
        mock_client.authenticate.return_value = True
        manager._clients["spotify"] = mock_client
        yield manager


@pytest.fixture
def sample_tracks():
    """Sample track data"""
    return [
        Track(
            id="1",
            name="Happy Song",
            artists=["Artist A"],
            album="Album 1",
            duration_ms=180000,
            service="spotify",
            uri="spotify:track:1"
        ),
        Track(
            id="2",
            name="Sad Song",
            artists=["Artist B"],
            album="Album 2",
            duration_ms=240000,
            service="spotify",
            uri="spotify:track:2"
        )
    ]


@pytest.fixture
def sample_playlists():
    """Sample playlist data"""
    return [
        Playlist(
            id="pl1",
            name="Happy Vibes",
            description="Feel good music",
            service="spotify",
            uri="spotify:playlist:pl1",
            track_count=50
        ),
        Playlist(
            id="pl2",
            name="Chill Out",
            description="Relaxing tunes",
            service="spotify",
            uri="spotify:playlist:pl2",
            track_count=30
        )
    ]


class TestManagerInitialization:
    """Test manager initialization"""
    
    @patch('src.streaming.manager.SpotifyClient')
    def test_init_with_spotify_config(self, mock_spotify, services_config):
        """Should initialize with Spotify when configured"""
        manager = StreamingServiceManager(services_config)
        
        mock_spotify.assert_called_once_with(services_config.spotify)
        assert manager.has_services()
        assert "spotify" in manager.get_enabled_services()
    
    def test_init_without_config(self):
        """Should handle no configured services"""
        empty_config = StreamingServicesConfig()
        manager = StreamingServiceManager(empty_config)
        
        assert not manager.has_services()
        assert manager.get_enabled_services() == []
    
    def test_get_enabled_services(self, manager):
        """Should return list of enabled services"""
        services = manager.get_enabled_services()
        assert isinstance(services, list)
        assert "spotify" in services


class TestSearchTracks:
    """Test track search aggregation"""
    
    def test_search_tracks_success(self, manager, sample_tracks):
        """Should search tracks from all services"""
        manager._clients["spotify"].search_tracks.return_value = sample_tracks
        
        results = manager.search_tracks("happy music")
        
        assert len(results) == 2
        assert results[0].name == "Happy Song"
        manager._clients["spotify"].search_tracks.assert_called_once()
    
    def test_search_tracks_with_limit(self, manager, sample_tracks):
        """Should respect limit parameter"""
        manager._clients["spotify"].search_tracks.return_value = sample_tracks
        
        results = manager.search_tracks("test", limit=1)
        
        call_args = manager._clients["spotify"].search_tracks.call_args
        assert call_args.kwargs["limit"] == 1
    
    def test_search_tracks_with_kwargs(self, manager, sample_tracks):
        """Should pass additional kwargs to client"""
        manager._clients["spotify"].search_tracks.return_value = sample_tracks
        
        manager.search_tracks(
            "energetic",
            genres=["rock", "edm"],
            tempo_range=(120, 180)
        )
        
        call_args = manager._clients["spotify"].search_tracks.call_args
        assert "genres" in call_args.kwargs
        assert "tempo_range" in call_args.kwargs
    
    def test_search_tracks_no_services(self):
        """Should handle no configured services"""
        empty_config = StreamingServicesConfig()
        manager = StreamingServiceManager(empty_config)
        
        results = manager.search_tracks("test")
        
        assert results == []
    
    def test_search_tracks_service_error(self, manager):
        """Should handle service errors gracefully"""
        manager._clients["spotify"].search_tracks.side_effect = Exception("API Error")
        
        results = manager.search_tracks("test")
        
        assert results == []  # Should not raise, just return empty
    
    def test_search_tracks_client_not_found(self, manager):
        """Should skip if client not in dict"""
        results = manager.search_tracks("test", services=["nonexistent"])
        
        assert results == []
    
    def test_search_tracks_specific_services(self, manager, sample_tracks):
        """Should search only specified services"""
        manager._clients["spotify"].search_tracks.return_value = sample_tracks
        manager._clients["other"] = Mock()  # Add fake service
        
        results = manager.search_tracks("test", services=["spotify"])
        
        manager._clients["spotify"].search_tracks.assert_called_once()
        assert not manager._clients["other"].called


class TestSearchPlaylists:
    """Test playlist search"""
    
    def test_search_playlists_success(self, manager, sample_playlists):
        """Should search playlists from all services"""
        manager._clients["spotify"].search_playlists.return_value = sample_playlists
        
        results = manager.search_playlists("happy")
        
        assert len(results) == 2
        assert results[0].name == "Happy Vibes"
    
    def test_search_playlists_with_limit(self, manager, sample_playlists):
        """Should respect limit"""
        manager._clients["spotify"].search_playlists.return_value = sample_playlists * 10
        
        results = manager.search_playlists("test", limit=5)
        
        assert len(results) <= 5
    
    def test_search_playlists_no_services(self):
        """Should handle no services"""
        empty_config = StreamingServicesConfig()
        manager = StreamingServiceManager(empty_config)
        
        results = manager.search_playlists("test")
        
        assert results == []
    
    def test_search_playlists_service_error(self, manager):
        """Should handle errors"""
        manager._clients["spotify"].search_playlists.side_effect = Exception("Error")
        
        results = manager.search_playlists("test")
        
        assert results == []
    
    def test_search_playlists_client_not_found(self, manager):
        """Should skip missing clients"""
        results = manager.search_playlists("test", services=["nonexistent"])
        
        assert results == []


class TestGetRecommendations:
    """Test recommendations aggregation"""
    
    def test_get_recommendations_with_mood(self, manager, sample_tracks):
        """Should get recommendations based on mood"""
        manager._clients["spotify"].get_recommendations.return_value = sample_tracks
        
        results = manager.get_recommendations(
            mood="happy",
            target_tempo=120,
            target_energy=0.8
        )
        
        assert len(results) == 2
        call_args = manager._clients["spotify"].get_recommendations.call_args
        assert "seed_genres" in call_args.kwargs
        assert call_args.kwargs["target_tempo"] == 120
        assert call_args.kwargs["target_energy"] == 0.8
    
    def test_get_recommendations_service_error(self, manager):
        """Should handle service errors in recommendations"""
        manager._clients["spotify"].get_recommendations.side_effect = Exception("Error")
        
        results = manager.get_recommendations(mood="happy")
        
        assert results == []
    
    def test_get_recommendations_client_not_found(self, manager):
        """Should skip missing clients"""
        results = manager.get_recommendations(mood="happy", services=["nonexistent"])
        
        assert results == []
    
    def test_get_recommendations_mood_mapping(self, manager):
        """Should map moods to appropriate genres"""
        manager._clients["spotify"].get_recommendations.return_value = []
        
        # Test different moods
        moods_to_test = ["happy", "sad", "energetic", "calm", "focused", "romantic"]
        
        for mood in moods_to_test:
            manager.get_recommendations(mood=mood)
            call_args = manager._clients["spotify"].get_recommendations.call_args
            genres = call_args.kwargs["seed_genres"]
            assert isinstance(genres, list)
            assert len(genres) > 0
    
    def test_get_recommendations_unknown_mood(self, manager):
        """Should use default genres for unknown mood"""
        manager._clients["spotify"].get_recommendations.return_value = []
        
        manager.get_recommendations(mood="unknown_mood")
        
        call_args = manager._clients["spotify"].get_recommendations.call_args
        genres = call_args.kwargs["seed_genres"]
        assert "pop" in genres
    
    def test_get_recommendations_no_services(self):
        """Should handle no services"""
        empty_config = StreamingServicesConfig()
        manager = StreamingServiceManager(empty_config)
        
        results = manager.get_recommendations(mood="happy")
        
        assert results == []


class TestGetPlaylistTracks:
    """Test getting playlist tracks"""
    
    def test_get_playlist_tracks_success(self, manager, sample_tracks):
        """Should get tracks from playlist"""
        manager._clients["spotify"].get_playlist_tracks.return_value = sample_tracks
        
        results = manager.get_playlist_tracks("playlist123", service="spotify")
        
        assert len(results) == 2
        manager._clients["spotify"].get_playlist_tracks.assert_called_once_with("playlist123")
    
    def test_get_playlist_tracks_unknown_service(self, manager):
        """Should handle unknown service"""
        results = manager.get_playlist_tracks("playlist123", service="unknown")
        
        assert results == []
    
    def test_get_playlist_tracks_error(self, manager):
        """Should handle service errors"""
        manager._clients["spotify"].get_playlist_tracks.side_effect = Exception("Error")
        
        results = manager.get_playlist_tracks("playlist123", service="spotify")
        
        assert results == []


class TestDeduplication:
    """Test track deduplication"""
    
    def test_deduplicate_identical_tracks(self, manager):
        """Should remove exact duplicates"""
        tracks = [
            Track(id="1", name="Song A", artists=["Artist"], album="Album", duration_ms=180000, service="spotify", uri="spotify:track:1"),
            Track(id="2", name="Song A", artists=["Artist"], album="Album", duration_ms=180000, service="spotify", uri="spotify:track:2"),
        ]
        
        unique = manager._deduplicate_tracks(tracks)
        
        assert len(unique) == 1
    
    def test_deduplicate_case_insensitive(self, manager):
        """Should deduplicate case-insensitively"""
        tracks = [
            Track(id="1", name="Happy Song", artists=["Artist"], album="A", duration_ms=180000, service="spotify", uri="spotify:track:1"),
            Track(id="2", name="happy song", artists=["ARTIST"], album="A", duration_ms=180000, service="spotify", uri="spotify:track:2"),
        ]
        
        unique = manager._deduplicate_tracks(tracks)
        
        assert len(unique) == 1
    
    def test_deduplicate_different_songs(self, manager):
        """Should keep different songs"""
        tracks = [
            Track(id="1", name="Song A", artists=["Artist 1"], album="A", duration_ms=180000, service="spotify", uri="spotify:track:1"),
            Track(id="2", name="Song B", artists=["Artist 2"], album="B", duration_ms=180000, service="spotify", uri="spotify:track:2"),
        ]
        
        unique = manager._deduplicate_tracks(tracks)
        
        assert len(unique) == 2
    
    def test_deduplicate_no_artists(self, manager):
        """Should handle tracks without artists"""
        tracks = [
            Track(id="1", name="Song", artists=[], album="A", duration_ms=180000, service="spotify", uri="spotify:track:1"),
            Track(id="2", name="Song", artists=[], album="A", duration_ms=180000, service="spotify", uri="spotify:track:2"),
        ]
        
        unique = manager._deduplicate_tracks(tracks)
        
        assert len(unique) == 1


class TestAuthentication:
    """Test service authentication"""
    
    def test_authenticate_all_success(self, manager):
        """Should authenticate all services"""
        manager._clients["spotify"].authenticate.return_value = True
        
        results = manager.authenticate_all()
        
        assert results["spotify"] is True
        manager._clients["spotify"].authenticate.assert_called_once()
    
    def test_authenticate_all_failure(self, manager):
        """Should handle authentication failures"""
        manager._clients["spotify"].authenticate.side_effect = Exception("Auth failed")
        
        results = manager.authenticate_all()
        
        assert results["spotify"] is False
    
    def test_authenticate_all_multiple_services(self, manager):
        """Should authenticate multiple services"""
        mock_client2 = Mock()
        mock_client2.authenticate.return_value = True
        manager._clients["other"] = mock_client2
        
        results = manager.authenticate_all()
        
        assert "spotify" in results
        assert "other" in results


class TestGetClient:
    """Test getting specific clients"""
    
    def test_get_client_existing(self, manager):
        """Should return existing client"""
        client = manager.get_client("spotify")
        
        assert client is not None
        assert client == manager._clients["spotify"]
    
    def test_get_client_nonexistent(self, manager):
        """Should return None for non-existent service"""
        client = manager.get_client("unknown_service")
        
        assert client is None


class TestDataclassSerialization:
    """Test Track, Playlist, and SearchResult serialization"""
    
    def test_track_to_dict(self):
        """Should serialize Track to dict"""
        from src.streaming.base import Track
        
        track = Track(
            id="123",
            name="Test Song",
            artists=["Artist 1", "Artist 2"],
            album="Test Album",
            duration_ms=180000,
            service="spotify",
            uri="spotify:track:123",
            external_url="https://open.spotify.com/track/123",
            preview_url="https://preview.url",
            popularity=85,
            tempo=120.5,
            energy=0.8,
            valence=0.7
        )
        
        track_dict = track.to_dict()
        
        assert track_dict["id"] == "123"
        assert track_dict["name"] == "Test Song"
        assert len(track_dict["artists"]) == 2
        assert track_dict["tempo"] == 120.5
        assert track_dict["energy"] == 0.8
    
    def test_playlist_to_dict(self):
        """Should serialize Playlist to dict"""
        from src.streaming.base import Playlist
        
        playlist = Playlist(
            id="pl123",
            name="Test Playlist",
            description="A test playlist",
            service="spotify",
            uri="spotify:playlist:pl123",
            track_count=50,
            external_url="https://open.spotify.com/playlist/pl123",
            image_url="https://image.url",
            owner="Test User"
        )
        
        playlist_dict = playlist.to_dict()
        
        assert playlist_dict["id"] == "pl123"
        assert playlist_dict["track_count"] == 50
        assert playlist_dict["owner"] == "Test User"
    
    def test_search_result_to_dict(self):
        """Should serialize SearchResult to dict"""
        from src.streaming.base import SearchResult, Track, Playlist
        
        track = Track(
            id="1", name="Song", artists=["Artist"], album="Album",
            duration_ms=180000, service="spotify", uri="spotify:track:1"
        )
        playlist = Playlist(
            id="pl1", name="Playlist", description="Desc", service="spotify",
            uri="spotify:playlist:pl1", track_count=10
        )
        
        result = SearchResult(
            tracks=[track],
            playlists=[playlist],
            query="test query",
            service="spotify",
            total_tracks=1,
            total_playlists=1
        )
        
        result_dict = result.to_dict()
        
        assert result_dict["query"] == "test query"
        assert len(result_dict["tracks"]) == 1
        assert len(result_dict["playlists"]) == 1


class TestConfigHelpers:
    """Test configuration helper functions"""
    
    def test_any_configured_with_services(self, services_config):
        """Should return True if any service configured"""
        assert services_config.any_configured() is True
    
    def test_any_configured_without_services(self):
        """Should return False if no services configured"""
        empty_config = StreamingServicesConfig()
        assert empty_config.any_configured() is False
    
    def test_load_config_function(self):
        """Should load config from environment"""
        from src.streaming.config import load_config
        
        config = load_config()
        
        assert isinstance(config, StreamingServicesConfig)
        assert hasattr(config, 'spotify')
        assert hasattr(config, 'apple_music')
    
    def test_get_enabled_services_all(self):
        """Should list all enabled services"""
        from src.streaming.config import (
            SpotifyConfig,
            AppleMusicConfig,
            YouTubeMusicConfig,
            TidalConfig
        )
        
        config = StreamingServicesConfig(
            spotify=SpotifyConfig(client_id="id1", client_secret="secret1"),
            apple_music=AppleMusicConfig(key_id="key", team_id="team", private_key_path="/path"),
            youtube_music=YouTubeMusicConfig(api_key="key"),
            tidal=TidalConfig(client_id="tidal_id", client_secret="tidal_secret")
        )
        
        enabled = config.get_enabled_services()
        
        assert "spotify" in enabled
        assert "apple_music" in enabled
        assert "youtube_music" in enabled
        assert "tidal" in enabled
        assert len(enabled) == 4
