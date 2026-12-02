"""Repo-root discovery. Never assume the CWD is the repo root."""

from __future__ import annotations

from pathlib import Path


def agent_root() -> Path:
    """tools/gemini-agent/ (parent of the gemini_agent package)."""
    return Path(__file__).resolve().parent.parent


def repo_root() -> Path:
    """Walk up until a directory contains both package.json and Docs/."""
    start = Path(__file__).resolve().parent
    for path in (start, *start.parents):
        if (path / "package.json").is_file() and (path / "Docs").is_dir():
            return path
    raise FileNotFoundError(
        "Could not find repo root (directory with package.json and Docs/) "
        f"walking up from {start}"
    )


def content_dir(section_id: str) -> Path:
    return repo_root() / "content" / section_id


def docs_section(section_id: str) -> Path:
    return repo_root() / "Docs" / f"{section_id}.md"


def content_guide() -> Path:
    return repo_root() / "Docs" / "CONTENT-GUIDE.md"


def mentor_skill() -> Path:
    return repo_root() / "Docs" / "MENTOR-SKILL.md"


def identity_path() -> Path:
    return agent_root() / ".gem-identity"


def user_data_dir() -> Path:
    """Dedicated Chrome profile. Chrome 136+ refuses DevTools on the everyday profile."""
    return agent_root() / ".user-data"


def logs_dir() -> Path:
    return agent_root() / "logs"


def debug_dir() -> Path:
    return logs_dir() / "debug"


def raw_dir() -> Path:
    return logs_dir() / "raw"
