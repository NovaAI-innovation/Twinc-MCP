from fastapi import APIRouter

router = APIRouter()

@router.get("/", summary="List all portfolios")
async def list_portfolios():
    return []
