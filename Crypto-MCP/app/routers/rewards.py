from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Dict, Any, Optional

from app.database import get_db
from app.auth import get_current_user
from app.models import RewardResponse, RewardStatus
from app.services.rewards_service import RewardsService
from app.exceptions import RewardsError
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("/", response_model=List[RewardResponse], summary="List claimable rewards")
async def list_rewards(
    status_filter: Optional[RewardStatus] = Query(None, description="Filter by reward status"),
    protocol: Optional[str] = Query(None, description="Filter by protocol"),
    portfolio_id: Optional[int] = Query(None, description="Filter by portfolio ID"),
    user: Dict[str, Any] = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """List all rewards for the authenticated user with optional filters"""
    try:
        service = RewardsService(db)
        rewards = await service.get_user_rewards(
            address=user["address"],
            status_filter=status_filter,
            protocol=protocol,
            portfolio_id=portfolio_id
        )
        return rewards
    except RewardsError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=e.message)
    except Exception as e:
        logger.error(f"Unexpected error in list_rewards: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal server error")

@router.get("/claimable", response_model=List[RewardResponse], summary="Get only claimable rewards")
async def get_claimable_rewards(
    protocol: Optional[str] = Query(None, description="Filter by protocol"),
    portfolio_id: Optional[int] = Query(None, description="Filter by portfolio ID"),
    user: Dict[str, Any] = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get rewards that are currently claimable"""
    try:
        service = RewardsService(db)
        rewards = await service.get_claimable_rewards(
            address=user["address"],
            protocol=protocol,
            portfolio_id=portfolio_id
        )
        return rewards
    except RewardsError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=e.message)
    except Exception as e:
        logger.error(f"Unexpected error in get_claimable_rewards: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal server error")

@router.get("/summary", summary="Get rewards summary")
async def get_rewards_summary(
    user: Dict[str, Any] = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get comprehensive rewards summary"""
    try:
        service = RewardsService(db)
        summary = await service.get_rewards_summary(user["address"])
        return summary
    except RewardsError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=e.message)
    except Exception as e:
        logger.error(f"Unexpected error in get_rewards_summary: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal server error")

@router.get("/{reward_id}", response_model=RewardResponse, summary="Get specific reward")
async def get_reward(
    reward_id: int,
    user: Dict[str, Any] = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get specific reward by ID"""
    try:
        service = RewardsService(db)
        reward = await service.get_reward_by_id(reward_id, user["address"])
        
        if not reward:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Reward not found"
            )
        
        return reward
        
    except RewardsError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=e.message)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error in get_reward: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal server error")

@router.post("/claim/{reward_id}", summary="Claim specific reward")
async def claim_reward(
    reward_id: int,
    transaction_hash: str = Query(..., description="Transaction hash of the claim transaction"),
    user: Dict[str, Any] = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Mark reward as claimed with transaction hash"""
    try:
        service = RewardsService(db)
        success = await service.claim_reward(reward_id, user["address"], transaction_hash)
        
        if success:
            await db.commit()
            return {
                "message": "Reward claimed successfully",
                "reward_id": reward_id,
                "transaction_hash": transaction_hash
            }
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to claim reward"
            )
            
    except RewardsError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=e.message)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error in claim_reward: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal server error")

@router.post("/sync", summary="Sync rewards from protocols")
async def sync_rewards(
    protocol: Optional[str] = Query(None, description="Sync specific protocol only"),
    user: Dict[str, Any] = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Sync rewards data from DeFi protocols"""
    try:
        service = RewardsService(db)
        sync_result = await service.sync_rewards(
            address=user["address"],
            chain=user["chain"],
            protocol=protocol
        )
        await db.commit()
        
        return {
            "message": "Rewards sync completed",
            "protocols_synced": sync_result.get("protocols_synced", []),
            "new_rewards": sync_result.get("new_rewards", 0),
            "updated_rewards": sync_result.get("updated_rewards", 0),
            "sync_timestamp": sync_result.get("timestamp")
        }
        
    except RewardsError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=e.message)
    except Exception as e:
        logger.error(f"Unexpected error in sync_rewards: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal server error")
