import json

from gold_ai.config import bundled_settings_path, load_settings, normalize_settings, save_settings


def test_bundled_settings_file_exists():
    path = bundled_settings_path()
    assert path.exists()
    assert "simulation_only" in json.loads(path.read_text(encoding="utf-8"))


def test_defaults_without_user_file(tmp_path, monkeypatch):
    monkeypatch.setenv("GOLD_AI_DATA_DIR", str(tmp_path))
    settings = load_settings()
    assert settings["data_source"] == "simulation"
    assert settings["agent_count"] == 12000
    assert settings["simulation_only"] is True


def test_save_and_reload_override(tmp_path, monkeypatch):
    monkeypatch.setenv("GOLD_AI_DATA_DIR", str(tmp_path))
    settings = load_settings()
    settings["data_source"] = "mt5"
    settings["agent_count"] = 500
    path = save_settings(settings)
    assert path == tmp_path / "settings.json"
    reloaded = load_settings()
    assert reloaded["data_source"] == "mt5"
    assert reloaded["agent_count"] == 500


def test_invalid_values_are_sanitized():
    settings = normalize_settings({
        "data_source": "inconnu",
        "agent_count": -10,
        "max_spread_points": "abc",
        "simulation_only": "oui",
    })
    assert settings["data_source"] == "simulation"
    assert settings["agent_count"] == 1
    assert settings["max_spread_points"] == 40
    assert settings["simulation_only"] is True
