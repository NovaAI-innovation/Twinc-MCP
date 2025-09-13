import pytest
from app.storage import MemoryNonceStore, SessionStore
import time

class TestMemoryNonceStore:
    """Test in-memory nonce storage"""
    
    def setup_method(self):
        self.store = MemoryNonceStore()
    
    def test_store_and_get_nonce(self):
        """Test storing and retrieving nonce"""
        address = "0x742dACA8b19c0a5D2E3c9F4C1d9F2e8b3A5C4D6E"
        nonce = "test_nonce_123"
        chain = "ethereum"
        
        self.store.store_nonce(address, nonce, chain)
        retrieved = self.store.get_nonce(address, chain)
        
        assert retrieved == nonce
    
    def test_get_nonexistent_nonce(self):
        """Test getting nonce that doesn't exist"""
        result = self.store.get_nonce("0x123", "ethereum")
        assert result is None
    
    def test_remove_nonce(self):
        """Test removing nonce"""
        address = "0x742dACA8b19c0a5D2E3c9F4C1d9F2e8b3A5C4D6E"
        nonce = "test_nonce_456"
        
        self.store.store_nonce(address, nonce)
        assert self.store.get_nonce(address) == nonce
        
        self.store.remove_nonce(address)
        assert self.store.get_nonce(address) is None
    
    def test_chain_isolation(self):
        """Test that different chains store nonces separately"""
        address = "0x742dACA8b19c0a5D2E3c9F4C1d9F2e8b3A5C4D6E"
        nonce1 = "ethereum_nonce"
        nonce2 = "polygon_nonce"
        
        self.store.store_nonce(address, nonce1, "ethereum")
        self.store.store_nonce(address, nonce2, "polygon")
        
        assert self.store.get_nonce(address, "ethereum") == nonce1
        assert self.store.get_nonce(address, "polygon") == nonce2
    
    def test_cleanup_expired(self):
        """Test cleanup of expired nonces"""
        # This test would require modifying expiration times
        # For now, just test that cleanup doesn't crash
        cleaned = self.store.cleanup_expired()
        assert isinstance(cleaned, int)
        assert cleaned >= 0

class TestSessionStore:
    """Test session storage"""
    
    def setup_method(self):
        self.store = SessionStore()
    
    def test_create_and_get_session(self):
        """Test creating and retrieving session"""
        address = "0x742dACA8b19c0a5D2E3c9F4C1d9F2e8b3A5C4D6E"
        chain = "ethereum"
        
        session_id = self.store.create_session(address, chain)
        session_data = self.store.get_session(session_id)
        
        assert session_data is not None
        assert session_data["address"] == address
        assert session_data["chain"] == chain
        assert "created_at" in session_data
        assert "last_activity" in session_data
    
    def test_get_nonexistent_session(self):
        """Test getting session that doesn't exist"""
        result = self.store.get_session("nonexistent_id")
        assert result is None
    
    def test_update_activity(self):
        """Test updating session activity"""
        address = "0x742dACA8b19c0a5D2E3c9F4C1d9F2e8b3A5C4D6E"
        chain = "ethereum"
        
        session_id = self.store.create_session(address, chain)
        original_data = self.store.get_session(session_id)
        original_activity = original_data["last_activity"]
        
        # Wait a bit and update
        time.sleep(0.1)
        self.store.update_activity(session_id)
        
        updated_data = self.store.get_session(session_id)
        assert updated_data["last_activity"] >= original_activity
    
    def test_remove_session(self):
        """Test removing session"""
        address = "0x742dACA8b19c0a5D2E3c9F4C1d9F2e8b3A5C4D6E"
        chain = "ethereum"
        
        session_id = self.store.create_session(address, chain)
        assert self.store.get_session(session_id) is not None
        
        self.store.remove_session(session_id)
        assert self.store.get_session(session_id) is None
    
    def test_get_active_sessions_count(self):
        """Test getting count of active sessions"""
        initial_count = self.store.get_active_sessions_count()
        
        # Create a session
        session_id = self.store.create_session("0x123", "ethereum")
        new_count = self.store.get_active_sessions_count()
        
        assert new_count == initial_count + 1
        
        # Remove session
        self.store.remove_session(session_id)
        final_count = self.store.get_active_sessions_count()
        
        assert final_count == initial_count

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
