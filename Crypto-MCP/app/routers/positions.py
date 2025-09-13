from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Dict, Any, Optional

from app.database import get_db
from app.auth import get_current_user
from app.models import PositionResponse, PositionCreate, PositionStatus
from app.services.position_service import PositionService
from app.exceptions import PositionError
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("/", response_model=List[PositionResponse], summary="List all positions")
async def list_positions(
    portfolio_id: Optional[int] = Query(None, description="Filter by portfolio ID"),
    status: Optional[PositionStatus] = Query(None, description="Filter by position status"),
    protocol: Optional[str] = Query(None, description="Filter by protocol"),
    user: Dict[str, Any] = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """List all positions for the authenticated user with optional filters"""
    try:
        service = PositionService(db)
        positions = await service.get_user_positions(
            address=user["address"],
            portfolio_id=portfolio_id,
            status=status,
            protocol=protocol
        )
        return positions
    except PositionError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=e.message)
    except Exception as e:
        logger.error(f"Unexpected error in list_positions: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal server error")

@router.post("/", response_model=PositionResponse, summary="Create new position")
async def create_position(
    position_data: PositionCreate,
    portfolio_id: int = Query(..., description="Portfolio ID to add position to"),
    user: Dict[str, Any] = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a new position in specified portfolio"""
    try:
        service = PositionService(db)
        position = await service.create_position(
            user_address=user["address"],
            portfolio_id=portfolio_id,
            position_data=position_data
        )
        await db.commit()
        return position
    except PositionError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=e.message)
    except Exception as e:
        logger.error(f"Unexpected error in create_position: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal server error")

@router.get("/{position_id}", response_model=PositionResponse, summary="Get specific position")
async def get_position(
    position_id: int,
    user: Dict[str, Any] = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get specific position by ID"""
    try:
        service = PositionService(db)
        position = await service.get_position_by_id(position_id, user["address"])
        
        if not position:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Position not found"
            )
        
        return position
        
    except PositionError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=e.message)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error in get_position: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal server error")

@router.put("/{position_id}/close", summary="Close position")
async def close_position(
    position_id: int,
    close_price: float = Query(..., description="Price at which to close the position"),
    user: Dict[str, Any] = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Close an open position"""
    try:
        service = PositionService(db)
        success = await service.close_position(position_id, user["address"], close_price)
        
        if success:
            await db.commit()
            return {"message": "Position closed successfully", "position_id": position_id}
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to close position"
            )
            
    except PositionError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=e.message)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error in close_position: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal server error")

@router.delete("/{position_id}", summary="Delete position")
async def delete_position(
    position_id: int,
    user: Dict[str, Any] = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete position (only if closed)"""
    try:
        service = PositionService(db)
        success = await service.delete_position(position_id, user["address"])
        
        if success:
            await db.commit()
            return {"message": "Position deleted successfully", "position_id": position_id}
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to delete position"
            )
            
    except PositionError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=e.message)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error in delete_position: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal server error")
