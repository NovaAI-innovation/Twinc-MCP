from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Dict, Any

from app.database import get_db
from app.auth import get_current_user
from app.models import PortfolioResponse, PortfolioSummary, PortfolioCreate
from app.services.portfolio_service import PortfolioService
from app.exceptions import PortfolioError
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("/", response_model=List[PortfolioResponse], summary="List user portfolios")
async def list_portfolios(
    user: Dict[str, Any] = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get all portfolios for the authenticated user"""
    try:
        service = PortfolioService(db)
        portfolios = await service.get_user_portfolios(user["address"])
        return portfolios
    except PortfolioError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=e.message)
    except Exception as e:
        logger.error(f"Unexpected error in list_portfolios: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal server error")

@router.get("/summary", response_model=PortfolioSummary, summary="Get portfolio summary")
async def get_portfolio_summary(
    user: Dict[str, Any] = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get comprehensive portfolio summary for the user's current chain"""
    try:
        service = PortfolioService(db)
        summary = await service.get_portfolio_summary(user["address"], user["chain"])
        return summary
    except PortfolioError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=e.message)
    except Exception as e:
        logger.error(f"Unexpected error in get_portfolio_summary: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal server error")

@router.post("/", response_model=PortfolioResponse, summary="Create new portfolio")
async def create_portfolio(
    portfolio_data: PortfolioCreate,
    user: Dict[str, Any] = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a new portfolio for the user"""
    try:
        service = PortfolioService(db)
        
        # Use provided chain or default to user's current chain
        chain = portfolio_data.chain if portfolio_data.chain else user["chain"]
        
        portfolio = await service.get_or_create_portfolio(
            address=user["address"],
            chain=chain,
            name=portfolio_data.name
        )
        
        await db.commit()
        
        # Return portfolio response
        return PortfolioResponse(
            id=portfolio.id,
            address=portfolio.address,
            chain=portfolio.chain,
            name=portfolio.name,
            total_value_usd=0.0,
            total_pnl_usd=0.0,
            position_count=0,
            created_at=portfolio.created_at,
            updated_at=portfolio.updated_at
        )
        
    except PortfolioError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=e.message)
    except Exception as e:
        logger.error(f"Unexpected error in create_portfolio: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal server error")

@router.get("/{portfolio_id}", response_model=PortfolioResponse, summary="Get specific portfolio")
async def get_portfolio(
    portfolio_id: int,
    user: Dict[str, Any] = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get specific portfolio by ID"""
    try:
        service = PortfolioService(db)
        portfolio = await service.get_portfolio_by_id(portfolio_id, user["address"])
        
        if not portfolio:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Portfolio not found"
            )
        
        return portfolio
        
    except PortfolioError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=e.message)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error in get_portfolio: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal server error")

@router.put("/{portfolio_id}/name", summary="Update portfolio name")
async def update_portfolio_name(
    portfolio_id: int,
    new_name: str,
    user: Dict[str, Any] = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update portfolio name"""
    try:
        service = PortfolioService(db)
        success = await service.update_portfolio_name(portfolio_id, user["address"], new_name)
        
        if success:
            await db.commit()
            return {"message": "Portfolio name updated successfully", "portfolio_id": portfolio_id}
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to update portfolio name"
            )
            
    except PortfolioError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=e.message)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error in update_portfolio_name: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal server error")

@router.delete("/{portfolio_id}", summary="Delete portfolio")
async def delete_portfolio(
    portfolio_id: int,
    user: Dict[str, Any] = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete portfolio (only if no open positions)"""
    try:
        service = PortfolioService(db)
        success = await service.delete_portfolio(portfolio_id, user["address"])
        
        if success:
            await db.commit()
            return {"message": "Portfolio deleted successfully", "portfolio_id": portfolio_id}
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to delete portfolio"
            )
            
    except PortfolioError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=e.message)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error in delete_portfolio: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal server error")
