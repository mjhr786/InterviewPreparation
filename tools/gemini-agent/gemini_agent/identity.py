"""Provider / Gem / Skill identity persistence. Never store conversation URLs."""

from __future__ import annotations

import json
import re
from pathlib import Path
from urllib.parse import urlparse

DEFAULT_GEM_NAME = "Principal Software Architect & Interview Mentor"
# Operator 24 Nov 2026: Skills picker opens with @, not /. Used only on --surface skills.
DEFAULT_INVOKE_CHAR = "@"
# Default path inlines Docs/MENTOR-SKILL.md and skips @ invoke.
DEFAULT_KIND = "prompt"
# Operator 24 Nov 2026: Gemini web UI stalled / silent no-response. Default
# fill path is ChatGPT (chatgpt.com). Gemini remains --provider gemini.
DEFAULT_PROVIDER = "chatgpt"


def skill_slug(name: str) -> str:
    """Gemini Skills editor Name field: lowercase hyphenated id.

    Display name "Principal Software Architect & Interview Mentor" →
    "principal-software-architect-interview-mentor".
    """
    text = re.sub(r"[^a-z0-9]+", "-", (name or "").strip().lower())
    return text.strip("-")


DEFAULT_SKILL_SLUG = skill_slug(DEFAULT_GEM_NAME)


def skill_labels(name: str) -> list[str]:
    """Picker/chip labels: display name then slug, de-duplicated."""
    labels: list[str] = []
    for label in ((name or "").strip(), skill_slug(name)):
        if label and label not in labels:
            labels.append(label)
    return labels


def sanitize_gem_url(url: str) -> str | None:
    """Keep a Gem *definition* URL. Strip conversation segments.

    Accept:  https://gemini.google.com/gems/view
             https://gemini.google.com/gem/<gemId>          (no extra path)
    Reject:  https://gemini.google.com/app/<conversationId>
             https://gemini.google.com/gem/<gemId>/<convId>
    """
    if not url or not str(url).strip():
        return None
    parsed = urlparse(str(url).strip())
    host = (parsed.netloc or "").lower()
    if host.startswith("www."):
        host = host[4:]
    if host != "gemini.google.com":
        return None
    path = parsed.path.rstrip("/")
    parts = [p for p in path.split("/") if p]
    if parts == ["gems", "view"]:
        return "https://gemini.google.com/gems/view"
    if len(parts) == 2 and parts[0] == "gem":
        return f"https://gemini.google.com/gem/{parts[1]}"
    return None


def sanitize_chatgpt_url(url: str) -> str | None:
    """Keep the ChatGPT landing only. Strip conversation and GPT ids.

    Accept:  https://chatgpt.com/
             https://chatgpt.com
             https://chat.openai.com/
    Reject:  https://chatgpt.com/c/<conversationId>
             https://chatgpt.com/g/<gizmoId>
             https://chatgpt.com/gpts
    """
    if not url or not str(url).strip():
        return None
    parsed = urlparse(str(url).strip())
    host = (parsed.netloc or "").lower()
    if host.startswith("www."):
        host = host[4:]
    if host not in ("chatgpt.com", "chat.openai.com"):
        return None
    path = parsed.path.rstrip("/")
    parts = [p for p in path.split("/") if p]
    if not parts:
        return "https://chatgpt.com/"
    return None


def load_identity(path: Path) -> dict | None:
    if not path.is_file():
        return None
    data = json.loads(path.read_text(encoding="utf-8"))
    return data if isinstance(data, dict) else None


def save_identity(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    # Never persist a conversation URL even if a caller stuffed one in.
    payload = dict(data)
    payload.pop("url", None)
    payload.pop("conversation_url", None)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
