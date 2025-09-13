# Connect-MCP

Connect-MCP is a microservice responsible for procedural connection to blockchains via Web3 wallets (e.g., MetaMask, WalletConnect). It handles wallet authentication, signature verification, and session management for DeFi and blockchain applications.

## Features
- Web3 wallet connection (MetaMask, WalletConnect, etc.)
- Signature verification
- Session/token management
- API endpoints for authentication and wallet operations

## Authentication & Security
**Connect-MCP is the only MCP responsible for authentication and wallet connection.** It manages all wallet authentication, signature verification, and session/token issuance. All other MCPs must rely on Connect-MCP for authentication and session management. Private keys are never handled or stored by the server; all signing is performed client-side in the user's wallet.

## API Documentation

### 1. `POST /connect`
**Description:** Initiate wallet connection. Returns a nonce for the user to sign with their wallet.

**Request:**
```json
{
  "address": "0x..."
}
```
**Response:**
```json
{
  "address": "0x...",
  "nonce": "0x..."
}
```

### 2. `POST /verify`
**Description:** Verify the signed nonce and issue a JWT session token.

**Request:**
```json
{
  "address": "0x...",
  "signature": "0x..."
}
```
**Response:**
```json
{
  "access_token": "<JWT>",
  "token_type": "bearer",
  "expires_in": 3600
}
```

### 3. `GET /me`
**Description:** Return the wallet address and session info for the current user. Requires Bearer token in the Authorization header.

**Headers:**
```
Authorization: Bearer <JWT>
```
**Response:**
```json
{
  "address": "0x..."
}
```

---
For best practices, this project utilizes context7 for fundamental libraries.

## Getting Started

### Quick Start (Recommended)
```bash
# Linux/Mac
./start.sh

# Windows
start.bat
```

### Manual Setup
1. Create virtual environment: `python -m venv venv`
2. Activate environment: `source venv/bin/activate` (Linux/Mac) or `venv\Scripts\activate` (Windows)
3. Install dependencies: `pip install -r requirements.txt`
4. Create environment file: `cp .env.example .env`
5. Run the server: `uvicorn app.main:app --reload`

### Docker Deployment
```bash
docker-compose up -d
```

## Folder Structure
- `app/` - Main application code
- `README.md` - This file

## Usage
- Use the root endpoint (`/`) to verify the service is running.
- Implement wallet connection endpoints in `app/main.py`.

---
## Extensive Description
Connect-MCP is designed as the gateway for all blockchain wallet interactions in the Twin-MCP ecosystem. Its primary responsibility is to abstract the complexity of wallet connections, authentication, and cryptographic signature verification from downstream services. By centralizing these operations, Connect-MCP ensures a secure, consistent, and scalable approach to user authentication and blockchain connectivity.

### Key Responsibilities
- **Wallet Connection:** Facilitate secure connections to user wallets using industry-standard protocols (e.g., EIP-1193 for Ethereum providers).
- **Authentication:** Provide endpoints for nonce generation, message signing, and signature verification to prove wallet ownership.
- **Session Management:** Issue and validate session tokens (e.g., JWTs) after successful wallet authentication, enabling stateless authentication for downstream services.
- **Security:** Never handle or store private keys. All sensitive operations are performed client-side in the user's wallet.

### Intended Interoperability with Crypto-MCP
Connect-MCP and Crypto-MCP are designed to work together as part of a modular, microservice-based DeFi backend:

- **Authentication Flow:** Users connect their wallet via Connect-MCP, which verifies ownership and issues a session token.
- **Token Handoff:** The session token (e.g., JWT) is then used by the client to authenticate requests to Crypto-MCP.
- **Separation of Concerns:** Connect-MCP handles all wallet and blockchain connection logic, while Crypto-MCP focuses on DeFi operations (portfolio, PnL, positions, rewards, etc.).
- **API Contracts:** Both services will adhere to a shared authentication contract, ensuring seamless handoff and validation of user sessions.

### Example Interoperability Flow
1. **User connects wallet** via Connect-MCP (e.g., MetaMask popup).
2. **Connect-MCP verifies signature** and issues a JWT session token.
3. **User interacts with DeFi endpoints** on Crypto-MCP, passing the JWT in the Authorization header.
4. **Crypto-MCP validates the JWT** (optionally via a shared secret or public key) and processes the request.

### Future Plans
- Support for additional wallet providers (e.g., WalletConnect, Coinbase Wallet).
- Multi-chain support (Ethereum, Polygon, BSC, etc.).
- Rate limiting and abuse prevention.
- Integration with analytics and monitoring tools.

---
This architecture ensures a secure, scalable, and maintainable foundation for DeFi and blockchain applications.

## Planned Oracle-MCP: General Data Conduit

Oracle-MCP will serve as a universal data bridge for the Twin-MCP ecosystem, providing not only price and market data but also trading strategies, technical and fundamental indicators, and other external data sources required for nuanced decision making.

### Key Responsibilities
- **Price & Market Data:** Aggregate real-time and historical prices for cryptocurrencies, stocks, and other assets from multiple sources.
- **Trading Strategies:** Deliver signals, indicators, or strategies generated by external engines or APIs.
- **Technical & Fundamental Data:** Integrate with databases and APIs for technical indicators (e.g., moving averages, RSI) and fundamental data (e.g., project metrics, on-chain analytics).
- **Event & News Feeds:** Supply news, social sentiment, or event data relevant to trading and risk management.
- **Custom Data Feeds:** Support new data sources as needed, such as weather, sports, or regulatory data.

### Architectural Role
- **Centralized Data Access:** All MCPs query Oracle-MCP for external data, ensuring a single source of truth and simplifying validation.
- **Abstraction Layer:** Oracle-MCP hides the complexity of multiple APIs and data formats, presenting a unified API.
- **Security & Validation:** Implements data validation, redundancy, and anti-manipulation checks for reliability.

### Example Interactions
- Connect-MCP may use Oracle-MCP to verify on-chain data or fetch blockchain metadata during wallet connection or authentication processes.
- Other MCPs (e.g., Crypto-MCP, Analytics-MCP) will rely on Oracle-MCP for all external data needs.
