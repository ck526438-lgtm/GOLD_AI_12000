"""Journal JSONL des décisions, stocké dans le dossier de données utilisateur."""

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from .paths import user_data_dir


class Journal:
    def __init__(self, path: Optional[Path] = None):
        self.path = Path(path) if path is not None else user_data_dir() / "logs" / "decisions.jsonl"
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def write(self, record: dict) -> Path:
        payload = {"timestamp": datetime.now(timezone.utc).isoformat(), **record}
        with self.path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(payload, ensure_ascii=False) + "\n")
        return self.path
