from pathlib import Path

import pytest

from gemini_agent.section_meta import can_write_section_json, resolve_meta
from gemini_agent.writer import (
    emit_frontmatter,
    parse_markdown,
    should_skip,
    stringify_markdown,
    write_answer,
    ensure_section_json,
)


def test_empty_tags_flow_style():
    text = emit_frontmatter(
        {
            "id": "s2-q001",
            "number": 1,
            "title": "What is .NET Core?",
            "order": 1,
            "difficulty": "medium",
            "tags": [],
            "status": "todo",
        }
    )
    assert "tags: []" in text
    assert "tags:\n" not in text + "\n" or "tags: []" in text


def test_block_tags_and_field_order():
    text = emit_frontmatter(
        {
            "id": "s1-q001",
            "number": 1,
            "title": "What is OOP?",
            "order": 1,
            "difficulty": "easy",
            "tags": ["oop", "fundamentals"],
            "status": "done",
        }
    )
    lines = text.splitlines()
    assert lines[0] == "---"
    assert lines[1].startswith("id:")
    assert "tags:" in lines
    assert "  - oop" in lines
    assert "  - fundamentals" in lines
    assert "reviewed" not in text


def test_should_skip_done_and_alias(tmp_path: Path):
    done = tmp_path / "q001.md"
    write_answer(
        done,
        {"id": "s2-q001", "number": 1, "title": "T", "order": 1},
        "medium",
        ["aspnet-core", "hosting"],
        "done",
        "## Short answer\n\nBody.\n",
    )
    assert should_skip(done) == "done"

    empty_done = tmp_path / "q002.md"
    write_answer(
        empty_done,
        {"id": "s2-q002", "number": 2, "title": "T", "order": 2},
        "medium",
        [],
        "done",
        "",
    )
    assert should_skip(empty_done) is None

    alias = tmp_path / "q003.md"
    write_answer(
        alias,
        {
            "id": "s2-q003",
            "number": 3,
            "title": "T",
            "order": 3,
            "aliasOf": "s2-q001",
        },
        "medium",
        [],
        "done",
        "",
    )
    assert should_skip(alias) == "alias"
    raw = alias.read_text(encoding="utf-8")
    assert "aliasOf: s2-q001" in raw
    assert "tags: []" in raw


def test_base_wins_on_rewrite(tmp_path: Path):
    path = tmp_path / "q001.md"
    write_answer(
        path,
        {"id": "s2-q001", "number": 1, "title": "Old title", "order": 1},
        "easy",
        ["a", "b"],
        "draft",
        "## Short answer\n\nHi.\n",
    )
    write_answer(
        path,
        {"id": "s2-q001", "number": 1, "title": "New title from Docs", "order": 1},
        "hard",
        ["jwt", "auth"],
        "done",
        "## Short answer\n\nUpdated.\n",
    )
    data, body = parse_markdown(path.read_text(encoding="utf-8"))
    assert data["title"] == "New title from Docs"
    assert data["difficulty"] == "hard"
    assert "reviewed" not in data
    assert "Updated" in body


def test_refuses_todo_with_body(tmp_path: Path):
    path = tmp_path / "q001.md"
    with pytest.raises(ValueError, match="todo"):
        write_answer(
            path,
            {"id": "s2-q001", "number": 1, "title": "T", "order": 1},
            "medium",
            [],
            "todo",
            "not empty",
        )


def test_section1_meta_is_known():
    meta = resolve_meta("section1")
    assert meta["id"] == "section1"
    assert meta["title"] == "C# & .NET Fundamentals"
    assert meta["order"] == 1
    assert "CLR" in meta["description"]
    assert can_write_section_json(meta)


def test_section2_meta_is_known():
    meta = resolve_meta("section2")
    assert meta["id"] == "section2"
    assert meta["title"] == "ASP.NET Core"
    assert meta["order"] == 3
    assert "Minimal APIs" in meta["description"]
    assert can_write_section_json(meta)


def test_section3_meta_is_known():
    meta = resolve_meta("section3")
    assert meta["id"] == "section3"
    assert meta["title"] == "ASP.NET MVC"
    assert meta["order"] == 5
    assert "MVC architecture" in meta["description"]
    assert "Web API" in meta["description"]
    assert can_write_section_json(meta)


def test_section4_meta_is_known():
    meta = resolve_meta("section4")
    assert meta["id"] == "section4"
    assert meta["title"] == "LINQ"
    assert meta["order"] == 2
    assert "IEnumerable vs IQueryable" in meta["description"]
    assert can_write_section_json(meta)


def test_section5_meta_is_known():
    meta = resolve_meta("section5")
    assert meta["id"] == "section5"
    assert meta["title"] == "SQL Server"
    assert meta["order"] == 6
    assert "indexes" in meta["description"]
    assert can_write_section_json(meta)


def test_section6_meta_is_known():
    meta = resolve_meta("section6")
    assert meta["id"] == "section6"
    assert meta["title"] == "Design Patterns"
    assert meta["order"] == 10
    assert "GoF" in meta["description"]
    assert can_write_section_json(meta)


def test_section7_meta_is_known():
    meta = resolve_meta("section7")
    assert meta["id"] == "section7"
    assert meta["title"] == "Performance"
    assert meta["order"] == 16
    assert "profiling" in meta["description"]
    assert can_write_section_json(meta)


def test_section8_meta_is_known():
    meta = resolve_meta("section8")
    assert meta["id"] == "section8"
    assert meta["title"] == "Angular"
    assert meta["order"] == 9
    assert "signals" in meta["description"]
    assert "ControlValueAccessor" in meta["description"]
    assert can_write_section_json(meta)


def test_section9_meta_is_known():
    meta = resolve_meta("section9")
    assert meta["id"] == "section9"
    assert meta["title"] == "Microservices"
    assert meta["order"] == 13
    assert "sagas" in meta["description"]
    assert "transactional outbox" in meta["description"]
    assert "Debezium" in meta["description"]
    assert can_write_section_json(meta)


def test_section10_meta_is_known():
    meta = resolve_meta("section10")
    assert meta["id"] == "section10"
    assert meta["title"] == "Microservices Design Patterns"
    assert meta["order"] == 14
    assert "claim check" in meta["description"]
    assert "Try-Confirm-Cancel" in meta["description"]
    assert "anti-corruption layer" in meta["description"]
    assert "bulkhead" in meta["description"]
    assert can_write_section_json(meta)


def test_section11_meta_is_known():
    meta = resolve_meta("section11")
    assert meta["id"] == "section11"
    assert meta["title"] == "Entity Framework"
    assert meta["order"] == 7
    assert "change tracking" in meta["description"]
    assert "migrations" in meta["description"]
    assert "concurrency" in meta["description"]
    assert can_write_section_json(meta)


def test_section12_meta_is_known():
    meta = resolve_meta("section12")
    assert meta["id"] == "section12"
    assert meta["title"] == "System Design"
    assert meta["order"] == 15
    assert "URL shortener" in meta["description"]
    assert "news feed" in meta["description"]
    assert "GenAI" in meta["description"]
    assert can_write_section_json(meta)


def test_section13_meta_is_known():
    meta = resolve_meta("section13")
    assert meta["id"] == "section13"
    assert meta["title"] == "Clean Architecture"
    assert meta["order"] == 11
    assert "Dependency Rule" in meta["description"]
    assert "vertical slices" in meta["description"]
    assert "MediatR" in meta["description"]
    assert can_write_section_json(meta)


def test_section14_meta_is_known():
    meta = resolve_meta("section14")
    assert meta["id"] == "section14"
    assert meta["title"] == "Domain-Driven Design"
    assert meta["order"] == 12
    assert "bounded contexts" in meta["description"]
    assert "aggregates" in meta["description"]
    assert "event storming" in meta["description"]
    assert can_write_section_json(meta)


def test_section15_meta_is_known():
    meta = resolve_meta("section15")
    assert meta["id"] == "section15"
    assert meta["title"] == "Docker and Containerization"
    assert meta["order"] == 19
    assert "Images versus containers" in meta["description"]
    assert "multi-stage builds" in meta["description"]
    assert "BuildKit" in meta["description"]
    assert can_write_section_json(meta)


def test_section16_meta_is_known():
    meta = resolve_meta("section16")
    assert meta["id"] == "section16"
    assert meta["title"] == "Unit and Integration Testing"
    assert meta["order"] == 17
    assert "Unit versus integration tests" in meta["description"]
    assert "xUnit" in meta["description"]
    assert "WebApplicationFactory" in meta["description"]
    assert can_write_section_json(meta)


def test_section17_meta_is_known():
    meta = resolve_meta("section17")
    assert meta["id"] == "section17"
    assert meta["title"] == "Scenario-Based Interviews"
    assert meta["order"] == 21
    assert "Production incident command" in meta["description"]
    assert "thread-pool starvation" in meta["description"]
    assert "cache stampedes" in meta["description"]
    assert can_write_section_json(meta)


def test_section18_meta_is_known():
    meta = resolve_meta("section18")
    assert meta["id"] == "section18"
    assert meta["title"] == "Git"
    assert meta["order"] == 18
    assert "Distributed versus centralized VCS" in meta["description"]
    assert "merge versus rebase" in meta["description"]
    assert "reflog recovery" in meta["description"]
    assert can_write_section_json(meta)


def test_section20_meta_is_known():
    meta = resolve_meta("section20")
    assert meta["id"] == "section20"
    assert meta["title"] == "React"
    assert meta["order"] == 8
    assert "React 19 hooks" in meta["description"]
    assert "Server Components" in meta["description"]
    assert "SignalR" in meta["description"]
    assert can_write_section_json(meta)


def test_section21_meta_is_known():
    meta = resolve_meta("section21")
    assert meta["id"] == "section21"
    assert meta["title"] == "Azure"
    assert meta["order"] == 20
    assert "App Service" in meta["description"]
    assert "isolated worker" in meta["description"]
    assert "managed identity" in meta["description"]
    assert can_write_section_json(meta)


def test_section22_meta_is_known():
    meta = resolve_meta("section22")
    assert meta["id"] == "section22"
    assert meta["title"] == ".NET Web API"
    assert meta["order"] == 4
    assert "Minimal APIs" in meta["description"]
    assert "IExceptionHandler" in meta["description"]
    assert "HybridCache" in meta["description"]
    assert can_write_section_json(meta)


def test_unknown_section_auto_maps_from_id_and_topics():
    meta = resolve_meta(
        "section19",
        topics=[
            ("ef-core", "EF Core", 1),
            ("migrations", "Migrations", 2),
            ("change-tracker", "Change Tracker", 3),
        ],
    )
    assert meta["id"] == "section19"
    assert meta["title"] == "Section 19"
    assert meta["order"] == 19
    assert meta["description"] == "EF Core, Migrations, and Change Tracker."
    assert can_write_section_json(meta)
    named = resolve_meta("section19", title="Entity Framework")
    assert named["title"] == "Entity Framework"
    assert named["order"] == 19


def test_ensure_section_json_writes_auto_title_for_new_section(tmp_path: Path):
    ensure_section_json(tmp_path, {"id": "section19"})
    path = tmp_path / "content" / "section19" / "_section.json"
    data = path.read_text(encoding="utf-8")
    assert '"title": "Section 19"' in data
    assert '"order": 19' in data


def test_ensure_section_json_does_not_overwrite(tmp_path: Path):
    meta = {
        "id": "section2",
        "title": "ASP.NET Core",
        "order": 2,
        "description": "first",
    }
    ensure_section_json(tmp_path, meta)
    path = tmp_path / "content" / "section2" / "_section.json"
    path.write_text('{"id":"section2","title":"hand-tuned"}\n', encoding="utf-8")
    ensure_section_json(tmp_path, {**meta, "title": "should not win"})
    assert "hand-tuned" in path.read_text(encoding="utf-8")


def test_stringify_trailing_newline():
    text = stringify_markdown(
        {
            "id": "s2-q001",
            "number": 1,
            "title": "T",
            "order": 1,
            "difficulty": "medium",
            "tags": [],
            "status": "todo",
        },
        "",
    )
    assert text.endswith("\n")
    assert "\n\n" in text
