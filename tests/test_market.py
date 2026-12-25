import pytest

from gold_ai.market import simulated_market


def test_simulated_market_is_deterministic():
    first = simulated_market(seed=7)
    second = simulated_market(seed=7)
    assert first.price == second.price
    assert [c.close for c in first.candles] == [c.close for c in second.candles]


def test_simulated_market_shape_and_invariants():
    market = simulated_market("XAUUSD", "M1", n=250)
    assert market.symbol == "XAUUSD"
    assert market.timeframe == "M1"
    assert len(market.candles) == 250
    assert market.price == market.candles[-1].close
    assert market.spread_points == 18.0
    for candle in market.candles:
        assert candle.high >= max(candle.open, candle.close)
        assert candle.low <= min(candle.open, candle.close)
        assert candle.volume >= 0


def test_simulated_market_rejects_short_history():
    with pytest.raises(ValueError):
        simulated_market(n=10)
