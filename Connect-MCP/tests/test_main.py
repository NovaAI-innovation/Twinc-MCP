import pytest
import json
import time
from fastapi.testclient import TestClient
from web3 import Web3
from eth_account import Account
from eth_account.messages import encode_defunct

from app.main import app
from app.config import settings

client = TestClient(app)

# Test account for signature testing
test_account = Account.create()
test_address = test_account.address
test_private_key = test_account.key

class TestHealthEndpoints:
    """Test health and status endpoints"""
    
    def test_health_check(self):
        """Test basic health check"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["version"] == settings.version
        assert "uptime" in data
        assert "chain_support" in data
    
    def test_service_status(self):
        """Test detailed service status"""
        response = client.get("/status")
        assert response.status_code == 200
        data = response.json()
        assert data["service"] == settings.project_name
        assert data["status"] == "operational"
        assert "config" in data
        assert "metrics" in data

class TestAuthentication:
    """Test authentication flow"""
    
    def test_connect_wallet_success(self):
        """Test successful wallet connection"""
        response = client.post("/connect", json={
            "address": test_address,
            "chain": "ethereum"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["address"] == test_address.lower()
        assert data["chain"] == "ethereum"
        assert "nonce" in data
        assert "message" in data
        assert "expires_at" in data
    
    def test_connect_invalid_address(self):
        """Test connection with invalid address"""
        response = client.post("/connect", json={
            "address": "invalid_address"
        })
        assert response.status_code == 422
    
    def test_connect_unsupported_chain(self):
        """Test connection with unsupported chain"""
        response = client.post("/connect", json={
            "address": test_address,
            "chain": "unsupported_chain"
        })
        assert response.status_code == 400
    
    def test_verify_signature_success(self):
        """Test successful signature verification"""
        # First get nonce
        connect_response = client.post("/connect", json={
            "address": test_address,
            "chain": "ethereum"
        })
        connect_data = connect_response.json()
        message = connect_data["message"]
        
        # Sign message
        message_hash = encode_defunct(text=message)
        signed_message = test_account.sign_message(message_hash)
        signature = signed_message.signature.hex()
        
        # Verify signature
        verify_response = client.post("/verify", json={
            "address": test_address,
            "signature": signature,
            "chain": "ethereum"
        })
        assert verify_response.status_code == 200
        verify_data = verify_response.json()
        assert verify_data["token_type"] == "bearer"
        assert "access_token" in verify_data
        assert verify_data["address"] == test_address.lower()
    
    def test_verify_without_nonce(self):
        """Test verification without prior nonce generation"""
        fake_signature = "0x" + "0" * 130
        response = client.post("/verify", json={
            "address": test_address,
            "signature": fake_signature
        })
        assert response.status_code == 400
        data = response.json()
        assert data["error"] == "NONCE_ERROR"
    
    def test_verify_invalid_signature(self):
        """Test verification with invalid signature"""
        # Get nonce first
        client.post("/connect", json={"address": test_address})
        
        # Send invalid signature
        fake_signature = "0x" + "1" * 130
        response = client.post("/verify", json={
            "address": test_address,
            "signature": fake_signature
        })
        assert response.status_code == 400

class TestAuthenticatedEndpoints:
    """Test endpoints requiring authentication"""
    
    def get_auth_token(self) -> str:
        """Helper to get authentication token"""
        # Connect
        connect_response = client.post("/connect", json={
            "address": test_address,
            "chain": "ethereum"
        })
        message = connect_response.json()["message"]
        
        # Sign
        message_hash = encode_defunct(text=message)
        signed_message = test_account.sign_message(message_hash)
        signature = signed_message.signature.hex()
        
        # Verify
        verify_response = client.post("/verify", json={
            "address": test_address,
            "signature": signature,
            "chain": "ethereum"
        })
        return verify_response.json()["access_token"]
    
    def test_get_user_info(self):
        """Test getting authenticated user info"""
        token = self.get_auth_token()
        
        response = client.get("/me", headers={
            "Authorization": f"Bearer {token}"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["address"] == test_address.lower()
        assert data["chain"] == "ethereum"
    
    def test_refresh_token(self):
        """Test token refresh"""
        token = self.get_auth_token()
        
        response = client.post("/refresh", headers={
            "Authorization": f"Bearer {token}"
        })
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
    
    def test_logout(self):
        """Test user logout"""
        token = self.get_auth_token()
        
        response = client.post("/logout", headers={
            "Authorization": f"Bearer {token}"
        })
        assert response.status_code == 200
        data = response.json()
        assert "Successfully logged out" in data["message"]
    
    def test_unauthorized_access(self):
        """Test access without token"""
        response = client.get("/me")
        assert response.status_code == 403
    
    def test_invalid_token(self):
        """Test access with invalid token"""
        response = client.get("/me", headers={
            "Authorization": "Bearer invalid_token"
        })
        assert response.status_code == 401

class TestValidation:
    """Test token validation endpoint"""
    
    def test_validate_valid_token(self):
        """Test validation of valid token"""
        # Get token
        connect_response = client.post("/connect", json={
            "address": test_address,
            "chain": "ethereum"
        })
        message = connect_response.json()["message"]
        
        message_hash = encode_defunct(text=message)
        signed_message = test_account.sign_message(message_hash)
        signature = signed_message.signature.hex()
        
        verify_response = client.post("/verify", json={
            "address": test_address,
            "signature": signature,
            "chain": "ethereum"
        })
        token = verify_response.json()["access_token"]
        
        # Validate token
        validate_response = client.post("/validate", json={
            "token": token
        })
        assert validate_response.status_code == 200
        data = validate_response.json()
        assert data["valid"] is True
        assert data["address"] == test_address.lower()
        assert data["chain"] == "ethereum"
    
    def test_validate_invalid_token(self):
        """Test validation of invalid token"""
        response = client.post("/validate", json={
            "token": "invalid_token"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["valid"] is False

class TestMetrics:
    """Test metrics endpoint"""
    
    def test_get_metrics(self):
        """Test metrics endpoint"""
        response = client.get("/metrics")
        assert response.status_code == 200
        data = response.json()
        assert "total_connections" in data
        assert "active_sessions" in data
        assert "failed_authentications" in data
        assert "supported_chains" in data
        assert "uptime_seconds" in data

class TestRateLimiting:
    """Test rate limiting (if enabled)"""
    
    def test_rate_limit_health_endpoint(self):
        """Test rate limiting on health endpoint"""
        # This test would need to be adjusted based on actual rate limits
        # and might be slow to run
        responses = []
        for i in range(65):  # Exceed the 60/minute limit
            response = client.get("/")
            responses.append(response.status_code)
        
        # Should have some 429 responses if rate limiting is working
        # Note: This test might be flaky depending on timing
        assert any(code == 429 for code in responses[-5:])

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
