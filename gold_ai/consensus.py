"""Consensus pondéré BUY / SELL / HOLD à partir des signaux d'agents."""

from collections import defaultdict
from typing import Iterable

from .models import AgentSignal, Consensus

MIN_PARTICIPATION = 100
MAJORITY_THRESHOLD = 0.55
DIRECTIONS = ("BUY", "SELL", "HOLD")


def build_consensus(signals: Iterable[AgentSignal], min_participation: int = MIN_PARTICIPATION) -> Consensus:
    signals = list(signals)
    scores = defaultdict(float)
    counts = defaultdict(int)
    for signal in signals:
        scores[signal.direction] += max(0.0, min(1.0, signal.confidence))
        counts[signal.direction] += 1

    total = sum(scores.values()) or 1.0
    leader = max(DIRECTIONS, key=lambda direction: scores[direction])
    ordered = sorted(scores.values(), reverse=True)
    agreement = ordered[0] / total

    direction = leader
    if len(signals) < min_participation or leader == "HOLD" or agreement < MAJORITY_THRESHOLD:
        direction = "HOLD"

    confidence = scores[direction] / counts[direction] if counts[direction] else 0.0

    return Consensus(
        direction,
        round(confidence, 4),
        round(scores["BUY"] / total, 4),
        round(scores["SELL"] / total, 4),
        round(scores["HOLD"] / total, 4),
        len(signals),
        round(agreement, 4),
    )
