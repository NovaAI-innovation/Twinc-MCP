# Connect-MCP API Documentation

## Overview
Connect-MCP is a microservice responsible for Web3 wallet authentication and session management. It provides secure endpoints for wallet connection, signature verification, and JWT token issuance.

## Base URL
```
http://localhost:8000
```

## Authentication
Most endpoints require a Bearer token in the Authorization header:
```
Authorization: Bearer <your_jwt_token>
```

## Endpoints

### Health Check

#### `GET /`
Health check endpoint to verify service availability.

**Response:**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": 1694598000,
  "uptime": 3600.5
}
```

#### `GET /status`
Detailed service status information.

**Response:**
```json
{
  "service": "Connect-MCP",
  "version": "1.0.0",
  "status": "operational",
  "timestamp": 1694598000,
  "uptime_seconds": 3600.5,
  "config": {
    "jwt_expiration_hours": 24,
    "using_redis": false,
    "cors_enabled": true,
    "log_level": "INFO"
  }
}
```

### Authentication Flow

#### `POST /connect`
Initiate wallet connection by generating a nonce for signature.

**Request Body:**
```json
{
  "address": "0x742dACA8b19c0a5D2E3c9F4C1d9F2e8b3A5C4D6E"
}
```

**Response:**
```json
{
  "address": "0x742dACA8b19c0a5D2E3c9F4C1d9F2e8b3A5C4D6E",
  "nonce": "0x1234567890abcdef...",
  "message": "Connect-MCP Authentication\n\nPlease sign this message to prove you own this wallet address.\n\nAddress: 0x742dACA8b19c0a5D2E3c9F4C1d9F2e8b3A5C4D6E\nNonce: 0x1234567890abcdef...\nTimestamp: 2024-09-13 10:30:00 UTC\n\nThis request will not trigger a blockchain transaction or cost any gas fees."
}
```

#### `POST /verify`
Verify wallet signature and receive JWT token.

**Request Body:**
```json
{
  "address": "0x742dACA8b19c0a5D2E3c9F4C1d9F2e8b3A5C4D6E",
  "signature": "0x1234567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef1c"
}
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 86400,
  "address": "0x742dACA8b19c0a5D2E3c9F4C1d9F2e8b3A5C4D6E"
}
```

### User Management

#### `GET /me`
Get current authenticated user information.

**Headers:**
```
Authorization: Bearer <jwt_token>
```

**Response:**
```json
{
  "address": "0x742dACA8b19c0a5D2E3c9F4C1d9F2e8b3A5C4D6E",
  "issued_at": 1694594400,
  "expires_at": 1694680800
}
```

#### `POST /refresh`
Refresh JWT token before expiration.

**Headers:**
```
Authorization: Bearer <jwt_token>
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 86400,
  "address": "0x742dACA8b19c0a5D2E3c9F4C1d9F2e8b3A5C4D6E"
}
```

#### `POST /logout`
Logout current user session.

**Headers:**
```
Authorization: Bearer <jwt_token>
```

**Response:**
```json
{
  "message": "Successfully logged out",
  "address": "0x742dACA8b19c0a5D2E3c9F4C1d9F2e8b3A5C4D6E"
}
```

## Error Responses

All error responses follow this format:

```json
{
  "error": "ERROR_TYPE",
  "message": "Human-readable error message",
  "details": {
    "additional": "error details"
  }
}
```

### Error Types
- `VALIDATION_ERROR` (422): Request validation failed
- `WALLET_CONNECTION_ERROR` (400): Wallet connection issues
- `SIGNATURE_VERIFICATION_ERROR` (400): Signature verification failed
- `NONCE_ERROR` (400): Nonce-related errors
- `TOKEN_ERROR` (401): JWT token issues
- `HTTP_ERROR`: General HTTP errors
- `INTERNAL_ERROR` (500): Unexpected server errors

## Client Integration Examples

### JavaScript/Web3 Integration

```javascript
// 1. Connect wallet
const connectResponse = await fetch('/connect', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ address: userAddress })
});
const { nonce, message } = await connectResponse.json();

// 2. Sign message with wallet
const signature = await window.ethereum.request({
  method: 'personal_sign',
  params: [message, userAddress]
});

// 3. Verify signature and get token
const verifyResponse = await fetch('/verify', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ address: userAddress, signature })
});
const { access_token } = await verifyResponse.json();

// 4. Use token for authenticated requests
const userInfo = await fetch('/me', {
  headers: { 'Authorization': `Bearer ${access_token}` }
});
```

### Python Integration

```python
import requests
from web3 import Web3
from eth_account import Account

# Setup
w3 = Web3()
private_key = "your_private_key"
account = Account.from_key(private_key)
address = account.address

# 1. Connect
connect_response = requests.post('/connect', json={'address': address})
nonce = connect_response.json()['nonce']
message = connect_response.json()['message']

# 2. Sign message
signed_message = account.sign_message(encode_defunct(text=message))
signature = signed_message.signature.hex()

# 3. Verify and get token
verify_response = requests.post('/verify', json={
    'address': address,
    'signature': signature
})
token = verify_response.json()['access_token']

# 4. Use token
headers = {'Authorization': f'Bearer {token}'}
user_info = requests.get('/me', headers=headers)
```

## Security Considerations

1. **Private Keys**: Never send private keys to the server. All signing is done client-side.
2. **HTTPS**: Always use HTTPS in production to protect tokens and signatures.
3. **Token Storage**: Store JWT tokens securely (e.g., httpOnly cookies, secure storage).
4. **Nonce Expiration**: Nonces expire after 5 minutes to prevent replay attacks.
5. **Token Expiration**: JWT tokens expire after the configured time (default: 24 hours).

## Rate Limiting

- Default: 100 requests per hour per IP address
- Configurable via environment variables
- Returns 429 status code when exceeded

## Environment Configuration

See `.env.example` for all configurable options:

- JWT settings (secret, expiration)
- Redis configuration
- CORS settings
- Rate limiting
- Logging configuration
- Security options
