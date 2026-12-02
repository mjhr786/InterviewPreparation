"""JSONL run log. Never cookies, clipboard, or profile paths."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

FORBIDDEN_KEYS = {
    "cookie",
    "cookies",
    "sid",
    "hsid",
    "authorization",
    "clipboard",
    "user_data",
    "user-data",
    "profile",
}


class JsonlLog:
    def __init__(self, path: Path) -> None:
        self.path = path
        path.parent.mkdir(parents=True, exist_ok=True)

    def write(self, event: str, **fields: object) -> None:
        for key in list(fields):
            if key.lower() in FORBIDDEN_KEYS:
                fields.pop(key)
        row = {
            "ts": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "event": event,
            **fields,
        }
        with self.path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
