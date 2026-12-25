import pytest

from gold_ai.models import Consensus, RiskState
from gold_ai.risk import RiskManager


@pytest.fixture
def settings():
    return {
        "simulation_only": False,
        "max_spread_points": 40,
        "max_risk_per_trade_pct": 0.5,
        "max_daily_loss_pct": 2.0,
        "max_drawdown_pct": 5.0,
        "max_open_positions": 2,
    }


def _consensus(direction="BUY"):
    return Consensus(direction, 0.8, 0.6, 0.2, 0.2, 12000, 0.6)


def _state(**overrides):
    values = dict(balance=1000.0, equity=1000.0, spread_points=20.0)
    values.update(overrides)
    return RiskState(**values)


def test_simulation_always_blocks(settings):
    settings["simulation_only"] = True
    decision = RiskManager(settings).evaluate(_consensus(), _state())
    assert decision.approved is False
    assert "simulation" in decision.reason.lower()
    assert decision.max_risk_amount == 5.0


def test_hold_consensus_is_blocked(settings):
    decision = RiskManager(settings).evaluate(_consensus("HOLD"), _state())
    assert decision.approved is False
    assert "HOLD" in decision.reason


def test_spread_above_limit_is_blocked(settings):
    decision = RiskManager(settings).evaluate(_consensus(), _state(spread_points=41))
    assert decision.approved is False
    assert "Spread" in decision.reason


def test_daily_loss_limit_is_blocked(settings):
    decision = RiskManager(settings).evaluate(_consensus(), _state(daily_loss_pct=2.0))
    assert decision.approved is False
    assert decision.max_risk_amount == 0.0


def test_drawdown_limit_is_blocked(settings):
    decision = RiskManager(settings).evaluate(_consensus(), _state(drawdown_pct=5.0))
    assert decision.approved is False
    assert decision.max_risk_amount == 0.0


def test_max_open_positions_is_blocked(settings):
    decision = RiskManager(settings).evaluate(_consensus(), _state(open_positions=2))
    assert decision.approved is False
    assert decision.max_risk_amount == 0.0


def test_clear_signal_is_approved_outside_simulation(settings):
    decision = RiskManager(settings).evaluate(_consensus(), _state())
    assert decision.approved is True
    assert decision.max_risk_amount == 5.0
