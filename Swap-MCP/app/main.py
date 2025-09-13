from fastapi import FastAPI

app = FastAPI(title="Swap-MCP", description="DEX swapping, futures, and general trading microservice.")

@app.get("/")
def read_root():
    return {"message": "Welcome to Swap-MCP. This service handles DEX swaps, futures, and trading operations for the Twin-MCP ecosystem."}

# Placeholder: Add swap, futures, and trading endpoints here
