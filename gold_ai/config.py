"""Chargement, validation et sauvegarde des réglages.

Les valeurs par défaut sont embarquées dans ``config/settings.json``.
Les modifications de l'utilisateur sont enregistrées dans son dossier de
données (``%APPDATA%\\GOLD_AI_12000\\settings.json``), ce qui reste
compatible avec une installation en lecture seule (Program Files).
"""

import json
from pathlib import Path
from typing import Dict

from .paths import resource_path, user_data_dir

DEFAULT_SETTINGS: Dict[str, object] = {
    "symbol": "XAUUSD",
    "timeframe": "M1",
    "agent_count": 12000,
    "data_source": "simulation",
    "max_spread_points": 40,
    "max_risk_per_trade_pct": 0.5,
    "max_daily_loss_pct": 2.0,
    "max_drawdown_pct": 5.0,
    "max_open_positions": 2,
    "starting_balance": 1000.0,
    "simulation_only": True,
}

MIN_AGENTS = 1
MAX_AGENTS = 100_000
DATA_SOURCES = ("simulation", "mt5")


def bundled_settings_path() -> Path:
    return resource_path("config", "settings.json")


def user_settings_path() -> Path:
    return user_data_dir() / "settings.json"


def _read_json(path: Path) -> Dict[str, object]:
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    return data if isinstance(data, dict) else {}


def _bounded_int(value, default: int, low: int, high: int) -> int:
    try:
        number = int(value)
    except (TypeError, ValueError):
        return default
    return max(low, min(high, number))


def _positive_float(value, default: float) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return default
    return number if number > 0 else default


def _as_bool(value, default: bool) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        return value.strip().lower() in ("1", "true", "yes", "oui")
    return default


def normalize_settings(raw=None) -> Dict[str, object]:
    """Fusionne avec les valeurs par défaut et borne chaque paramètre."""
    source = dict(DEFAULT_SETTINGS)
    if isinstance(raw, dict):
        for key in DEFAULT_SETTINGS:
            if key in raw:
                source[key] = raw[key]

    settings = dict(source)
    settings["symbol"] = str(settings["symbol"]).strip() or DEFAULT_SETTINGS["symbol"]
    settings["timeframe"] = str(settings["timeframe"]).strip().upper() or DEFAULT_SETTINGS["timeframe"]
    settings["data_source"] = settings["data_source"] if settings["data_source"] in DATA_SOURCES else "simulation"
    settings["agent_count"] = _bounded_int(settings["agent_count"], DEFAULT_SETTINGS["agent_count"], MIN_AGENTS, MAX_AGENTS)
    settings["max_spread_points"] = _positive_float(settings["max_spread_points"], DEFAULT_SETTINGS["max_spread_points"])
    settings["max_risk_per_trade_pct"] = _positive_float(settings["max_risk_per_trade_pct"], DEFAULT_SETTINGS["max_risk_per_trade_pct"])
    settings["max_daily_loss_pct"] = _positive_float(settings["max_daily_loss_pct"], DEFAULT_SETTINGS["max_daily_loss_pct"])
    settings["max_drawdown_pct"] = _positive_float(settings["max_drawdown_pct"], DEFAULT_SETTINGS["max_drawdown_pct"])
    settings["starting_balance"] = _positive_float(settings["starting_balance"], DEFAULT_SETTINGS["starting_balance"])
    settings["max_open_positions"] = _bounded_int(settings["max_open_positions"], DEFAULT_SETTINGS["max_open_positions"], 0, 100)
    settings["simulation_only"] = _as_bool(settings["simulation_only"], True)
    return settings


def load_settings() -> Dict[str, object]:
    settings = dict(DEFAULT_SETTINGS)
    settings.update(_read_json(bundled_settings_path()))
    settings.update(_read_json(user_settings_path()))
    return normalize_settings(settings)


def save_settings(settings: dict) -> Path:
    path = user_settings_path()
    path.write_text(json.dumps(normalize_settings(settings), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path
