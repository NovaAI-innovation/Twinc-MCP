from fastapi import FastAPI
from app.routers import portfolio, positions, pnl, rewards

app = FastAPI(title="MCP DeFi Optimization Server")

app.include_router(portfolio.router, prefix="/portfolio", tags=["portfolio"])
app.include_router(positions.router, prefix="/positions", tags=["positions"])
app.include_router(pnl.router, prefix="/pnl", tags=["pnl"])
app.include_router(rewards.router, prefix="/rewards", tags=["rewards"])

@app.get("/")
async def root():
    return {"status": "ok"}
