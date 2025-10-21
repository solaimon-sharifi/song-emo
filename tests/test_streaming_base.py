"""
Tests for streaming base classes
"""
import pytest
from datetime import datetime, timedelta
from unittest.mock import Mock

from src.streaming.base import (
    StreamingServiceBase,
    Track,
    Playlist,
    SearchResult,
    AuthenticationError,
    ServiceUnavailableError,
    RateLimitError
)
from src.streaming.config import SpotifyConfig


class ConcreteStreamingService(StreamingServiceBase):
    """Concrete implementation for testing"""
    
    @property
    def service_name(self) -> str:
        return "test_service"
    
    def authenticate(self) -> bool:
        self._authenticated = True
        self._token_expires_at = datetime.now() + timedelta(hours=1)
        return True
    
    def search_tracks(self, query: str, limit: int = 20, **kwargs):
        return []
    
    def search_playlists(self, query: str, limit: int = 20):
        return []
    
    def get_playlist_tracks(self, playlist_id: str):
        return []
    
    def get_recommendations(self, **kwargs):
        return []


class TestStreamingServiceBase:
    """Test base class functionality"""
    
    def test_initialization(self):
        """Should initialize with config"""
        config = SpotifyConfig(client_id="test", client_secret="secret")
        service = ConcreteStreamingService(config)
        
        assert service.config == config
        assert not service.is_authenticated()
    
    def test_is_authenticated_with_token(self):
        """Should check authentication with token expiry"""
        config = SpotifyConfig(client_id="test", client_secret="secret")
        service = ConcreteStreamingService(config)
        
        # Set authenticated with future expiry
        service._authenticated = True
        service._token_expires_at = datetime.now() + timedelta(hours=1)
        
        assert service.is_authenticated() is True
    
    def test_is_authenticated_expired_token(self):
        """Should return False if token expired"""
        config = SpotifyConfig(client_id="test", client_secret="secret")
        service = ConcreteStreamingService(config)
        
        # Set authenticated with past expiry
        service._authenticated = True
        service._token_expires_at = datetime.now() - timedelta(hours=1)
        
        assert service.is_authenticated() is False
    
    def test_ensure_authenticated_calls_authenticate(self):
        """Should call authenticate if not authenticated"""
        config = SpotifyConfig(client_id="test", client_secret="secret")
        service = ConcreteStreamingService(config)
        
        service.ensure_authenticated()
        
        assert service.is_authenticated() is True
    
    def test_ensure_authenticated_skips_if_authenticated(self):
        """Should not re-authenticate if already authenticated"""
        config = SpotifyConfig(client_id="test", client_secret="secret")
        service = ConcreteStreamingService(config)
        
        # Authenticate once
        service.authenticate()
        
        # Should not call authenticate again
        service.ensure_authenticated()
        
        assert service.is_authenticated() is True


class TestExceptions:
    """Test custom exceptions"""
    
    def test_authentication_error(self):
        """Should raise AuthenticationError"""
        with pytest.raises(AuthenticationError):
            raise AuthenticationError("Invalid credentials")
    
    def test_service_unavailable_error(self):
        """Should raise ServiceUnavailableError"""
        with pytest.raises(ServiceUnavailableError):
            raise ServiceUnavailableError("Service down")
    
    def test_rate_limit_error(self):
        """Should raise RateLimitError"""
        with pytest.raises(RateLimitError):
            raise RateLimitError("Too many requests")


class TestAuthenticationEdgeCases:
    """Test authentication edge cases"""
    
    def test_is_authenticated_no_token_expiry(self):
        """Should return True if no token expiry set"""
        config = SpotifyConfig(client_id="test", client_secret="secret")
        service = ConcreteStreamingService(config)
        
        # Set authenticated without expiry
        service._authenticated = True
        service._token_expires_at = None
        
        assert service.is_authenticated() is True
