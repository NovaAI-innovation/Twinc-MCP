# Swap-MCP

Swap-MCP is a microservice dedicated to decentralized exchange (DEX) swapping, futures, and general trading operations within the Twin-MCP ecosystem. It provides endpoints for token swaps, futures trading, and other trading-related activities, integrating with other MCPs for authentication, data, and analytics.

## Features
- DEX token swaps (e.g., Uniswap, SushiSwap, PancakeSwap)
- Futures and perpetual trading operations
- General trading endpoints (market, limit, stop orders, etc.)
- Integration with on-chain and off-chain liquidity sources
- Extensible to support new protocols and trading products

## Authentication & Security
Swap-MCP does not perform authentication or wallet connection. **All requests must include a valid session token (e.g., JWT) issued by Connect-MCP.** The wallet address and user context are derived from this token. Any authentication or signature verification is handled exclusively by Connect-MCP. Unauthenticated or improperly authenticated requests will be rejected.

## Getting Started
1. Install dependencies: `pip install fastapi uvicorn web3`
2. Run the server: `uvicorn app.main:app --reload`

## Folder Structure
- `app/` - Main application code
- `README.md` - This file

## Usage
- Use the root endpoint (`/`) to verify the service is running.
- Implement swap, futures, and trading endpoints in `app/main.py`.

---
For best practices, this project utilizes context7 for fundamental libraries.

## Extensive Description
Swap-MCP is the trading engine of the Twin-MCP architecture, responsible for executing token swaps, managing futures positions, and handling all trading operations. By isolating trading logic in its own service, Swap-MCP enables secure, scalable, and flexible trading functionality for DeFi users.

### Key Responsibilities
- **DEX Swapping:** Execute token swaps across multiple decentralized exchanges and liquidity sources.
- **Futures Trading:** Manage opening, closing, and monitoring of futures and perpetual positions.
- **Order Management:** Support for market, limit, and stop orders, as well as advanced trading strategies.
- **Protocol Integration:** Easily add support for new DEXs, trading protocols, and products.
- **Security & Compliance:** Ensure safe execution of trades and compliance with relevant standards.

### Architectural Role
- **Trading Microservice:** All trading operations are handled by Swap-MCP, keeping them isolated from authentication, data, and analytics logic.
- **Interoperability:** Swap-MCP relies on Connect-MCP for authentication, Oracle-MCP for price and market data, and Analytics-MCP for reporting and insights.
- **Extensibility:** New trading features and protocols can be added without impacting other MCPs.

### Example Interactions
- User authenticates via Connect-MCP and receives a session token.
- User requests a token swap or futures trade via Swap-MCP, passing the session token for authentication.
- Swap-MCP fetches price and liquidity data from Oracle-MCP to execute the trade.
- Trade results and analytics are sent to Analytics-MCP for reporting.

## Future Plans
- Support for additional DEXs and trading protocols
- Advanced order types and trading strategies
- Integration with risk management and compliance tools
- Real-time trade monitoring and alerting
- Cross-chain and multi-asset trading support

---
This architecture ensures robust, secure, and extensible trading functionality for all DeFi and trading applications in the Twin-MCP ecosystem.
