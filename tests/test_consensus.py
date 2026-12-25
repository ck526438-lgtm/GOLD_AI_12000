from gold_ai.consensus import build_consensus
from gold_ai.models import AgentSignal


def _sig(direction, confidence, agent_id=0, team="A"):
    return AgentSignal(agent_id, team, direction, confidence, "test")


def test_consensus_hold_on_tie():
    signals = [
        AgentSignal(1, "A", "BUY", .8, "test"),
        AgentSignal(2, "B", "SELL", .8, "test"),
    ]
    result = build_consensus(signals, min_participation=1)
    assert result.direction == "HOLD"
    assert result.agreement == 0.5
    assert result.confidence == 0.0


def test_consensus_majority_buy():
    signals = [
        _sig("BUY", 0.8, 1),
        _sig("BUY", 0.8, 2),
        _sig("SELL", 0.6, 3),
    ]
    result = build_consensus(signals, min_participation=1)
    assert result.direction == "BUY"
    assert result.confidence == 0.8
    assert result.agreement == round(1.6 / 2.2, 4)
    assert result.buy_score == round(1.6 / 2.2, 4)
    assert result.participation == 3


def test_low_agreement_forces_hold():
    signals = [_sig("BUY", 0.9), _sig("SELL", 0.85), _sig("HOLD", 0.2)]
    result = build_consensus(signals, min_participation=1)
    assert result.direction == "HOLD"
    assert result.agreement < 0.55
    assert result.confidence == 0.2


def test_insufficient_participation_forces_hold():
    signals = [_sig("BUY", 0.9) for _ in range(10)]
    result = build_consensus(signals, min_participation=100)
    assert result.direction == "HOLD"
    assert result.participation == 10


def test_hold_dominant_keeps_hold_with_confidence():
    signals = [_sig("HOLD", 0.7)] * 5 + [_sig("BUY", 0.6)] * 2
    result = build_consensus(signals, min_participation=1)
    assert result.direction == "HOLD"
    assert result.confidence == 0.7
    assert result.agreement == round(3.5 / 4.7, 4)
    assert result.participation == 7
