from fastapi import FastAPI

app = FastAPI(title="Oracle-MCP", description="General data conduit for price feeds, market data, trading strategies, and more.")

@app.get("/")
def read_root():
    return {"message": "Welcome to Oracle-MCP. This service provides external data feeds for the Twin-MCP ecosystem."}

# Placeholder: Add data feed endpoints here
