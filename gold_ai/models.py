from dataclasses import dataclass
from typing import Literal

Direction = Literal["BUY", "SELL", "HOLD"]


@dataclass(frozen=True)
class Candle:
    open: float
    high: float
    low: float
    close: float
    volume: float = 0.0


@dataclass(frozen=True)
class AgentSignal:
    agent_id: int
    team: str
    direction: Direction
    confidence: float
    reason: str


@dataclass
class Consensus:
    direction: Direction
    confidence: float
    buy_score: float
    sell_score: float
    hold_score: float
    participation: int
    agreement: float


@dataclass
class RiskState:
    balance: float
    equity: float
    daily_loss_pct: float = 0.0
    drawdown_pct: float = 0.0
    spread_points: float = 0.0
    open_positions: int = 0


@dataclass
class RiskDecision:
    approved: bool
    reason: str
    max_risk_amount: float
