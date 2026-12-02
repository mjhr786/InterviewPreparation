"""Port of scripts/ingest.ts question/topic parsing. Do not shell out to Node."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

NUMBER_FIXES = {783: 283, 390: 300, 391: 301, 392: 302, 393: 303, 394: 304}
QUESTION_RE = re.compile(r"^Q?\s*(\d+)\s*\.\s*(.*)$", re.I)
# JS /[?.]$/ — title is incomplete until it ends with ? or .
TITLE_COMPLETE_RE = re.compile(r"[?.]$")


@dataclass(frozen=True)
class RawQuestion:
    number: int
    title: str
    topic_title: str
    topic_id: str
    order: int
    id: str


@dataclass(frozen=True)
class ParsedSection:
    section_id: str
    topics: list[tuple[str, str, int]]  # id, title, order
    questions: list[RawQuestion]
    warnings: list[str] = field(default_factory=list)


def slug(s: str) -> str:
    """Match ingest.ts: toLowerCase, c#→csharp, [^a-z0-9]+→-, trim hyphens."""
    s = s.lower().replace("c#", "csharp")
    s = re.sub(r"[^a-z0-9]+", "-", s)
    return s.strip("-")


def pad(n: int) -> str:
    return f"{n:03d}"


def section_prefix(section_id: str) -> str:
    m = re.search(r"\d+$", section_id)
    return "s" + (m.group(0) if m else section_id)


def id_of(section_id: str, n: int) -> str:
    return f"{section_prefix(section_id)}-q{pad(n)}"


def filename_for(n: int) -> str:
    return f"q{pad(n)}.md"


def load_aliases(root: Path, section_id: str) -> dict[str, int]:
    path = root / "content" / section_id / "aliases.json"
    if not path.is_file():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    out: dict[str, int] = {}
    for key, val in data.items():
        if key == "_comment":
            continue
        out[str(key)] = int(val)
    return out


def parse_docs(path: Path, section_id: str) -> ParsedSection:
    text = path.read_text(encoding="utf-8")
    lines = re.split(r"\r?\n", text)

    topics_raw: list[tuple[str, str]] = []  # id, title
    questions_acc: list[dict] = []
    warnings: list[str] = []
    current: dict | None = None
    topic = ""

    for line_raw in lines:
        line = line_raw.strip()
        if not line:
            continue
        m = QUESTION_RE.match(line)
        if m:
            n = int(m.group(1))
            if section_id == "section1" and n in NUMBER_FIXES:
                warnings.append(f"number {n} corrected to {NUMBER_FIXES[n]}")
                n = NUMBER_FIXES[n]
            current = {
                "number": n,
                "title": m.group(2).strip(),
                "topic": topic,
            }
            questions_acc.append(current)
        elif current is not None and not TITLE_COMPLETE_RE.search(current["title"]):
            current["title"] += " " + line
            warnings.append(f"Q{current['number']}: joined wrapped line")
        else:
            topic = line
            topics_raw.append((slug(topic), topic))

    seen: set[int] = set()
    for q in questions_acc:
        if q["number"] in seen:
            warnings.append(f"DUPLICATE NUMBER {q['number']}")
        seen.add(q["number"])
        q["title"] = re.sub(r"\s+", " ", q["title"]).replace("\u2019", "'")

    topics: list[tuple[str, str, int]] = [
        (tid, title, i + 1) for i, (tid, title) in enumerate(topics_raw)
    ]

    order_in_topic: dict[str, int] = {}
    questions: list[RawQuestion] = []
    for q in questions_acc:
        t_id = slug(q["topic"])
        order = order_in_topic.get(t_id, 0) + 1
        order_in_topic[t_id] = order
        questions.append(
            RawQuestion(
                number=q["number"],
                title=q["title"],
                topic_title=q["topic"],
                topic_id=t_id,
                order=order,
                id=id_of(section_id, q["number"]),
            )
        )

    return ParsedSection(
        section_id=section_id,
        topics=topics,
        questions=questions,
        warnings=warnings,
    )
