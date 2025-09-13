# Crypto-MCP

Crypto-MCP is a microservice dedicated to DeFi operations, including portfolio management, PnL tracking, positions, and rewards. It is designed to work alongside Connect-MCP, which handles wallet connections and authentication.

## Features
- Portfolio management
- PnL (Profit and Loss) tracking
- Position and rewards analytics
- Modular router structure for DeFi endpoints

## Authentication & Security
Crypto-MCP does not perform authentication or wallet connection. **All requests must include a valid session token (e.g., JWT) issued by Connect-MCP.** The wallet address and user context are derived from this token. Any authentication or signature verification is handled exclusively by Connect-MCP. Unauthenticated or improperly authenticated requests will be rejected.

## Getting Started
1. Install dependencies: `pip install fastapi uvicorn sqlalchemy`
2. Run the server: `uvicorn app.main:app --reload`

## Folder Structure
- `app/` - Main application code (routers, models, database)
- `README.md` - This file

## Usage
- Use endpoints under `/portfolio`, `/pnl`, `/positions`, `/rewards` for DeFi operations.
- Requires wallet authentication via Connect-MCP.

---
For best practices, this project utilizes context7 for fundamental libraries.

## Extensive Description
Crypto-MCP is the core DeFi engine in the Twin-MCP ecosystem. It is responsible for all business logic related to decentralized finance, including tracking user portfolios, calculating profit and loss, managing open positions, and distributing rewards. By isolating DeFi logic in its own service, Crypto-MCP enables rapid iteration, scalability, and security for financial operations.

### Key Responsibilities
- **Portfolio Management:** Aggregate and display user assets across multiple protocols and chains.
- **PnL Tracking:** Calculate real-time and historical profit and loss for user accounts.
- **Positions and Rewards:** Track open/closed positions and compute rewards from staking, farming, or other DeFi activities.
- **Data Integrity:** Ensure all financial calculations are accurate and auditable.
- **API Modularity:** Use a modular router structure to keep endpoints organized and maintainable.

### Intended Interoperability with Connect-MCP
Crypto-MCP is designed to be stateless with respect to user authentication, relying on Connect-MCP for all wallet verification and session management:

- **Authentication Flow:** Crypto-MCP expects a valid session token (e.g., JWT) in the Authorization header of each request.
- **Token Validation:** Crypto-MCP validates the token (using a shared secret or public key) to ensure the request is from an authenticated wallet.
- **No Wallet Logic:** All wallet connection and signature verification is delegated to Connect-MCP, reducing attack surface and complexity.
- **User Context:** Once authenticated, Crypto-MCP uses the wallet address from the token to fetch and process DeFi data.

### Example Interoperability Flow
1. **User connects wallet** via Connect-MCP and receives a JWT session token.
2. **User makes DeFi requests** (e.g., fetch portfolio, claim rewards) to Crypto-MCP, passing the JWT.
3. **Crypto-MCP validates the JWT** and uses the wallet address to process the request.
4. **All sensitive wallet operations** (signing, authentication) remain in Connect-MCP.

## Planned Oracle-MCP: General Data Conduit

Oracle-MCP will act as a comprehensive data provider for the Twin-MCP ecosystem, delivering price feeds, market data, trading strategies, technical and fundamental indicators, and other external data essential for DeFi operations and analytics.

### Key Responsibilities
- **Price & Market Data:** Aggregate and serve real-time and historical prices for various assets.
- **Trading Strategies:** Provide signals and strategies from external engines or APIs.
- **Technical & Fundamental Data:** Integrate with sources for technical indicators and fundamental analytics.
- **Event & News Feeds:** Offer news, sentiment, and event data for risk and trading decisions.
- **Custom Data Feeds:** Enable integration of new data types as the ecosystem evolves.

### Architectural Role
- **Centralized Data Access:** All MCPs, including Crypto-MCP, will query Oracle-MCP for any external data, ensuring consistency and auditability.
- **Abstraction Layer:** Oracle-MCP simplifies data consumption by handling multiple sources and formats.
- **Security & Validation:** Ensures data integrity through validation and redundancy.

### Example Interactions
- Crypto-MCP will request price feeds, technical indicators, and other analytics from Oracle-MCP to power DeFi calculations and reporting.
- Analytics-MCP and future services will also rely on Oracle-MCP for their data needs.

## Future Plans
- Support for additional DeFi protocols and chains.
- Advanced analytics and reporting.
- Integration with external data providers (e.g., price oracles).
- Enhanced security and audit logging.

---
This separation of concerns ensures a robust, secure, and scalable DeFi backend, with clear boundaries between authentication and financial logic.
