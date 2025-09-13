import pytest
import time
from pydantic import ValidationError
from datetime import datetime

from app.models import (
    ConnectRequest, ConnectResponse, VerifyRequest, TokenResponse,
    UserInfo, HealthResponse, ErrorResponse, MetricsResponse,
    SessionValidationRequest, SessionValidationResponse
)

class TestConnectRequest:
    """Test ConnectRequest model validation"""
    
    def test_valid_connect_request(self):
        """Test valid connect request"""
        request = ConnectRequest(
            address="0x742daca8b19c0a5d2e3c9f4c1d9f2e8b3a5c4d6e",
            chain="ethereum"
        )
        assert request.address == "0x742daca8b19c0a5d2e3c9f4c1d9f2e8b3a5c4d6e"
        assert request.chain == "ethereum"
    
    def test_connect_request_default_chain(self):
        """Test connect request with default chain"""
        request = ConnectRequest(
            address="0x742daca8b19c0a5d2e3c9f4c1d9f2e8b3a5c4d6e"
        )
        assert request.chain == "ethereum"
    
    def test_invalid_address_format(self):
        """Test invalid Ethereum address format"""
        with pytest.raises(ValidationError):
            ConnectRequest(address="invalid_address")
    
    def test_short_address(self):
        """Test address too short"""
        with pytest.raises(ValidationError):
            ConnectRequest(address="0x1234")
    
    def test_long_address(self):
        """Test address too long"""
        with pytest.raises(ValidationError):
            ConnectRequest(address="0x" + "1234567890abcdef" * 3)

class TestConnectResponse:
    """Test ConnectResponse model"""
    
    def test_valid_connect_response(self):
        """Test valid connect response"""
        current_time = int(time.time())
        response = ConnectResponse(
            address="0x742daca8b19c0a5d2e3c9f4c1d9f2e8b3a5c4d6e",
            nonce="0xabcdef1234567890",
            message="Sign this message",
            chain="ethereum",
            expires_at=current_time + 300
        )
        assert response.address == "0x742daca8b19c0a5d2e3c9f4c1d9f2e8b3a5c4d6e"
        assert response.nonce == "0xabcdef1234567890"
        assert response.chain == "ethereum"
        assert response.expires_at > current_time

class TestVerifyRequest:
    """Test VerifyRequest model validation"""
    
    def test_valid_verify_request(self):
        """Test valid verify request"""
        request = VerifyRequest(
            address="0x742daca8b19c0a5d2e3c9f4c1d9f2e8b3a5c4d6e",
            signature="0x" + "a" * 130,
            chain="polygon"
        )
        assert request.address == "0x742daca8b19c0a5d2e3c9f4c1d9f2e8b3a5c4d6e"
        assert len(request.signature) == 132
        assert request.chain == "polygon"
    
    def test_invalid_signature_format(self):
        """Test invalid signature format"""
        with pytest.raises(ValidationError):
            VerifyRequest(
                address="0x742daca8b19c0a5d2e3c9f4c1d9f2e8b3a5c4d6e",
                signature="invalid_signature"
            )
    
    def test_short_signature(self):
        """Test signature too short"""
        with pytest.raises(ValidationError):
            VerifyRequest(
                address="0x742daca8b19c0a5d2e3c9f4c1d9f2e8b3a5c4d6e",
                signature="0x1234"
            )

class TestTokenResponse:
    """Test TokenResponse model"""
    
    def test_valid_token_response(self):
        """Test valid token response"""
        current_time = int(time.time())
        response = TokenResponse(
            access_token="eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
            token_type="bearer",
            expires_in=3600,
            address="0x742daca8b19c0a5d2e3c9f4c1d9f2e8b3a5c4d6e",
            chain="ethereum",
            issued_at=current_time
        )
        assert response.token_type == "bearer"
        assert response.expires_in == 3600
        assert response.issued_at == current_time

class TestUserInfo:
    """Test UserInfo model"""
    
    def test_valid_user_info(self):
        """Test valid user info"""
        current_time = int(time.time())
        user_info = UserInfo(
            address="0x742daca8b19c0a5d2e3c9f4c1d9f2e8b3a5c4d6e",
            chain="ethereum",
            issued_at=current_time,
            expires_at=current_time + 3600,
            session_id="session_123"
        )
        assert user_info.address == "0x742daca8b19c0a5d2e3c9f4c1d9f2e8b3a5c4d6e"
        assert user_info.chain == "ethereum"
        assert user_info.session_id == "session_123"
    
    def test_user_info_without_optional_fields(self):
        """Test user info without optional fields"""
        current_time = int(time.time())
        user_info = UserInfo(
            address="0x742daca8b19c0a5d2e3c9f4c1d9f2e8b3a5c4d6e",
            chain="ethereum",
            issued_at=current_time,
            expires_at=current_time + 3600
        )
        assert user_info.session_id is None

class TestHealthResponse:
    """Test HealthResponse model"""
    
    def test_valid_health_response(self):
        """Test valid health response"""
        current_time = time.time()
        response = HealthResponse(
            status="healthy",
            version="1.0.0",
            timestamp=int(current_time),
            uptime=current_time - 100,
            chain_support=["ethereum", "polygon"]
        )
        assert response.status == "healthy"
        assert response.version == "1.0.0"
        assert len(response.chain_support) == 2

class TestErrorResponse:
    """Test ErrorResponse model"""
    
    def test_valid_error_response(self):
        """Test valid error response"""
        current_time = int(time.time())
        response = ErrorResponse(
            error="VALIDATION_ERROR",
            message="Invalid input data",
            details={"field": "address", "issue": "invalid format"},
            timestamp=current_time
        )
        assert response.error == "VALIDATION_ERROR"
        assert response.message == "Invalid input data"
        assert response.details["field"] == "address"
        assert response.timestamp == current_time
    
    def test_error_response_without_details(self):
        """Test error response without details"""
        response = ErrorResponse(
            error="GENERAL_ERROR",
            message="Something went wrong"
        )
        assert response.details is None
        assert isinstance(response.timestamp, int)

class TestMetricsResponse:
    """Test MetricsResponse model"""
    
    def test_valid_metrics_response(self):
        """Test valid metrics response"""
        response = MetricsResponse(
            total_connections=1000,
            active_sessions=50,
            failed_authentications=25,
            supported_chains=["ethereum", "polygon", "bsc"],
            uptime_seconds=3600.5
        )
        assert response.total_connections == 1000
        assert response.active_sessions == 50
        assert response.failed_authentications == 25
        assert len(response.supported_chains) == 3
        assert response.uptime_seconds == 3600.5

class TestSessionValidation:
    """Test Session validation models"""
    
    def test_valid_session_validation_request(self):
        """Test valid session validation request"""
        request = SessionValidationRequest(
            token="eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
        )
        assert request.token.startswith("eyJ")
    
    def test_valid_session_validation_response_true(self):
        """Test valid session validation response (valid token)"""
        current_time = int(time.time())
        response = SessionValidationResponse(
            valid=True,
            address="0x742daca8b19c0a5d2e3c9f4c1d9f2e8b3a5c4d6e",
            chain="ethereum",
            expires_at=current_time + 3600,
            remaining_seconds=3600
        )
        assert response.valid is True
        assert response.address == "0x742daca8b19c0a5d2e3c9f4c1d9f2e8b3a5c4d6e"
        assert response.remaining_seconds == 3600
    
    def test_valid_session_validation_response_false(self):
        """Test valid session validation response (invalid token)"""
        response = SessionValidationResponse(
            valid=False,
            address=None,
            chain=None,
            expires_at=None,
            remaining_seconds=None
        )
        assert response.valid is False
        assert response.address is None
        assert response.chain is None

class TestModelSerializeation:
    """Test model serialization/deserialization"""
    
    def test_connect_request_json(self):
        """Test ConnectRequest JSON serialization"""
        request = ConnectRequest(
            address="0x742daca8b19c0a5d2e3c9f4c1d9f2e8b3a5c4d6e",
            chain="ethereum"
        )
        json_data = request.model_dump()
        assert json_data["address"] == "0x742daca8b19c0a5d2e3c9f4c1d9f2e8b3a5c4d6e"
        assert json_data["chain"] == "ethereum"
        
        # Test round-trip
        request2 = ConnectRequest(**json_data)
        assert request.address == request2.address
        assert request.chain == request2.chain
    
    def test_token_response_json(self):
        """Test TokenResponse JSON serialization"""
        current_time = int(time.time())
        response = TokenResponse(
            access_token="test_token",
            token_type="bearer",
            expires_in=3600,
            address="0x742daca8b19c0a5d2e3c9f4c1d9f2e8b3a5c4d6e",
            chain="ethereum",
            issued_at=current_time
        )
        json_data = response.model_dump()
        
        # Test round-trip
        response2 = TokenResponse(**json_data)
        assert response.access_token == response2.access_token
        assert response.expires_in == response2.expires_in

class TestFieldValidation:
    """Test specific field validation rules"""
    
    def test_address_normalization(self):
        """Test address case normalization"""
        # Uppercase address should be accepted
        request = ConnectRequest(
            address="0X742DACA8B19C0A5D2E3C9F4C1D9F2E8B3A5C4D6E"
        )
        # Should normalize to lowercase (depending on implementation)
        assert len(request.address) == 42
        assert request.address.startswith("0x")
    
    def test_chain_case_handling(self):
        """Test chain name case handling"""
        request = ConnectRequest(
            address="0x742daca8b19c0a5d2e3c9f4c1d9f2e8b3a5c4d6e",
            chain="ETHEREUM"
        )
        # Should handle case properly (depending on implementation)
        assert request.chain.lower() == "ethereum"
    
    def test_signature_hex_validation(self):
        """Test signature hex string validation"""
        # Valid hex signature
        request = VerifyRequest(
            address="0x742daca8b19c0a5d2e3c9f4c1d9f2e8b3a5c4d6e",
            signature="0x" + "abcdef1234567890" * 8 + "ab"  # 130 hex chars + 0x
        )
        assert len(request.signature) == 132
        
        # Invalid hex characters should fail
        with pytest.raises(ValidationError):
            VerifyRequest(
                address="0x742daca8b19c0a5d2e3c9f4c1d9f2e8b3a5c4d6e",
                signature="0x" + "xyz" * 43 + "z"
            )

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
