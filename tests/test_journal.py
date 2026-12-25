import json

from gold_ai.journal import Journal


def test_journal_appends_json_lines(tmp_path):
    journal = Journal(tmp_path / "logs" / "decisions.jsonl")
    journal.write({"symbol": "XAUUSD", "price": 2650.0})
    journal.write({"symbol": "XAUUSD", "price": 2651.0})

    lines = journal.path.read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == 2
    first = json.loads(lines[0])
    assert first["symbol"] == "XAUUSD"
    assert first["price"] == 2650.0
    assert "timestamp" in first
