"""
Portfolio service for managing user portfolios
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import List, Optional, Dict, Any
import logging
from datetime import datetime

from app.models import Portfolio, Position, PnL, PortfolioResponse, PortfolioSummary
from app.exceptions import PortfolioError, ValidationError

logger = logging.getLogger(__name__)

class PortfolioService:
    """Service class for portfolio operations"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_or_create_portfolio(self, address: str, chain: str = "ethereum", name: Optional[str] = None) -> Portfolio:
        """Get existing portfolio or create new one"""
        try:
            # Check if portfolio exists
            stmt = select(Portfolio).where(
                Portfolio.address == address.lower(),
                Portfolio.chain == chain
            )
            result = await self.db.execute(stmt)
            portfolio = result.scalar_one_or_none()
            
            if portfolio:
                return portfolio
            
            # Create new portfolio
            portfolio = Portfolio(
                address=address.lower(),
                chain=chain,
                name=name or f"{address[:8]}...{address[-6:]} {chain.title()}"
            )
            
            self.db.add(portfolio)
            await self.db.flush()  # Get the ID
            
            logger.info(f"Created new portfolio for {address} on {chain}")
            return portfolio
            
        except Exception as e:
            logger.error(f"Error creating portfolio: {e}")
            raise PortfolioError(f"Failed to create portfolio: {str(e)}")
    
    async def get_user_portfolios(self, address: str) -> List[PortfolioResponse]:
        """Get all portfolios for a user address"""
        try:
            stmt = select(Portfolio).where(Portfolio.address == address.lower())
            result = await self.db.execute(stmt)
            portfolios = result.scalars().all()
            
            portfolio_responses = []
            for portfolio in portfolios:
                # Get position count and basic stats
                position_count_stmt = select(func.count(Position.id)).where(
                    Position.portfolio_id == portfolio.id
                )
                position_count_result = await self.db.execute(position_count_stmt)
                position_count = position_count_result.scalar() or 0
                
                portfolio_responses.append(PortfolioResponse(
                    id=portfolio.id,
                    address=portfolio.address,
                    chain=portfolio.chain,
                    name=portfolio.name,
                    total_value_usd=0.0,  # TODO: Calculate from positions
                    total_pnl_usd=0.0,    # TODO: Calculate from PnL
                    position_count=position_count,
                    created_at=portfolio.created_at,
                    updated_at=portfolio.updated_at
                ))
            
            return portfolio_responses
            
        except Exception as e:
            logger.error(f"Error fetching portfolios for {address}: {e}")
            raise PortfolioError(f"Failed to fetch portfolios: {str(e)}")
    
    async def get_portfolio_by_id(self, portfolio_id: int, user_address: str) -> Optional[PortfolioResponse]:
        """Get specific portfolio by ID, ensuring user ownership"""
        try:
            stmt = select(Portfolio).where(
                Portfolio.id == portfolio_id,
                Portfolio.address == user_address.lower()
            )
            result = await self.db.execute(stmt)
            portfolio = result.scalar_one_or_none()
            
            if not portfolio:
                return None
            
            # Get position count
            position_count_stmt = select(func.count(Position.id)).where(
                Position.portfolio_id == portfolio.id
            )
            position_count_result = await self.db.execute(position_count_stmt)
            position_count = position_count_result.scalar() or 0
            
            return PortfolioResponse(
                id=portfolio.id,
                address=portfolio.address,
                chain=portfolio.chain,
                name=portfolio.name,
                total_value_usd=0.0,  # TODO: Calculate
                total_pnl_usd=0.0,    # TODO: Calculate
                position_count=position_count,
                created_at=portfolio.created_at,
                updated_at=portfolio.updated_at
            )
            
        except Exception as e:
            logger.error(f"Error fetching portfolio {portfolio_id}: {e}")
            raise PortfolioError(f"Failed to fetch portfolio: {str(e)}")
    
    async def get_portfolio_summary(self, address: str, chain: str) -> PortfolioSummary:
        """Get comprehensive portfolio summary"""
        try:
            portfolio = await self.get_or_create_portfolio(address, chain)
            
            # Get all positions for this portfolio
            positions_stmt = select(Position).where(
                Position.portfolio_id == portfolio.id
            )
            positions_result = await self.db.execute(positions_stmt)
            positions = positions_result.scalars().all()
            
            # Calculate summary statistics
            total_positions = len(positions)
            protocols = set(pos.protocol for pos in positions)
            total_protocols = len(protocols)
            
            # TODO: Integrate with price service to calculate actual values
            total_portfolio_value = 0.0
            total_pnl = 0.0
            claimable_rewards_value = 0.0
            
            # Create top holdings list
            top_holdings = []
            for position in positions[:5]:  # Top 5 positions
                top_holdings.append({
                    "asset": position.asset_symbol,
                    "protocol": position.protocol,
                    "amount": position.amount,
                    "value_usd": 0.0,  # TODO: Calculate with real prices
                })
            
            return PortfolioSummary(
                address=address,
                chain=chain,
                total_portfolio_value=total_portfolio_value,
                total_positions=total_positions,
                total_protocols=total_protocols,
                total_pnl=total_pnl,
                claimable_rewards_value=claimable_rewards_value,
                top_holdings=top_holdings
            )
            
        except Exception as e:
            logger.error(f"Error generating portfolio summary: {e}")
            raise PortfolioError(f"Failed to generate portfolio summary: {str(e)}")
    
    async def update_portfolio_name(self, portfolio_id: int, user_address: str, new_name: str) -> bool:
        """Update portfolio name"""
        try:
            stmt = select(Portfolio).where(
                Portfolio.id == portfolio_id,
                Portfolio.address == user_address.lower()
            )
            result = await self.db.execute(stmt)
            portfolio = result.scalar_one_or_none()
            
            if not portfolio:
                raise PortfolioError("Portfolio not found or access denied")
            
            portfolio.name = new_name
            portfolio.updated_at = datetime.utcnow()
            
            await self.db.flush()
            logger.info(f"Updated portfolio {portfolio_id} name to: {new_name}")
            
            return True
            
        except Exception as e:
            logger.error(f"Error updating portfolio name: {e}")
            raise PortfolioError(f"Failed to update portfolio: {str(e)}")
    
    async def delete_portfolio(self, portfolio_id: int, user_address: str) -> bool:
        """Delete portfolio (if no open positions)"""
        try:
            stmt = select(Portfolio).where(
                Portfolio.id == portfolio_id,
                Portfolio.address == user_address.lower()
            )
            result = await self.db.execute(stmt)
            portfolio = result.scalar_one_or_none()
            
            if not portfolio:
                raise PortfolioError("Portfolio not found or access denied")
            
            # Check for open positions
            open_positions_stmt = select(func.count(Position.id)).where(
                Position.portfolio_id == portfolio_id,
                Position.status == "open"
            )
            open_positions_result = await self.db.execute(open_positions_stmt)
            open_positions_count = open_positions_result.scalar() or 0
            
            if open_positions_count > 0:
                raise PortfolioError("Cannot delete portfolio with open positions")
            
            await self.db.delete(portfolio)
            await self.db.flush()
            
            logger.info(f"Deleted portfolio {portfolio_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error deleting portfolio: {e}")
            raise PortfolioError(f"Failed to delete portfolio: {str(e)}")
