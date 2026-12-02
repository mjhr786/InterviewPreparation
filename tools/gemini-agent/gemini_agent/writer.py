"""Ingest-compatible markdown writer: explicit YAML, atomic replace."""

from __future__ import annotations

import json
import os
import re
from pathlib import Path

import yaml



FM_RE = re.compile(r"^---\n([\s\S]*?)\n---\n?([\s\S]*)$")
DIFFICULTIES = {"easy", "medium", "hard"}
TAG_RE = re.compile(r"^[a-z0-9-]+$")
FM_KEYS = ("id", "number", "title", "order", "aliasOf", "difficulty", "tags", "status")


def parse_markdown(raw: str) -> tuple[dict, str]:
    text = raw.replace("\ufeff", "").replace("\r\n", "\n")
    m = FM_RE.match(text)
    if not m:
        return {}, text
    data = yaml.safe_load(m.group(1)) or {}
    if not isinstance(data, dict):
        data = {}
    body = re.sub(r"^\n+", "", m.group(2))
    return data, body


def _yaml_scalar(value: object) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int) and not isinstance(value, bool):
        return str(value)
    s = str(value)
    needs_quotes = (
        s == ""
        or s.strip() != s
        or s[0] in "-?:{}[]&*!|>%@`"
        or ": " in s
        or "#" in s
        or s in ("true", "false", "null", "True", "False", "None")
    )
    if needs_quotes:
        return json.dumps(s, ensure_ascii=False)
    return s


def emit_frontmatter(data: dict) -> str:
    lines = ["---"]
    for key in FM_KEYS:
        if key not in data:
            continue
        if key == "aliasOf" and not data[key]:
            continue
        val = data[key]
        if key == "tags":
            tags = list(val or [])
            if not tags:
                lines.append("tags: []")
            else:
                lines.append("tags:")
                for tag in tags:
                    lines.append(f"  - {tag}")
            continue
        lines.append(f"{key}: {_yaml_scalar(val)}")
    lines.append("---")
    return "\n".join(lines)


def stringify_markdown(data: dict, body: str) -> str:
    return f"{emit_frontmatter(data)}\n\n{body.strip()}\n"


def normalize_difficulty(value: object) -> str:
    s = str(value or "").strip().lower()
    return s if s in DIFFICULTIES else "medium"


def normalize_tags(tags: object) -> list[str]:
    if not tags:
        return []
    if isinstance(tags, str):
        tags = [t.strip() for t in tags.split(",")]
    out: list[str] = []
    for t in tags:
        s = str(t).strip().lower()
        if TAG_RE.match(s) and s not in out:
            out.append(s)
    if len(out) < 2 or len(out) > 4:
        return []
    return out[:4]


def should_skip(path: Path) -> str | None:
    if not path.is_file():
        return None
    data, body = parse_markdown(path.read_text(encoding="utf-8"))
    if data.get("aliasOf"):
        return "alias"
    if data.get("status") == "done" and body.strip():
        return "done"
    return None


def write_topic_json(
    root: Path, section_id: str, topic_id: str, title: str, order: int
) -> None:
    directory = root / "content" / section_id / topic_id
    directory.mkdir(parents=True, exist_ok=True)
    payload = {"id": topic_id, "title": title, "order": order}
    (directory / "_topic.json").write_text(
        json.dumps(payload, indent=2) + "\n", encoding="utf-8"
    )


def ensure_section_json(root: Path, meta: dict) -> None:
    """Create content/<id>/_section.json only if missing. Never overwrite."""
    path = root / "content" / meta["id"] / "_section.json"
    if path.is_file():
        return
    filled = dict(meta)
    if not filled.get("title"):
        from gemini_agent.section_meta import resolve_meta

        filled = resolve_meta(
            str(filled.get("id") or ""),
            title=filled.get("title"),
            description=filled.get("description"),
            order=filled.get("order"),
        )
    if not filled.get("title"):
        raise ValueError(
            f"Unknown section {filled.get('id')!r}: pass --section-title "
            "(and optionally --section-description / --section-order)"
        )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(filled, indent=2) + "\n", encoding="utf-8")


def write_answer(
    path: Path,
    base: dict,
    difficulty: str,
    tags: list[str],
    status: str,
    body: str,
) -> None:
    """Crash-safe write. Parser `base` always wins for id/number/title/order."""
    if status == "todo" and body.strip():
        raise ValueError("refusing to write status=todo with a non-empty body")

    existing_fm: dict = {}
    if path.is_file():
        existing_fm, _existing_body = parse_markdown(
            path.read_text(encoding="utf-8")
        )

    merged = {**existing_fm, **base}
    merged.pop("reviewed", None)
    if not base.get("aliasOf"):
        merged.pop("aliasOf", None)
    merged["difficulty"] = normalize_difficulty(difficulty)
    merged["tags"] = list(tags)
    merged["status"] = status

    text = stringify_markdown(merged, body if status != "todo" else "")
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8", newline="\n")
    try:
        os.replace(tmp, path)
    except OSError:
        # Leave tmp next to the target so the operator can recover.
        raise
