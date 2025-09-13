# Oracle-MCP

Oracle-MCP is a microservice designed to act as a general data conduit for the Twin-MCP ecosystem. It provides price and market data, trading strategies, technical and fundamental indicators, and other external data required for nuanced decision making in DeFi and analytics applications.

## Features
- Aggregates real-time and historical price/market data from multiple sources
- Provides trading strategies and signals
- Integrates technical and fundamental data from external databases and APIs
- Supplies event, news, and sentiment feeds
- Extensible to support new data types and sources

## Authentication & Security
Oracle-MCP does not perform authentication or wallet connection. **For sensitive or user-specific data, all requests must include a valid session token (e.g., JWT) issued by Connect-MCP.** Oracle-MCP relies on Connect-MCP for user/session management and may require authentication for certain endpoints. Unauthenticated or improperly authenticated requests for sensitive data will be rejected.

## Getting Started
1. Install dependencies: `pip install fastapi uvicorn requests`
2. Run the server: `uvicorn app.main:app --reload`

## Folder Structure
- `app/` - Main application code
- `README.md` - This file

## Usage
- Use the root endpoint (`/`) to verify the service is running.
- Implement data feed endpoints in `app/main.py` for price feeds, strategies, analytics, etc.

---
For best practices, this project utilizes context7 for fundamental libraries.

## Extensive Description
Oracle-MCP serves as the single source of truth for all external and off-chain data in the Twin-MCP architecture. By centralizing data aggregation, validation, and delivery, it ensures that all other MCPs (e.g., Connect-MCP, Crypto-MCP, Analytics-MCP) receive consistent, reliable, and secure data for their operations.

### Key Responsibilities
- **Price & Market Data:** Aggregate and serve real-time and historical prices for cryptocurrencies, stocks, and other assets.
- **Trading Strategies:** Deliver signals, indicators, or strategies from external engines or APIs.
- **Technical & Fundamental Data:** Integrate with databases and APIs for technical indicators and fundamental analytics.
- **Event & News Feeds:** Offer news, sentiment, and event data for risk and trading decisions.
- **Custom Data Feeds:** Enable integration of new data types as the ecosystem evolves.
- **Security & Validation:** Ensure data integrity through validation, redundancy, and anti-manipulation checks.

### Architectural Role
- **Centralized Data Access:** All MCPs query Oracle-MCP for external data, ensuring a single source of truth and simplifying validation.
- **Abstraction Layer:** Oracle-MCP hides the complexity of multiple APIs and data formats, presenting a unified API.
- **Extensibility:** Easily add new data sources and endpoints as requirements grow.

### Example Interactions
- Crypto-MCP requests price feeds and technical indicators for DeFi calculations.
- Connect-MCP may use Oracle-MCP to verify on-chain data or fetch blockchain metadata.
- Analytics-MCP and future services rely on Oracle-MCP for their data needs.

## Future Plans
- Support for additional data providers and APIs
- Advanced data validation and redundancy mechanisms
- Integration with analytics and monitoring tools
- Rate limiting and abuse prevention
- Multi-chain and cross-domain data support

---
This architecture ensures a robust, secure, and extensible data foundation for all DeFi and analytics applications in the Twin-MCP ecosystem.
