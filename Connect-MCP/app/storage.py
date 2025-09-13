from typing import Dict, Optional, Set
import time
import redis
import json
import uuid
from app.config import settings
from app.logging_config import logger

class NonceStore:
    """Abstract base class for nonce storage"""
    
    def store_nonce(self, address: str, nonce: str, chain: str = "ethereum") -> None:
        raise NotImplementedError
    
    def get_nonce(self, address: str, chain: str = "ethereum") -> Optional[str]:
        raise NotImplementedError
    
    def remove_nonce(self, address: str, chain: str = "ethereum") -> None:
        raise NotImplementedError
    
    def cleanup_expired(self) -> int:
        raise NotImplementedError

class MemoryNonceStore(NonceStore):
    """In-memory nonce store for development"""
    
    def __init__(self):
        self._store: Dict[str, Dict[str, any]] = {}
        logger.info("Using in-memory nonce store")
    
    def _get_key(self, address: str, chain: str) -> str:
        return f"{address.lower()}:{chain}"
    
    def store_nonce(self, address: str, nonce: str, chain: str = "ethereum") -> None:
        key = self._get_key(address, chain)
        expires_at = time.time() + (settings.nonce_expiration_minutes * 60)
        
        self._store[key] = {
            "nonce": nonce,
            "expires_at": expires_at,
            "attempts": 0
        }
        logger.debug(f"Stored nonce for address: {address} on {chain}")
    
    def get_nonce(self, address: str, chain: str = "ethereum") -> Optional[str]:
        key = self._get_key(address, chain)
        entry = self._store.get(key)
        
        if not entry:
            logger.debug(f"No nonce found for address: {address} on {chain}")
            return None
            
        if entry["expires_at"] < time.time():
            logger.debug(f"Nonce expired for address: {address} on {chain}")
            self._store.pop(key, None)
            return None
        
        logger.debug(f"Retrieved nonce for address: {address} on {chain}")
        return entry["nonce"]
    
    def remove_nonce(self, address: str, chain: str = "ethereum") -> None:
        key = self._get_key(address, chain)
        entry = self._store.pop(key, None)
        if entry:
            logger.debug(f"Removed nonce for address: {address} on {chain}")
        else:
            logger.warning(f"Attempted to remove non-existent nonce for address: {address} on {chain}")
    
    def cleanup_expired(self) -> int:
        """Remove expired nonces and return count of removed entries"""
        current_time = time.time()
        expired_keys = [
            key for key, entry in self._store.items()
            if entry["expires_at"] < current_time
        ]
        
        for key in expired_keys:
            self._store.pop(key, None)
        
        if expired_keys:
            logger.debug(f"Cleaned up {len(expired_keys)} expired nonces")
        
        return len(expired_keys)

class RedisNonceStore(NonceStore):
    """Redis-based nonce store for production"""
    
    def __init__(self, redis_url: str):
        try:
            self.redis_client = redis.from_url(redis_url, decode_responses=True)
            # Test connection
            self.redis_client.ping()
            logger.info(f"Connected to Redis at: {redis_url}")
        except Exception as e:
            logger.error(f"Failed to connect to Redis: {e}")
            raise
    
    def _get_key(self, address: str, chain: str) -> str:
        return f"nonce:{address.lower()}:{chain}"
    
    def store_nonce(self, address: str, nonce: str, chain: str = "ethereum") -> None:
        key = self._get_key(address, chain)
        expiry_seconds = settings.nonce_expiration_minutes * 60
        
        nonce_data = {
            "nonce": nonce,
            "attempts": 0,
            "created_at": int(time.time())
        }
        
        self.redis_client.setex(key, expiry_seconds, json.dumps(nonce_data))
        logger.debug(f"Stored nonce in Redis for address: {address} on {chain}")
    
    def get_nonce(self, address: str, chain: str = "ethereum") -> Optional[str]:
        key = self._get_key(address, chain)
        data = self.redis_client.get(key)
        
        if not data:
            logger.debug(f"No nonce found in Redis for address: {address} on {chain}")
            return None
        
        try:
            nonce_data = json.loads(data)
            logger.debug(f"Retrieved nonce from Redis for address: {address} on {chain}")
            return nonce_data["nonce"]
        except (json.JSONDecodeError, KeyError) as e:
            logger.error(f"Failed to parse nonce data from Redis: {e}")
            return None
    
    def remove_nonce(self, address: str, chain: str = "ethereum") -> None:
        key = self._get_key(address, chain)
        result = self.redis_client.delete(key)
        if result:
            logger.debug(f"Removed nonce from Redis for address: {address} on {chain}")
        else:
            logger.warning(f"Attempted to remove non-existent nonce from Redis for address: {address} on {chain}")
    
    def cleanup_expired(self) -> int:
        """Redis handles expiration automatically, return 0"""
        return 0

class SessionStore:
    """Manage active sessions"""
    
    def __init__(self):
        self._sessions: Dict[str, Dict] = {}
        if settings.use_redis:
            try:
                self.redis_client = redis.from_url(settings.redis_url, decode_responses=True)
                self.redis_client.ping()
                logger.info("Session store using Redis")
            except:
                self.redis_client = None
                logger.warning("Session store falling back to memory")
        else:
            self.redis_client = None
    
    def create_session(self, address: str, chain: str) -> str:
        """Create new session and return session ID"""
        session_id = str(uuid.uuid4())
        session_data = {
            "address": address,
            "chain": chain,
            "created_at": int(time.time()),
            "last_activity": int(time.time())
        }
        
        if self.redis_client:
            key = f"session:{session_id}"
            self.redis_client.setex(
                key, 
                settings.jwt_expiration_hours * 3600,
                json.dumps(session_data)
            )
        else:
            self._sessions[session_id] = session_data
        
        logger.debug(f"Created session {session_id} for {address} on {chain}")
        return session_id
    
    def get_session(self, session_id: str) -> Optional[Dict]:
        """Get session data"""
        if self.redis_client:
            key = f"session:{session_id}"
            data = self.redis_client.get(key)
            if data:
                return json.loads(data)
        else:
            return self._sessions.get(session_id)
        
        return None
    
    def update_activity(self, session_id: str) -> None:
        """Update last activity timestamp"""
        session_data = self.get_session(session_id)
        if session_data:
            session_data["last_activity"] = int(time.time())
            
            if self.redis_client:
                key = f"session:{session_id}"
                self.redis_client.setex(
                    key,
                    settings.jwt_expiration_hours * 3600,
                    json.dumps(session_data)
                )
            else:
                self._sessions[session_id] = session_data
    
    def remove_session(self, session_id: str) -> None:
        """Remove session"""
        if self.redis_client:
            key = f"session:{session_id}"
            self.redis_client.delete(key)
        else:
            self._sessions.pop(session_id, None)
        
        logger.debug(f"Removed session {session_id}")
    
    def get_active_sessions_count(self) -> int:
        """Get count of active sessions"""
        if self.redis_client:
            pattern = "session:*"
            keys = self.redis_client.keys(pattern)
            return len(keys)
        else:
            return len(self._sessions)

# Factory function to create appropriate nonce store
def create_nonce_store() -> NonceStore:
    if settings.use_redis:
        try:
            return RedisNonceStore(settings.redis_url)
        except Exception as e:
            logger.warning(f"Failed to create Redis store, falling back to memory: {e}")
            return MemoryNonceStore()
    else:
        return MemoryNonceStore()

# Global storage instances
nonce_store = create_nonce_store()
session_store = SessionStore()
