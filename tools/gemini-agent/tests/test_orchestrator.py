import json
from argparse import Namespace
from pathlib import Path

import inspect

from gemini_agent import orchestrator, paths
from gemini_agent.locators import LocatorError
from gemini_agent.parser import ParsedSection, RawQuestion
from gemini_agent.writer import parse_markdown, write_answer

GOOD = (Path(__file__).parent / "fixtures" / "gemini_good.md").read_text(encoding="utf-8")
MISSING = (Path(__file__).parent / "fixtures" / "gemini_missing_heading.md").read_text(
    encoding="utf-8"
)


def _parsed() -> ParsedSection:
    q1 = RawQuestion(
        number=1,
        title="What is .NET Core?",
        topic_title=".NET Core Introduction",
        topic_id="net-core-introduction",
        order=1,
        id="s2-q001",
    )
    q2 = RawQuestion(
        number=2,
        title="Why ASP.NET Core?",
        topic_title=".NET Core Introduction",
        topic_id="net-core-introduction",
        order=2,
        id="s2-q002",
    )
    q3 = RawQuestion(
        number=3,
        title="Key features?",
        topic_title=".NET Core Introduction",
        topic_id="net-core-introduction",
        order=3,
        id="s2-q003",
    )
    return ParsedSection(
        section_id="section2",
        topics=[("net-core-introduction", ".NET Core Introduction", 1)],
        questions=[q1, q2, q3],
        warnings=[],
    )


def _args(**overrides) -> Namespace:
    base = dict(
        section_title="ASP.NET Core",
        section_description="ASP.NET Core questions.",
        section_order=2,
        start=1,
        end=3,
        probe=False,
        abort_after=3,
        delay=(0.0, 0.0),
        validate=False,
        check_code=False,
        browser="chrome",
        headless=False,
        account="auto",
        surface="auto",
        gem_name="Principal Software Architect & Interview Mentor",
        gem_url=None,
        timeout=180.0,
        wrap_whole_doc=False,
        cdp_url="http://127.0.0.1:9222",
        provider="chatgpt",
    )
    base.update(overrides)
    return Namespace(**base)


def _repo(tmp_path: Path, monkeypatch) -> Path:
    (tmp_path / "package.json").write_text("{}\n", encoding="utf-8")
    docs = tmp_path / "Docs"
    docs.mkdir()
    (docs / "CONTENT-GUIDE.md").write_text(
        "# Answer writing guide\n\n## Priorities (in order)\n\n1. Correct.\n",
        encoding="utf-8",
    )
    (docs / "MENTOR-SKILL.md").write_text(
        "# Mentor\n\n## Role\n\nYou are a Principal Software Architect.\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(paths, "repo_root", lambda: tmp_path)
    monkeypatch.setattr(paths, "raw_dir", lambda: tmp_path / "raw")
    monkeypatch.setattr(paths, "logs_dir", lambda: tmp_path / "logs")
    monkeypatch.setattr(paths, "debug_dir", lambda: tmp_path / "debug")
    return tmp_path


def test_skip_done_and_alias(tmp_path, monkeypatch):
    root = _repo(tmp_path, monkeypatch)
    parsed = _parsed()
    q1 = parsed.questions[0]
    path = root / "content" / "section2" / q1.topic_id / "q001.md"
    write_answer(
        path,
        {"id": q1.id, "number": 1, "title": q1.title, "order": 1},
        "medium",
        ["aspnet-core", "hosting"],
        "done",
        GOOD[GOOD.find("## Short answer") :],
    )
    aliases = {"2": 1}
    alias_file = root / "content" / "section2" / "aliases.json"
    alias_file.write_text('{"2": 1}\n', encoding="utf-8")

    session = orchestrator.FakeSession(responses=[GOOD])
    code = orchestrator.run_batch(_args(), parsed, session=session)
    assert code in (0, 2)
    # Q1 skipped done; Q2 alias; Q3 written from GOOD
    assert session.chats == 1
    data, _ = parse_markdown(
        (root / "content" / "section2" / "net-core-introduction" / "q002.md").read_text(
            encoding="utf-8"
        )
    )
    assert data.get("aliasOf") == "s2-q001"


def test_prepare_section_auto_maps_new_section(tmp_path, monkeypatch):
    root = _repo(tmp_path, monkeypatch)
    q1 = RawQuestion(
        number=1,
        title="What is EF Core?",
        topic_title="EF Core",
        topic_id="ef-core",
        order=1,
        id="s19-q001",
    )
    parsed = ParsedSection(
        section_id="section19",
        topics=[("ef-core", "EF Core", 1)],
        questions=[q1],
        warnings=[],
    )
    orchestrator.prepare_section(
        _args(section_title=None, section_description=None, section_order=None),
        parsed,
    )
    data = json.loads(
        (root / "content" / "section19" / "_section.json").read_text(encoding="utf-8")
    )
    assert data["id"] == "section19"
    assert data["title"] == "Section 19"
    assert data["order"] == 19
    assert data["description"] == "EF Core."
    topic = json.loads(
        (root / "content" / "section19" / "ef-core" / "_topic.json").read_text(
            encoding="utf-8"
        )
    )
    assert topic["title"] == "EF Core"


def test_run_batch_uses_provider_factory():
    src = inspect.getsource(orchestrator.run_batch)
    assert "make_session(args, log=log)" in src
    assert "GeminiSession(" not in src


REMAINDER_PITFALLS = """## Pitfalls

- Blocking on `.Result` or `.Wait()` inside ASP.NET Core request threads starves the pool.
"""


def test_draft_on_structure_fail(tmp_path, monkeypatch):
    root = _repo(tmp_path, monkeypatch)
    parsed = _parsed()
    session = orchestrator.FakeSession(responses=[MISSING, MISSING])
    code = orchestrator.run_batch(_args(start=1, end=1), parsed, session=session)
    assert code == 2
    data, body = parse_markdown(
        (root / "content" / "section2" / "net-core-introduction" / "q001.md").read_text(
            encoding="utf-8"
        )
    )
    assert data["status"] == "draft"
    assert "## Short answer" in body
    assert data["title"] == "What is .NET Core?"


def test_repair_stitches_remainder_to_done(tmp_path, monkeypatch):
    root = _repo(tmp_path, monkeypatch)
    parsed = _parsed()
    session = orchestrator.FakeSession(responses=[MISSING, REMAINDER_PITFALLS])
    code = orchestrator.run_batch(_args(start=1, end=1), parsed, session=session)
    assert code == 0
    data, body = parse_markdown(
        (root / "content" / "section2" / "net-core-introduction" / "q001.md").read_text(
            encoding="utf-8"
        )
    )
    assert data["status"] == "done"
    assert "## Pitfalls" in body
    assert "## Short answer" in body
    assert session.sends == 2
    assert "Continue from where you stopped" in session.last_prompt
    assert "Re-emit the FULL document" not in session.last_prompt


def test_start_end_sends_only_that_question(tmp_path, monkeypatch):
    _repo(tmp_path, monkeypatch)
    parsed = _parsed()
    session = orchestrator.FakeSession(responses=[GOOD])
    orchestrator.run_batch(_args(start=3, end=3), parsed, session=session)
    assert session.sends == 1
    assert session.chats == 1
    assert "Question 3:" in session.last_prompt
    assert "Question 1:" not in session.last_prompt
    assert "q001.md" not in session.last_prompt
    assert "BEGIN MENTOR ROLE" in session.last_prompt
    assert "Principal Software Architect" in session.last_prompt


def test_abort_after_three_ui_failures(tmp_path, monkeypatch):
    _repo(tmp_path, monkeypatch)
    parsed = _parsed()
    session = orchestrator.FakeSession(
        responses=[
            LocatorError("SKILL_CHIP", ["chip"]),
            LocatorError("SKILL_CHIP", ["chip"]),
            LocatorError("SKILL_CHIP", ["chip"]),
        ]
    )
    code = orchestrator.run_batch(_args(abort_after=3), parsed, session=session)
    assert code == 3


def test_unexpected_extract_error_continues_batch(tmp_path, monkeypatch):
    root = _repo(tmp_path, monkeypatch)
    parsed = _parsed()
    real_clean = orchestrator.extract.clean
    calls = {"n": 0}

    def boom(text):
        calls["n"] += 1
        if calls["n"] == 1:
            raise RuntimeError("yaml boom")
        return real_clean(text)

    monkeypatch.setattr(orchestrator.extract, "clean", boom)
    session = orchestrator.FakeSession(responses=[GOOD, GOOD])
    code = orchestrator.run_batch(_args(start=1, end=2), parsed, session=session)
    assert code == 2
    data1, _ = parse_markdown(
        (root / "content" / "section2" / "net-core-introduction" / "q001.md").read_text(
            encoding="utf-8"
        )
    )
    assert data1["status"] == "todo"
    data2, body2 = parse_markdown(
        (root / "content" / "section2" / "net-core-introduction" / "q002.md").read_text(
            encoding="utf-8"
        )
    )
    assert data2["status"] == "done"
    assert "## Short answer" in body2
    assert session.sends == 2


def test_base_title_wins_on_retry(tmp_path, monkeypatch):
    root = _repo(tmp_path, monkeypatch)
    parsed = _parsed()
    path = root / "content" / "section2" / "net-core-introduction" / "q001.md"
    write_answer(
        path,
        {"id": "s2-q001", "number": 1, "title": "stale title", "order": 1},
        "easy",
        ["old", "tags"],
        "draft",
        "## Short answer\n\nstale\n",
    )
    session = orchestrator.FakeSession(responses=[GOOD])
    orchestrator.run_batch(_args(start=1, end=1), parsed, session=session)
    data, body = parse_markdown(path.read_text(encoding="utf-8"))
    assert data["title"] == "What is .NET Core?"
    assert data["status"] == "done"
    assert "stale title" not in path.read_text(encoding="utf-8")
    assert not list(path.parent.glob("*.tmp"))
