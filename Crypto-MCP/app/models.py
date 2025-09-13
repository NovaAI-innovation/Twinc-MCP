from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy import Integer, String, Float, DateTime, ForeignKey, Boolean, Text, JSON
from typing import List, Optional, Dict, Any
import datetime
from pydantic import BaseModel, Field
from enum import Enum

class Base(DeclarativeBase):
    pass

# Enums
class TradeType(str, Enum):
    BUY = "buy"
    SELL = "sell"
    DEPOSIT = "deposit"
    WITHDRAWAL = "withdrawal"

class PositionStatus(str, Enum):
    OPEN = "open"
    CLOSED = "closed"
    PARTIAL = "partial"

class RewardStatus(str, Enum):
    PENDING = "pending"
    CLAIMABLE = "claimable"
    CLAIMED = "claimed"
    EXPIRED = "expired"

# SQLAlchemy Models
class Portfolio(Base):
    __tablename__ = "portfolio"
    id: Mapped[int] = mapped_column(primary_key=True)
    address: Mapped[str] = mapped_column(String(42), index=True)  # Ethereum address
    chain: Mapped[str] = mapped_column(String(20), default="ethereum")
    name: Mapped[Optional[str]] = mapped_column(String(100))
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.utcnow)
    updated_at: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)
    
    # Relationships
    positions: Mapped[List["Position"]] = relationship(back_populates="portfolio", cascade="all, delete-orphan")
    rewards: Mapped[List["RewardClaim"]] = relationship(back_populates="portfolio", cascade="all, delete-orphan")

class Position(Base):
    __tablename__ = "position"
    id: Mapped[int] = mapped_column(primary_key=True)
    portfolio_id: Mapped[int] = mapped_column(ForeignKey("portfolio.id"))
    asset_symbol: Mapped[str] = mapped_column(String(20))
    asset_address: Mapped[Optional[str]] = mapped_column(String(42))  # Token contract address
    protocol: Mapped[str] = mapped_column(String(50))  # e.g., "uniswap", "aave"
    amount: Mapped[float]
    entry_price: Mapped[float]
    status: Mapped[str] = mapped_column(String(20), default="open")
    opened_at: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.utcnow)
    closed_at: Mapped[Optional[datetime.datetime]]
    metadata: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON)  # Additional protocol-specific data
    
    # Relationships
    portfolio: Mapped["Portfolio"] = relationship(back_populates="positions")
    trades: Mapped[List["Trade"]] = relationship(back_populates="position", cascade="all, delete-orphan")
    pnl_records: Mapped[List["PnL"]] = relationship(back_populates="position", cascade="all, delete-orphan")

class Trade(Base):
    __tablename__ = "trade"
    id: Mapped[int] = mapped_column(primary_key=True)
    position_id: Mapped[int] = mapped_column(ForeignKey("position.id"))
    trade_type: Mapped[str]  # buy/sell/deposit/withdrawal
    amount: Mapped[float]
    price: Mapped[float]
    gas_fee: Mapped[float] = mapped_column(default=0.0)
    timestamp: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.utcnow)
    transaction_hash: Mapped[Optional[str]] = mapped_column(String(66))  # 0x + 64 hex chars
    
    # Relationships
    position: Mapped["Position"] = relationship(back_populates="trades")

class PnL(Base):
    __tablename__ = "pnl"
    id: Mapped[int] = mapped_column(primary_key=True)
    position_id: Mapped[int] = mapped_column(ForeignKey("position.id"))
    realized_pnl: Mapped[float] = mapped_column(default=0.0)
    unrealized_pnl: Mapped[float] = mapped_column(default=0.0)
    total_pnl: Mapped[float] = mapped_column(default=0.0)
    timestamp: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.utcnow)
    
    # Relationships
    position: Mapped["Position"] = relationship(back_populates="pnl_records")

class RewardClaim(Base):
    __tablename__ = "reward_claim"
    id: Mapped[int] = mapped_column(primary_key=True)
    portfolio_id: Mapped[int] = mapped_column(ForeignKey("portfolio.id"))
    protocol: Mapped[str] = mapped_column(String(50))
    reward_token: Mapped[str] = mapped_column(String(20))
    amount: Mapped[float]
    status: Mapped[str] = mapped_column(String(20), default="pending")
    claimable_at: Mapped[datetime.datetime]
    claimed_at: Mapped[Optional[datetime.datetime]]
    transaction_hash: Mapped[Optional[str]] = mapped_column(String(66))
    metadata: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON)
    
    # Relationships
    portfolio: Mapped["Portfolio"] = relationship(back_populates="rewards")

# Pydantic Models for API
class PortfolioResponse(BaseModel):
    id: int
    address: str
    chain: str
    name: Optional[str] = None
    total_value_usd: float = 0.0
    total_pnl_usd: float = 0.0
    position_count: int = 0
    created_at: datetime.datetime
    updated_at: datetime.datetime

class PositionResponse(BaseModel):
    id: int
    portfolio_id: int
    asset_symbol: str
    asset_address: Optional[str] = None
    protocol: str
    amount: float
    entry_price: float
    current_price: float = 0.0
    value_usd: float = 0.0
    pnl_usd: float = 0.0
    status: PositionStatus
    opened_at: datetime.datetime
    closed_at: Optional[datetime.datetime] = None

class TradeResponse(BaseModel):
    id: int
    position_id: int
    trade_type: TradeType
    amount: float
    price: float
    gas_fee: float = 0.0
    timestamp: datetime.datetime
    transaction_hash: Optional[str] = None

class PnLResponse(BaseModel):
    portfolio_id: int
    total_realized_pnl: float = 0.0
    total_unrealized_pnl: float = 0.0
    daily_pnl: float = 0.0
    weekly_pnl: float = 0.0
    monthly_pnl: float = 0.0
    best_performing_position: Optional[str] = None
    worst_performing_position: Optional[str] = None
    calculated_at: datetime.datetime

class RewardResponse(BaseModel):
    id: int
    portfolio_id: int
    protocol: str
    reward_token: str
    amount: float
    value_usd: float = 0.0
    status: RewardStatus
    claimable_at: datetime.datetime
    claimed_at: Optional[datetime.datetime] = None
    transaction_hash: Optional[str] = None

class PortfolioSummary(BaseModel):
    address: str
    chain: str
    total_portfolio_value: float
    total_positions: int
    total_protocols: int
    total_pnl: float
    claimable_rewards_value: float
    top_holdings: List[Dict[str, Any]] = []

class PortfolioCreate(BaseModel):
    name: Optional[str] = Field(None, description="Optional portfolio name")
    chain: str = Field("ethereum", description="Blockchain network")

class PositionCreate(BaseModel):
    asset_symbol: str
    asset_address: Optional[str] = None
    protocol: str
    amount: float = Field(gt=0, description="Position amount must be positive")
    entry_price: float = Field(gt=0, description="Entry price must be positive")

class HealthResponse(BaseModel):
    status: str
    version: str
    timestamp: int
    uptime_seconds: float
    database_connected: bool
    external_apis_status: Dict[str, bool]
    connect_mcp_status: bool

class ErrorResponse(BaseModel):
    error: str
    message: str
    details: Optional[Dict[str, Any]] = None
    timestamp: int
