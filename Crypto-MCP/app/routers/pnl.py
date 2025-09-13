from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta

from app.database import get_db
from app.auth import get_current_user
from app.models import PnLResponse
from app.services.pnl_service import PnLService
from app.exceptions import PnLCalculationError
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("/", response_model=PnLResponse, summary="Get portfolio PnL")
async def get_pnl(
    portfolio_id: Optional[int] = Query(None, description="Specific portfolio ID, if not provided calculates for all"),
    user: Dict[str, Any] = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get comprehensive PnL analysis for user's portfolios"""
    try:
        service = PnLService(db)
        pnl_data = await service.calculate_pnl(
            user_address=user["address"],
            portfolio_id=portfolio_id
        )
        return pnl_data
    except PnLCalculationError as e:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=e.message)
    except Exception as e:
        logger.error(f"Unexpected error in get_pnl: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal server error")

@router.get("/history", summary="Get historical PnL data")
async def get_pnl_history(
    days: int = Query(30, ge=1, le=365, description="Number of days to look back"),
    portfolio_id: Optional[int] = Query(None, description="Specific portfolio ID"),
    user: Dict[str, Any] = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get historical PnL data for charting and analysis"""
    try:
        service = PnLService(db)
        history = await service.get_pnl_history(
            user_address=user["address"],
            days=days,
            portfolio_id=portfolio_id
        )
        return {"history": history, "days": days, "portfolio_id": portfolio_id}
    except PnLCalculationError as e:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=e.message)
    except Exception as e:
        logger.error(f"Unexpected error in get_pnl_history: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal server error")

@router.get("/positions/{position_id}", summary="Get PnL for specific position")
async def get_position_pnl(
    position_id: int,
    user: Dict[str, Any] = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get detailed PnL breakdown for a specific position"""
    try:
        service = PnLService(db)
        position_pnl = await service.calculate_position_pnl(position_id, user["address"])
        
        if not position_pnl:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Position not found or access denied"
            )
        
        return position_pnl
        
    except PnLCalculationError as e:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=e.message)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error in get_position_pnl: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal server error")

@router.post("/recalculate", summary="Force PnL recalculation")
async def recalculate_pnl(
    portfolio_id: Optional[int] = Query(None, description="Specific portfolio to recalculate, if not provided recalculates all"),
    user: Dict[str, Any] = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Force recalculation of PnL data (useful after price updates)"""
    try:
        service = PnLService(db)
        result = await service.recalculate_pnl(
            user_address=user["address"],
            portfolio_id=portfolio_id
        )
        await db.commit()
        
        return {
            "message": "PnL recalculation completed",
            "portfolios_updated": result.get("portfolios_updated", 0),
            "positions_updated": result.get("positions_updated", 0),
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except PnLCalculationError as e:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=e.message)
    except Exception as e:
        logger.error(f"Unexpected error in recalculate_pnl: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal server error")
