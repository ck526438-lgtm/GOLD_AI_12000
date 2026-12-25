from gold_ai.agents import TEAM_NAMES, run_agents
from gold_ai.market import MarketSnapshot, simulated_market
from gold_ai.models import Candle


def _snapshot(closes, spread=10.0):
    candles = [Candle(c, c + 0.5, c - 0.5, c) for c in closes]
    return MarketSnapshot("TEST", "M1", closes[-1], spread, candles)


def test_thirteen_teams_and_twelve_thousand_agents():
    signals = run_agents(simulated_market(), 12000)
    assert len(signals) == 12000
    assert len(TEAM_NAMES) == 13
    assert {s.team for s in signals} == set(TEAM_NAMES)
    assert all(s.direction in ("BUY", "SELL", "HOLD") for s in signals)
    assert all(0.0 <= s.confidence <= 1.0 for s in signals)
    counts = [sum(1 for s in signals if s.team == team) for team in TEAM_NAMES]
    assert min(counts) == 923
    assert sum(counts) == 12000


def test_run_agents_is_deterministic():
    market = simulated_market()
    assert run_agents(market) == run_agents(market)


def test_uptrend_generates_buy_for_trend_teams():
    market = _snapshot([100 + i * 0.5 for i in range(80)])
    by_team = {s.team: s for s in run_agents(market, 13)}
    for team in ("TECHNICAL", "INDICATORS", "MULTI_TIMEFRAME"):
        assert by_team[team].direction == "BUY"


def test_downtrend_generates_sell_for_momentum_teams():
    market = _snapshot([140 - i * 0.5 for i in range(80)])
    by_team = {s.team: s for s in run_agents(market, 13)}
    for team in ("PRICE_ACTION", "SCALPING", "SMC"):
        assert by_team[team].direction == "SELL"


def test_guard_and_ml_teams_stay_on_hold():
    by_team = {s.team: s for s in run_agents(simulated_market(), 13)}
    for team in ("NEWS_GUARD", "RISK_ANALYSIS", "MACHINE_LEARNING", "POSITION_MONITOR"):
        assert by_team[team].direction == "HOLD"


def test_high_spread_triggers_volatility_warning():
    market = _snapshot([100 + i * 0.5 for i in range(80)], spread=50.0)
    by_team = {s.team: s for s in run_agents(market, 13)}
    for team in ("VOLATILITY", "ANOMALY"):
        assert by_team[team].direction == "HOLD"
        assert by_team[team].confidence == 0.90


def test_agent_count_must_be_positive():
    try:
        run_agents(simulated_market(), 0)
    except ValueError:
        return
    raise AssertionError("agent_count=0 doit lever ValueError")
