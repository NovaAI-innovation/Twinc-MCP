# Overthinker-MCP

Overthinker-MCP is an advanced microservice responsible for autonomous routing, orchestration, and decision-making within the Twin-MCP ecosystem. It acts as the intelligent coordinator, ensuring that tasks are consistently and efficiently routed to the appropriate MCPs based on context, user intent, and system state.

## Features
- Autonomous routing of requests to the correct MCP (Connect, Crypto, Oracle, Swap)
- Decision-making logic for complex workflows and multi-step operations
- Context-aware orchestration and task management
- Extensible to support new MCPs and evolving workflows

## Authentication & Security
Overthinker-MCP does not perform authentication or wallet connection. **It relies on Connect-MCP for all authentication and session management.** All requests and workflows involving user context must include a valid session token (e.g., JWT) issued by Connect-MCP. Overthinker-MCP uses this token to coordinate tasks across the ecosystem. Unauthenticated or improperly authenticated requests will be rejected or routed for authentication.

## Getting Started
1. Install dependencies: `pip install fastapi uvicorn`
2. Run the server: `uvicorn app.main:app --reload`

## Folder Structure
- `app/` - Main application code
- `README.md` - This file

## Usage
- Use the root endpoint (`/`) to verify the service is running.
- Implement routing and decision-making endpoints in `app/main.py`.

---
For best practices, this project utilizes context7 for fundamental libraries.

## Extensive Description
Overthinker-MCP is the brain of the Twin-MCP architecture. It receives user requests or system events, analyzes the context, and autonomously determines which MCP(s) should handle each task. By centralizing routing and decision logic, Overthinker-MCP ensures that workflows are executed consistently, efficiently, and in accordance with system policies.

### Key Responsibilities
- **Autonomous Routing:** Direct requests to the appropriate MCP based on task type, user state, and system conditions.
- **Workflow Orchestration:** Manage multi-step operations that span multiple MCPs (e.g., authenticate, fetch data, execute trade, report analytics).
- **Decision-Making:** Apply rules, policies, or AI-driven logic to optimize task execution and resource allocation.
- **Extensibility:** Easily adapt to new MCPs, workflows, and business requirements.

### Architectural Role
- **Central Coordinator:** Overthinker-MCP acts as the central hub, orchestrating all interactions between MCPs.
- **Interoperability:** Relies on well-defined APIs and contracts with all other MCPs for seamless operation.
- **Scalability:** Decouples business logic from routing, enabling independent scaling and evolution of each MCP.

### Example Interactions
- Receives a user request to perform a DeFi operation, authenticates via Connect-MCP, fetches data from Oracle-MCP, executes a trade via Swap-MCP, and logs results with Analytics-MCP.
- Monitors system state and autonomously re-routes tasks in case of failures or bottlenecks.

## Future Plans
- Integration of AI/ML for adaptive decision-making
- Advanced workflow management and monitoring
- Support for new MCPs and cross-domain orchestration
- Real-time system health and performance optimization

---

## Twin-MCP Ecosystem: Summary of MCP Servers

**1. Connect-MCP**: Handles procedural connection to blockchains via Web3 wallets. Responsible for wallet authentication, signature verification, and session management.

**2. Crypto-MCP**: Dedicated to DeFi operations such as portfolio management, PnL tracking, positions, and rewards. Relies on Connect-MCP for authentication and Oracle-MCP for data.

**3. Oracle-MCP**: Acts as a general data conduit, aggregating price/market data, trading strategies, technical and fundamental indicators, and other external data for all MCPs.

**4. Swap-MCP**: Manages DEX swapping, futures, and general trading operations. Integrates with Connect-MCP for authentication and Oracle-MCP for market data.

**5. Overthinker-MCP**: The intelligent router and decision-maker, autonomously coordinating and orchestrating tasks across all MCPs for consistent, efficient, and policy-driven operation.

---
This architecture ensures a robust, modular, and extensible foundation for all DeFi, trading, and analytics applications in the Twin-MCP ecosystem.
