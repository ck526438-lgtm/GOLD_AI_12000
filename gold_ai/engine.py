"""Pipeline d'analyse partagé entre l'application desktop et la CLI.

MarketData -> AgentPool -> ConsensusEngine -> RiskManager -> Journal
"""

from collections import Counter
from dataclasses import asdict, dataclass
from typing import Dict, List

from .agents import run_agents
from .consensus import build_consensus
from .market import MarketSnapshot, mt5_market, simulated_market
from .models import Consensus, RiskDecision, RiskState
from .risk import RiskManager


@dataclass
class TeamSummary:
    team: str
    count: int
    direction: str
    confidence: float


@dataclass
class AnalysisResult:
    market: MarketSnapshot
    consensus: Consensus
    risk: RiskDecision
    teams: List[TeamSummary]


def fetch_market(settings: dict) -> MarketSnapshot:
    if settings.get("data_source") == "mt5":
        return mt5_market(settings["symbol"], settings["timeframe"])
    return simulated_market(settings["symbol"], settings["timeframe"])


def summarize_teams(signals) -> List[TeamSummary]:
    grouped: Dict[str, dict] = {}
    for signal in signals:
        entry = grouped.setdefault(signal.team, {"count": 0, "score": 0.0, "directions": Counter()})
        entry["count"] += 1
        entry["score"] += signal.confidence
        entry["directions"][signal.direction] += 1

    summaries = []
    for team, data in grouped.items():
        direction = data["directions"].most_common(1)[0][0]
        summaries.append(TeamSummary(team, data["count"], direction, data["score"] / data["count"]))
    return summaries


def run_analysis(settings: dict) -> AnalysisResult:
    market = fetch_market(settings)
    signals = run_agents(market, int(settings["agent_count"]))
    consensus = build_consensus(signals)
    balance = float(settings["starting_balance"])
    state = RiskState(balance=balance, equity=balance, spread_points=market.spread_points)
    risk = RiskManager(settings).evaluate(consensus, state)
    return AnalysisResult(market, consensus, risk, summarize_teams(signals))


def build_journal_record(result: AnalysisResult, settings: dict) -> dict:
    return {
        "symbol": result.market.symbol,
        "timeframe": result.market.timeframe,
        "price": result.market.price,
        "spread_points": result.market.spread_points,
        "agents": result.consensus.participation,
        "consensus": asdict(result.consensus),
        "risk": asdict(result.risk),
        "simulation_only": bool(settings.get("simulation_only", True)),
    }
