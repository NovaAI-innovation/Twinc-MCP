# Connect-MCP API Integration Guide

## Overview

Connect-MCP provides Web3 wallet authentication and session management for the Twin-MCP ecosystem. This guide covers integration patterns for both client applications and other MCP services.

## Quick Start

### 1. Client-Side Integration (React/JavaScript)

```javascript
class ConnectMCPClient {
    constructor(baseUrl = 'http://localhost:8000') {
        this.baseUrl = baseUrl;
        this.token = localStorage.getItem('connect_mcp_token');
    }

    async connect(address, chain = 'ethereum') {
        const response = await fetch(`${this.baseUrl}/connect`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ address, chain })
        });
        return response.json();
    }

    async verify(address, signature, chain = 'ethereum') {
        const response = await fetch(`${this.baseUrl}/verify`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ address, signature, chain })
        });
        const data = await response.json();
        if (data.access_token) {
            this.token = data.access_token;
            localStorage.setItem('connect_mcp_token', this.token);
        }
        return data;
    }

    async getCurrentUser() {
        if (!this.token) throw new Error('No token available');
        
        const response = await fetch(`${this.baseUrl}/me`, {
            headers: { 'Authorization': `Bearer ${this.token}` }
        });
        return response.json();
    }

    async logout() {
        if (!this.token) return;
        
        await fetch(`${this.baseUrl}/logout`, {
            method: 'POST',
            headers: { 'Authorization': `Bearer ${this.token}` }
        });
        
        this.token = null;
        localStorage.removeItem('connect_mcp_token');
    }
}

// Usage with MetaMask
async function authenticateWithMetaMask() {
    if (!window.ethereum) {
        throw new Error('MetaMask not found');
    }

    const client = new ConnectMCPClient();
    
    // Request account access
    const accounts = await window.ethereum.request({ 
        method: 'eth_requestAccounts' 
    });
    const address = accounts[0];

    // Get nonce to sign
    const { nonce, message } = await client.connect(address, 'ethereum');

    // Sign message with MetaMask
    const signature = await window.ethereum.request({
        method: 'personal_sign',
        params: [message, address]
    });

    // Verify signature and get token
    const authResult = await client.verify(address, signature, 'ethereum');
    
    return authResult;
}
```

### 2. Python Client Integration

```python
import requests
from web3 import Web3
from eth_account import Account
from eth_account.messages import encode_defunct

class ConnectMCPClient:
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url
        self.token = None
        self.session = requests.Session()
    
    def connect(self, address, chain="ethereum"):
        response = self.session.post(f"{self.base_url}/connect", json={
            "address": address,
            "chain": chain
        })
        response.raise_for_status()
        return response.json()
    
    def verify(self, address, signature, chain="ethereum"):
        response = self.session.post(f"{self.base_url}/verify", json={
            "address": address,
            "signature": signature,
            "chain": chain
        })
        response.raise_for_status()
        data = response.json()
        
        if "access_token" in data:
            self.token = data["access_token"]
            self.session.headers.update({
                "Authorization": f"Bearer {self.token}"
            })
        
        return data
```

## MCP Service Integration

### Token Validation for Other MCPs

```python
import requests
import jwt
from fastapi import HTTPException, Depends
from fastapi.security import HTTPBearer

class ConnectMCPValidator:
    def __init__(self, connect_mcp_url="http://connect-mcp:8000"):
        self.connect_mcp_url = connect_mcp_url
    
    def validate_token(self, token):
        try:
            response = requests.post(f"{self.connect_mcp_url}/validate", 
                json={"token": token}, timeout=5)
            return response.json()
        except:
            return {"valid": False}

security = HTTPBearer()
validator = ConnectMCPValidator()

def require_auth(credentials = Depends(security)):
    token = credentials.credentials
    validation = validator.validate_token(token)
    
    if not validation["valid"]:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    return validation

# Usage in other MCPs
@app.get("/protected-endpoint")
def protected_endpoint(user = Depends(require_auth)):
    return {"address": user["address"], "chain": user["chain"]}
```

## React Integration Example

```typescript
import { useState, useEffect } from 'react';

export const useConnectMCP = () => {
    const [auth, setAuth] = useState({
        isAuthenticated: false,
        address: null,
        chain: null,
        loading: true,
        error: null
    });
    
    const client = new ConnectMCPClient();
    
    const connectWallet = async () => {
        try {
            setAuth(prev => ({ ...prev, loading: true }));
            
            const accounts = await window.ethereum.request({
                method: 'eth_requestAccounts'
            });
            
            const address = accounts[0];
            const { message } = await client.connect(address);
            
            const signature = await window.ethereum.request({
                method: 'personal_sign',
                params: [message, address]
            });
            
            const result = await client.verify(address, signature);
            
            setAuth({
                isAuthenticated: true,
                address: result.address,
                chain: result.chain,
                loading: false,
                error: null
            });
        } catch (error) {
            setAuth(prev => ({
                ...prev,
                loading: false,
                error: error.message
            }));
        }
    };
    
    const disconnect = async () => {
        await client.logout();
        setAuth({
            isAuthenticated: false,
            address: null,
            chain: null,
            loading: false,
            error: null
        });
    };
    
    return { ...auth, connectWallet, disconnect };
};
```

## Error Handling

```javascript
// Handle common errors
class ConnectMCPError extends Error {
    constructor(message, code, details = {}) {
        super(message);
        this.code = code;
        this.details = details;
    }
}

// Enhanced client with error handling
class EnhancedConnectMCPClient extends ConnectMCPClient {
    async handleResponse(response) {
        const data = await response.json();
        
        if (!response.ok) {
            throw new ConnectMCPError(
                data.message || 'Request failed',
                data.error || 'UNKNOWN_ERROR',
                data.details || {}
            );
        }
        
        return data;
    }
    
    async connect(address, chain = 'ethereum') {
        try {
            const response = await fetch(`${this.baseUrl}/connect`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ address, chain })
            });
            return await this.handleResponse(response);
        } catch (error) {
            if (error instanceof ConnectMCPError) throw error;
            throw new ConnectMCPError('Connection failed', 'NETWORK_ERROR');
        }
    }
}
```

## Multi-Chain Support

```javascript
const CHAIN_CONFIG = {
    ethereum: { chainId: 1, name: 'Ethereum' },
    polygon: { chainId: 137, name: 'Polygon' },
    bsc: { chainId: 56, name: 'BSC' }
};

async function switchChain(chainKey) {
    const config = CHAIN_CONFIG[chainKey];
    
    try {
        await window.ethereum.request({
            method: 'wallet_switchEthereumChain',
            params: [{ chainId: `0x${config.chainId.toString(16)}` }]
        });
        return true;
    } catch (error) {
        if (error.code === 4902) {
            // Chain not added, add it
            await window.ethereum.request({
                method: 'wallet_addEthereumChain',
                params: [/* chain config */]
            });
            return true;
        }
        return false;
    }
}
```

## Testing Integration

```javascript
// Mock Connect-MCP for testing
class MockConnectMCPClient {
    constructor() {
        this.token = null;
        this.mockUser = {
            address: '0x742daca8b19c0a5d2e3c9f4c1d9f2e8b3a5c4d6e',
            chain: 'ethereum'
        };
    }
    
    async connect(address, chain) {
        return {
            address: address.toLowerCase(),
            nonce: 'mock_nonce',
            message: 'Mock message to sign',
            chain
        };
    }
    
    async verify(address, signature, chain) {
        this.token = 'mock_jwt_token';
        return {
            access_token: this.token,
            token_type: 'bearer',
            address: address.toLowerCase(),
            chain
        };
    }
    
    async getCurrentUser() {
        if (!this.token) throw new Error('Not authenticated');
        return this.mockUser;
    }
}

// Use in tests
const mockClient = new MockConnectMCPClient();
```

## Performance Optimization

```javascript
// Token refresh strategy
class OptimizedConnectMCPClient extends ConnectMCPClient {
    constructor(baseUrl) {
        super(baseUrl);
        this.refreshPromise = null;
    }
    
    async ensureValidToken() {
        const payload = this.parseJWT(this.token);
        const expiresIn = payload.exp - Date.now() / 1000;
        
        // Refresh if expires in less than 5 minutes
        if (expiresIn < 300) {
            if (!this.refreshPromise) {
                this.refreshPromise = this.refresh().finally(() => {
                    this.refreshPromise = null;
                });
            }
            await this.refreshPromise;
        }
    }
    
    async refresh() {
        const response = await fetch(`${this.baseUrl}/refresh`, {
            method: 'POST',
            headers: { 'Authorization': `Bearer ${this.token}` }
        });
        const data = await response.json();
        
        this.token = data.access_token;
        localStorage.setItem('connect_mcp_token', this.token);
        
        return data;
    }
    
    parseJWT(token) {
        const base64Url = token.split('.')[1];
        const base64 = base64Url.replace(/-/g, '+').replace(/_/g, '/');
        return JSON.parse(atob(base64));
    }
}
```

## Rate Limiting Handling

```javascript
// Exponential backoff for rate limits
class RateLimitedClient extends ConnectMCPClient {
    async makeRequest(url, options, retries = 3) {
        try {
            const response = await fetch(url, options);
            
            if (response.status === 429) {
                const retryAfter = parseInt(response.headers.get('Retry-After') || '1');
                
                if (retries > 0) {
                    await this.delay(retryAfter * 1000);
                    return this.makeRequest(url, options, retries - 1);
                }
            }
            
            return response;
        } catch (error) {
            if (retries > 0) {
                await this.delay(1000 * (4 - retries)); // Exponential backoff
                return this.makeRequest(url, options, retries - 1);
            }
            throw error;
        }
    }
    
    delay(ms) {
        return new Promise(resolve => setTimeout(resolve, ms));
    }
}
```

This integration guide provides comprehensive examples for connecting to Connect-MCP from various environments and use cases, including error handling, performance optimization, and testing strategies.
