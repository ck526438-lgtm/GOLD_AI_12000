"""Agents logiques : 13 équipes spécialisées, 12 000 profils exécutés par lots.

Chaque équipe produit un signal déterministe à partir des mêmes features de
marché ; les agents d'une même équipe partagent ce signal. Il ne s'agit pas de
12 000 modèles IA indépendants.
"""

import statistics
from typing import Dict, List, Sequence, Tuple

from .models import AgentSignal, Candle

TEAM_NAMES = [
    "TECHNICAL", "PRICE_ACTION", "SCALPING", "SMC", "INDICATORS",
    "MULTI_TIMEFRAME", "VOLATILITY", "NEWS_GUARD", "STATISTICS",
    "MACHINE_LEARNING", "POSITION_MONITOR", "RISK_ANALYSIS", "ANOMALY",
]

DEFAULT_AGENT_COUNT = 12000

TREND_TEAMS = frozenset({"TECHNICAL", "INDICATORS", "MULTI_TIMEFRAME"})
MOMENTUM_TEAMS = frozenset({"PRICE_ACTION", "SCALPING", "SMC"})
VOLATILITY_TEAMS = frozenset({"VOLATILITY", "ANOMALY"})
GUARD_TEAMS = frozenset({"NEWS_GUARD", "RISK_ANALYSIS"})

RSI_OVERBOUGHT = 72.0
RSI_OVERSOLD = 28.0
HIGH_VOLATILITY = 0.0015
HIGH_SPREAD_POINTS = 35.0
RSI_PERIOD = 14
VOLATILITY_WINDOW = 30
RANGE_WINDOW = 20

_HOLD, _BUY, _SELL = "HOLD", "BUY", "SELL"


def _ema_last(values: Sequence[float], span: int) -> float:
    """Dernière valeur d'une EMA ajustée (équivalent ewm(span).mean())."""
    alpha = 2.0 / (span + 1.0)
    numerator = 0.0
    denominator = 0.0
    weight = 1.0
    for value in reversed(values):
        numerator += weight * value
        denominator += weight
        weight *= 1.0 - alpha
    return numerator / denominator


def _features(candles: Sequence[Candle]) -> Dict[str, float]:
    n = len(candles)
    if n < 21:
        raise ValueError("Historique insuffisant : 21 bougies minimum.")

    closes = [candle.close for candle in candles]
    diffs = [closes[i] - closes[i - 1] for i in range(1, n)]
    returns = [
        (closes[i] - closes[i - 1]) / closes[i - 1]
        for i in range(1, n)
        if closes[i - 1] != 0
    ]

    ema_fast = _ema_last(closes, 9)
    ema_slow = _ema_last(closes, 21)
    momentum = closes[-1] - closes[-10] if n >= 10 else 0.0
    avg_range = sum(c.high - c.low for c in candles[-RANGE_WINDOW:]) / min(n, RANGE_WINDOW)

    recent = diffs[-RSI_PERIOD:]
    gains = sum(d for d in recent if d > 0) / RSI_PERIOD
    losses = sum(-d for d in recent if d < 0) / RSI_PERIOD
    rsi = 50.0 if losses == 0 else 100.0 - 100.0 / (1.0 + gains / losses)

    volatility = statistics.stdev(returns[-VOLATILITY_WINDOW:]) if len(returns) >= VOLATILITY_WINDOW else 0.0

    return {
        "trend": 1 if ema_fast > ema_slow else -1,
        "momentum": 1 if momentum > 0 else (-1 if momentum < 0 else 0),
        "rsi": float(rsi),
        "range": float(avg_range),
        "vol": float(volatility),
    }


def _evaluate_team(team: str, features: Dict[str, float], spread_points: float) -> Tuple[str, float, str]:
    direction, confidence, reason = _HOLD, 0.50, "Pas de signal suffisamment clair"

    if team in TREND_TEAMS:
        if features["rsi"] > RSI_OVERBOUGHT or features["rsi"] < RSI_OVERSOLD:
            direction, confidence, reason = _HOLD, 0.55, "RSI en zone extrême : abstention"
        else:
            direction = _BUY if features["trend"] > 0 else _SELL
            confidence = min(0.85, 0.55 + abs(features["rsi"] - 50) / 180)
            reason = "Tendance EMA, RSI non extrême"
    elif team in MOMENTUM_TEAMS:
        score = features["momentum"]
        if score:
            direction = _BUY if score > 0 else _SELL
            confidence = 0.58
            reason = "Momentum court terme (proxy pédagogique)"
    elif team in VOLATILITY_TEAMS:
        if features["vol"] > HIGH_VOLATILITY or spread_points > HIGH_SPREAD_POINTS:
            direction, confidence, reason = _HOLD, 0.90, "Volatilité/spread à surveiller"
    elif team in GUARD_TEAMS:
        direction, confidence, reason = _HOLD, 0.60, "Données calendrier/risque non intégrées"
    elif team == "STATISTICS":
        if features["momentum"] == features["trend"]:
            direction = _BUY if features["trend"] > 0 else _SELL
            confidence, reason = 0.57, "Concordance statistique simplifiée"
    elif team == "MACHINE_LEARNING":
        direction, confidence, reason = _HOLD, 0.50, "Modèle ML non entraîné dans le MVP"
    elif team == "POSITION_MONITOR":
        direction, confidence, reason = _HOLD, 0.50, "Aucune position réelle surveillée"

    return direction, confidence, reason


def run_agents(snapshot, agent_count: int = DEFAULT_AGENT_COUNT) -> List[AgentSignal]:
    if agent_count < 1:
        raise ValueError("agent_count doit être supérieur ou égal à 1.")

    features = _features(snapshot.candles)
    team_signals = {
        team: _evaluate_team(team, features, snapshot.spread_points)
        for team in TEAM_NAMES
    }

    signals: List[AgentSignal] = []
    for agent_id in range(agent_count):
        team = TEAM_NAMES[agent_id % len(TEAM_NAMES)]
        direction, confidence, reason = team_signals[team]
        signals.append(AgentSignal(agent_id, team, direction, confidence, reason))
    return signals
