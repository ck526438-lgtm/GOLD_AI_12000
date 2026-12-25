"""Résolution des chemins de ressources et des données utilisateur.

L'application fonctionne aussi bien depuis les sources que depuis un bundle
PyInstaller (``--onedir``), où les fichiers embarqués sont extraits dans
``sys._MEIPASS`` et où le dossier d'installation peut être en lecture seule.
"""

import os
import sys
from pathlib import Path

APP_NAME = "GOLD_AI_12000"


def is_frozen() -> bool:
    return bool(getattr(sys, "frozen", False))


def resource_path(*parts: str) -> Path:
    """Chemin d'une ressource embarquée (config, icône...)."""
    if is_frozen() and hasattr(sys, "_MEIPASS"):
        base = Path(sys._MEIPASS)
    else:
        base = Path(__file__).resolve().parent.parent
    return base.joinpath(*parts)


def user_data_dir() -> Path:
    """Dossier inscriptible pour les réglages et le journal.

    Sous Windows : ``%APPDATA%\\GOLD_AI_12000``.
    Peut être surchargé via la variable d'environnement ``GOLD_AI_DATA_DIR``.
    """
    override = os.environ.get("GOLD_AI_DATA_DIR")
    if override:
        path = Path(override)
    else:
        root = os.environ.get("APPDATA") or os.environ.get("LOCALAPPDATA")
        base = Path(root) if root else Path.home() / ".local" / "share"
        path = base / APP_NAME
    path.mkdir(parents=True, exist_ok=True)
    return path
