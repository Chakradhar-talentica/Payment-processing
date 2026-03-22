"""
Unit tests for security utilities.
"""
import pytest
from datetime import timedelta
from jose import jwt

from app.core.security import (
    verify_password,
    get_password_hash,
    create_access_token,
    decode_access_token
)
from app.core.config import settings


class TestPasswordHashing:
    """Test cases for password hashing functions."""
    
    def test_get_password_hash(self):
        """Test password hashing."""
        password = "testpassword123"
        hashed = get_password_hash(password)
        
        assert hashed != password
        assert len(hashed) > 0
    
    def test_verify_password_correct(self):
        """Test password verification with correct password."""
        password = "testpassword123"
        hashed = get_password_hash(password)
        
        assert verify_password(password, hashed) is True
    
    def test_verify_password_incorrect(self):
        """Test password verification with incorrect password."""
        password = "testpassword123"
        hashed = get_password_hash(password)
        
        assert verify_password("wrongpassword", hashed) is False
    
    def test_different_hashes_same_password(self):
        """Test that same password produces different hashes (due to salt)."""
        password = "testpassword123"
        hash1 = get_password_hash(password)
        hash2 = get_password_hash(password)
        
        # Hashes should be different due to random salt
        assert hash1 != hash2
        # But both should verify correctly
        assert verify_password(password, hash1) is True
        assert verify_password(password, hash2) is True


class TestJWTTokens:
    """Test cases for JWT token functions."""
    
    def test_create_access_token(self):
        """Test access token creation."""
        data = {"sub": "user123", "email": "test@example.com"}
        token = create_access_token(data)
        
        assert token is not None
        assert len(token) > 0
    
    def test_create_access_token_with_expiry(self):
        """Test access token creation with custom expiry."""
        data = {"sub": "user123"}
        expires_delta = timedelta(hours=2)
        token = create_access_token(data, expires_delta)
        
        assert token is not None
        
        # Decode and verify expiry is set
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM]
        )
        assert "exp" in payload
    
    def test_decode_access_token_valid(self):
        """Test decoding a valid token."""
        data = {"sub": "user123", "email": "test@example.com"}
        token = create_access_token(data)
        
        token_data = decode_access_token(token)
        
        assert token_data is not None
        assert token_data.user_id == "user123"
        assert token_data.email == "test@example.com"
    
    def test_decode_access_token_invalid(self):
        """Test decoding an invalid token."""
        token_data = decode_access_token("invalid_token")
        
        assert token_data is None
    
    def test_decode_access_token_expired(self):
        """Test decoding an expired token."""
        data = {"sub": "user123"}
        # Create token that expires immediately
        expires_delta = timedelta(seconds=-1)
        token = create_access_token(data, expires_delta)
        
        token_data = decode_access_token(token)
        
        assert token_data is None
    
    def test_decode_access_token_missing_sub(self):
        """Test decoding a token without 'sub' claim."""
        # Create token manually without 'sub'
        from datetime import datetime
        payload = {"email": "test@example.com", "exp": datetime.utcnow() + timedelta(hours=1)}
        token = jwt.encode(
            payload,
            settings.JWT_SECRET_KEY,
            algorithm=settings.JWT_ALGORITHM
        )
        
        token_data = decode_access_token(token)
        
        assert token_data is None

