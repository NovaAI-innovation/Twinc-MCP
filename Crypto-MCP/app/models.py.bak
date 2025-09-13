from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy import Integer, String, Float, DateTime, ForeignKey
from typing import List, Optional
import datetime

class Base(DeclarativeBase):
    pass

class Portfolio(Base):
    __tablename__ = "portfolio"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    positions: Mapped[List["Position"]] = relationship(back_populates="portfolio")

class Position(Base):
    __tablename__ = "position"
    id: Mapped[int] = mapped_column(primary_key=True)
    portfolio_id: Mapped[int] = mapped_column(ForeignKey("portfolio.id"))
    asset: Mapped[str]
    amount: Mapped[float]
    opened_at: Mapped[datetime.datetime]
    closed_at: Mapped[Optional[datetime.datetime]]
    trades: Mapped[List["Trade"]] = relationship(back_populates="position")
    portfolio: Mapped["Portfolio"] = relationship(back_populates="positions")

class Trade(Base):
    __tablename__ = "trade"
    id: Mapped[int] = mapped_column(primary_key=True)
    position_id: Mapped[int] = mapped_column(ForeignKey("position.id"))
    trade_type: Mapped[str]  # buy/sell
    amount: Mapped[float]
    price: Mapped[float]
    timestamp: Mapped[datetime.datetime]
    position: Mapped["Position"] = relationship(back_populates="trades")

class PnL(Base):
    __tablename__ = "pnl"
    id: Mapped[int] = mapped_column(primary_key=True)
    position_id: Mapped[int] = mapped_column(ForeignKey("position.id"))
    realized: Mapped[float]
    unrealized: Mapped[float]
    timestamp: Mapped[datetime.datetime]

class RewardClaim(Base):
    __tablename__ = "reward_claim"
    id: Mapped[int] = mapped_column(primary_key=True)
    portfolio_id: Mapped[int] = mapped_column(ForeignKey("portfolio.id"))
    protocol: Mapped[str]
    amount: Mapped[float]
    claimable_at: Mapped[datetime.datetime]
    claimed: Mapped[bool]
    claimed_at: Mapped[Optional[datetime.datetime]]
