from gold_ai.config import load_settings
from gold_ai.engine import build_journal_record, run_analysis


def test_run_analysis_simulation(tmp_path, monkeypatch):
    monkeypatch.setenv("GOLD_AI_DATA_DIR", str(tmp_path))
    settings = load_settings()
    result = run_analysis(settings)

    assert result.market.symbol == "XAUUSD"
    assert result.consensus.participation == 12000
    assert result.consensus.direction in ("BUY", "SELL", "HOLD")
    assert len(result.teams) == 13
    assert sum(team.count for team in result.teams) == 12000
    assert result.risk.approved is False
    assert "simulation" in result.risk.reason.lower()


def test_journal_record_contains_required_fields(tmp_path, monkeypatch):
    monkeypatch.setenv("GOLD_AI_DATA_DIR", str(tmp_path))
    settings = load_settings()
    result = run_analysis(settings)
    record = build_journal_record(result, settings)

    assert record["agents"] == 12000
    assert record["simulation_only"] is True
    assert record["consensus"]["direction"] == result.consensus.direction
    assert record["risk"]["approved"] is False
    assert record["price"] == result.market.price
