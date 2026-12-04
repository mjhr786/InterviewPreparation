from gemini_agent.paths import repo_root
from gemini_agent.validator import code_lang_for, validate_body
from gemini_agent.writer import parse_markdown, write_answer


def test_gold_q001_and_q045_pass():
    root = repo_root()
    q001 = (
        root
        / "content"
        / "section1"
        / "oops-and-classes-in-csharp"
        / "q001.md"
    )
    q045 = root / "content" / "section1" / "abstraction-in-csharp" / "q045.md"
    for path in (q001, q045):
        data, body = parse_markdown(path.read_text(encoding="utf-8"))
        assert validate_body(body, data.get("tags") or []) == []


def test_missing_pitfalls_fails():
    body = "## Short answer\n\nx\n\n## Detailed explanation\n\ny\n\n## Example\n\n```csharp\nclass C {}\n```\n\n## Follow-up questions\n\n### Q: One?\n" + ("a" * 40) + "\n\n### Q: Two?\n" + ("b" * 40) + "\n\n### Q: Three?\n" + ("c" * 40) + "\n\n## Key takeaways\n\n- one\n"
    errors = validate_body(body, [])
    assert any("Pitfalls" in e for e in errors)


def test_fewer_than_three_followups_fails():
    body = (
        "## Short answer\n\nx\n\n## Detailed explanation\n\ny\n\n"
        "## Example\n\n```csharp\nclass C {}\n```\n\n## Pitfalls\n\nz\n\n"
        "## Follow-up questions\n\n### Q: One?\n" + ("a" * 40) + "\n\n"
        "## Key takeaways\n\n- one\n"
    )
    errors = validate_body(body, [])
    assert any("follow-up" in e.lower() for e in errors)


def test_section5_requires_sql_fence_not_csharp():
    body = (
        "## Short answer\n\nx\n\n## Detailed explanation\n\ny\n\n"
        "## Example\n\n```sql\nSELECT 1;\n```\n\n## Pitfalls\n\nz\n\n"
        "## Follow-up questions\n\n### Q: One?\n" + ("a" * 40) + "\n\n"
        "### Q: Two?\n" + ("b" * 40) + "\n\n### Q: Three?\n" + ("c" * 40) + "\n\n"
        "## Key takeaways\n\n- one\n"
    )
    assert code_lang_for("section5") == "sql"
    assert code_lang_for("section2") == "csharp"
    assert validate_body(body, [], section_id="section5") == []
    csharp_only = body.replace("```sql", "```csharp")
    errors = validate_body(csharp_only, [], section_id="section5")
    assert any("sql" in e for e in errors)
    assert validate_body(csharp_only, [], section_id="section2") == []


def test_section15_requires_dockerfile_fence_not_csharp():
    body = (
        "## Short answer\n\nx\n\n## Detailed explanation\n\ny\n\n"
        "## Example\n\n```dockerfile\nFROM mcr.microsoft.com/dotnet/aspnet:10.0\n"
        "WORKDIR /app\nCOPY . .\nENTRYPOINT [\"dotnet\", \"Orders.Api.dll\"]\n"
        "```\n\n## Pitfalls\n\nz\n\n"
        "## Follow-up questions\n\n### Q: One?\n" + ("a" * 40) + "\n\n"
        "### Q: Two?\n" + ("b" * 40) + "\n\n### Q: Three?\n" + ("c" * 40) + "\n\n"
        "## Key takeaways\n\n- one\n"
    )
    assert code_lang_for("section15") == "dockerfile"
    assert validate_body(body, [], section_id="section15") == []
    csharp_only = body.replace("```dockerfile", "```csharp")
    errors = validate_body(csharp_only, [], section_id="section15")
    assert any("dockerfile" in e for e in errors)
    assert not any("csharp" in e for e in errors)
    assert validate_body(csharp_only, [], section_id="section2") == []


def test_section18_requires_bash_fence_not_csharp():
    body = (
        "## Short answer\n\nx\n\n## Detailed explanation\n\ny\n\n"
        "## Example\n\n```bash\ngit init\ngit switch -c feature/payments\n"
        "git add .\ngit commit -m \"feat(payments): add capture\"\n"
        "```\n\n## Pitfalls\n\nz\n\n"
        "## Follow-up questions\n\n### Q: One?\n" + ("a" * 40) + "\n\n"
        "### Q: Two?\n" + ("b" * 40) + "\n\n### Q: Three?\n" + ("c" * 40) + "\n\n"
        "## Key takeaways\n\n- one\n"
    )
    assert code_lang_for("section18") == "bash"
    assert validate_body(body, [], section_id="section18") == []
    csharp_only = body.replace("```bash", "```csharp")
    errors = validate_body(csharp_only, [], section_id="section18")
    assert any("bash" in e for e in errors)
    assert not any("csharp" in e for e in errors)
    assert validate_body(csharp_only, [], section_id="section2") == []


def test_section8_requires_typescript_fence_not_csharp():
    body = (
        "## Short answer\n\nx\n\n## Detailed explanation\n\ny\n\n"
        "## Example\n\n```typescript\n@Component({ standalone: true })\n"
        "export class Hello {}\n```\n\n## Pitfalls\n\nz\n\n"
        "## Follow-up questions\n\n### Q: One?\n" + ("a" * 40) + "\n\n"
        "### Q: Two?\n" + ("b" * 40) + "\n\n### Q: Three?\n" + ("c" * 40) + "\n\n"
        "## Key takeaways\n\n- one\n"
    )
    assert code_lang_for("section8") == "typescript"
    assert validate_body(body, [], section_id="section8") == []
    csharp_only = body.replace("```typescript", "```csharp")
    errors = validate_body(csharp_only, [], section_id="section8")
    assert any("typescript" in e for e in errors)
    assert not any("csharp" in e for e in errors)
    assert validate_body(csharp_only, [], section_id="section2") == []


def test_section20_requires_typescript_fence_not_csharp():
    body = (
        "## Short answer\n\nx\n\n## Detailed explanation\n\ny\n\n"
        "## Example\n\n```typescript\nexport function Hello() {\n  return <p>Hello</p>;\n}\n```\n\n## Pitfalls\n\nz\n\n"
        "## Follow-up questions\n\n### Q: One?\n" + ("a" * 40) + "\n\n"
        "### Q: Two?\n" + ("b" * 40) + "\n\n### Q: Three?\n" + ("c" * 40) + "\n\n"
        "## Key takeaways\n\n- one\n"
    )
    assert code_lang_for("section20") == "typescript"
    assert validate_body(body, [], section_id="section20") == []
    csharp_only = body.replace("```typescript", "```csharp")
    errors = validate_body(csharp_only, [], section_id="section20")
    assert any("typescript" in e for e in errors)
    assert not any("csharp" in e for e in errors)


def test_writer_refuses_todo_plus_body(tmp_path):
    import pytest

    with pytest.raises(ValueError):
        write_answer(
            tmp_path / "q001.md",
            {"id": "s2-q001", "number": 1, "title": "T", "order": 1},
            "medium",
            [],
            "todo",
            "## Short answer\n\nnope\n",
        )
