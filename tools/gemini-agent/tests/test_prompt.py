from pathlib import Path

import pytest

from gemini_agent import prompt
from gemini_agent.paths import repo_root


HEADINGS = [
    "## Short answer",
    "## Detailed explanation",
    "## Example",
    "## Pitfalls",
    "## Follow-up questions",
    "## Key takeaways",
]


def _env(wrap: bool) -> tuple[str, str]:
    root = repo_root()
    rules = prompt.writing_rules(prompt.load_content_guide(root))
    persona = prompt.mentor_role(prompt.load_mentor_skill(root))
    env = prompt.envelope(
        section_title="ASP.NET Core",
        section_id="section2",
        topic_title=".NET Core Introduction",
        number=1,
        title="What is .NET Core and how is it different from the .NET Framework?",
        rules=rules,
        persona=persona,
        wrap=wrap,
    )
    repair = prompt.repair_prompt(["missing ## Pitfalls"], wrap=wrap)
    return env, repair


def test_wrap_false_no_wrapping_fence_instruction():
    env, repair = _env(False)
    assert "Do not wrap" in env
    assert "Do not wrap" in repair
    assert "Wrap the whole document in one markdown fence" not in env
    assert "Wrap the whole document in one markdown fence" not in repair
    assert "No wrapping fence" not in repair


def test_wrap_true_both_ask_for_one_fence():
    env, repair = _env(True)
    assert "Wrap the whole document in one markdown fence" in env
    assert "Wrap the whole document in one markdown fence" in repair
    assert "No wrapping fence" not in env
    assert "No wrapping fence" not in repair
    assert "Do not wrap the whole document" not in env
    assert "Do not wrap the whole document" not in repair


def test_envelope_contains_guide_rules_not_operator_meta():
    env, _repair = _env(False)
    for h in HEADINGS:
        assert h in env
    assert "### Q:" in env
    assert "public class Program" in env
    assert "csharp no-compile" in env
    assert "decimal" in env
    assert "Mistakes reviewers have actually caught" in env
    assert "npm run validate" not in env
    assert "Docs/review/" not in env
    assert "What is .NET Core and how is it different from the .NET Framework?" in env
    assert "Question 1:" in env
    assert "q001.md" not in env
    assert "oops-and-classes-in-csharp" not in env


def test_envelope_for_question_5_does_not_name_question_1():
    root = repo_root()
    rules = prompt.writing_rules(prompt.load_content_guide(root))
    persona = prompt.mentor_role(prompt.load_mentor_skill(root))
    env = prompt.envelope(
        section_title="ASP.NET Core",
        section_id="section2",
        topic_title=".NET Core Introduction",
        number=5,
        title="What are the benefits of using .NET Core?",
        rules=rules,
        persona=persona,
        wrap=False,
    )
    assert "Question 5:" in env
    assert "What are the benefits of using .NET Core?" in env
    assert "Question 1:" not in env
    assert "q001.md" not in env
    assert "What is .NET Core and how is it different from the .NET Framework?" not in env


def test_section5_envelope_asks_for_sql_not_csharp_program():
    root = repo_root()
    rules = prompt.writing_rules(prompt.load_content_guide(root))
    persona = prompt.mentor_role(prompt.load_mentor_skill(root))
    env = prompt.envelope(
        section_title="SQL Server",
        section_id="section5",
        topic_title="SQL Identity Functions",
        number=1,
        title="What are the differences between @@IDENTITY, SCOPE_IDENTITY(), and IDENT_CURRENT()?",
        rules=rules,
        persona=persona,
        wrap=False,
    )
    assert "```sql" in env
    assert "Do not wrap T-SQL" in env
    assert "This section is SQL Server" in env
    assert "Prefer a real ```csharp example" not in env
    assert "Question 1:" in env


def test_section15_envelope_asks_for_dockerfile_not_csharp_program():
    root = repo_root()
    rules = prompt.writing_rules(prompt.load_content_guide(root))
    persona = prompt.mentor_role(prompt.load_mentor_skill(root))
    env = prompt.envelope(
        section_title="Docker and Containerization",
        section_id="section15",
        topic_title="Docker and Containerization Fundamentals",
        number=1,
        title="What is Docker, and what problem does containerization claim to solve?",
        rules=rules,
        persona=persona,
        wrap=False,
    )
    assert "```dockerfile" in env
    assert "This section is Docker and Containerization" in env
    assert "Do not wrap Dockerfiles" in env
    assert "Prefer a real ```csharp example" not in env
    assert "Question 1:" in env


def test_section18_envelope_asks_for_bash_git_not_csharp_program():
    root = repo_root()
    rules = prompt.writing_rules(prompt.load_content_guide(root))
    persona = prompt.mentor_role(prompt.load_mentor_skill(root))
    env = prompt.envelope(
        section_title="Git",
        section_id="section18",
        topic_title="Git fundamentals",
        number=1,
        title="What is Git, and how does a distributed version control system differ from a centralized one such as SVN?",
        rules=rules,
        persona=persona,
        wrap=False,
    )
    assert "```bash" in env
    assert "This section is Git" in env
    assert "Do not wrap Git commands" in env
    assert "Prefer a real ```csharp example" not in env
    assert "Question 1:" in env


def test_section20_envelope_asks_for_typescript_react_not_csharp_program():
    root = repo_root()
    rules = prompt.writing_rules(prompt.load_content_guide(root))
    persona = prompt.mentor_role(prompt.load_mentor_skill(root))
    env = prompt.envelope(
        section_title="React",
        section_id="section20",
        topic_title="React fundamentals",
        number=1,
        title="What is React, and what problem does it solve compared with direct DOM manipulation?",
        rules=rules,
        persona=persona,
        wrap=False,
    )
    assert "```typescript" in env
    assert "This section is React" in env
    assert "This section is Angular" not in env
    assert "Include a real React code example" in env
    assert "Write JSX" in env
    assert "## Example must contain" in env
    assert "Every answer must include at least one React code example" in env
    assert "Do not use ```csharp" in env
    assert "Prefer a real ```csharp example" not in env
    assert "Question 1:" in env


def test_section21_envelope_asks_for_csharp_azure_sdk_not_in_process_default():
    root = repo_root()
    rules = prompt.writing_rules(prompt.load_content_guide(root))
    persona = prompt.mentor_role(prompt.load_mentor_skill(root))
    env = prompt.envelope(
        section_title="Azure",
        section_id="section21",
        topic_title="Managed Identity and DefaultAzureCredential",
        number=65,
        title="What is a managed identity, how does it differ from a service principal with a secret, and when do you use system-assigned versus user-assigned?",
        rules=rules,
        persona=persona,
        wrap=False,
    )
    assert "```csharp" in env
    assert "This section is Azure" in env
    assert "DefaultAzureCredential" in env
    assert "isolated worker" in env
    assert "no-compile" in env
    assert "```bicep" in env
    assert "This section is React" not in env
    assert "Question 65:" in env


def test_section22_envelope_asks_for_csharp_web_api_not_swagger_default():
    root = repo_root()
    rules = prompt.writing_rules(prompt.load_content_guide(root))
    persona = prompt.mentor_role(prompt.load_mentor_skill(root))
    env = prompt.envelope(
        section_title=".NET Web API",
        section_id="section22",
        topic_title="Error Handling IExceptionHandler and Diagnostics",
        number=137,
        title="How do you handle exceptions globally in 2026, and why is IExceptionHandler the default over a catch-all middleware you wrote in 2018?",
        rules=rules,
        persona=persona,
        wrap=False,
    )
    assert "```csharp" in env
    assert "This section is .NET Web API" in env
    assert "IExceptionHandler" in env
    assert "no-compile" in env
    assert "HybridCache" in env
    assert "AddValidation" in env
    assert "Swashbuckle" in env
    assert "This section is Azure" not in env
    assert "This section is React" not in env
    assert "Question 137:" in env


def test_section8_envelope_asks_for_typescript_not_csharp_program():
    root = repo_root()
    rules = prompt.writing_rules(prompt.load_content_guide(root))
    persona = prompt.mentor_role(prompt.load_mentor_skill(root))
    env = prompt.envelope(
        section_title="Angular",
        section_id="section8",
        topic_title="Angular fundamentals",
        number=1,
        title="What is Angular, and how does it differ from AngularJS?",
        rules=rules,
        persona=persona,
        wrap=False,
    )
    assert "```typescript" in env
    assert "This section is Angular" in env
    assert "Do not use ```csharp" in env
    assert "Prefer a real ```csharp example" not in env
    assert "Question 1:" in env


def test_writing_rules_drops_duplicates_verification_review():
    rules = prompt.writing_rules(prompt.load_content_guide(repo_root()))
    assert "## Duplicates" not in rules
    assert "## Verification (run before finishing)" not in rules
    assert "## Review stage (independent)" not in rules
    assert "Gemini fill agent" not in rules
    assert "q001.md" not in rules
    assert "## Priorities" in rules
    assert "## File format" in rules
    assert "## Code examples" in rules
    assert "## Mistakes reviewers have actually caught" in rules


def test_missing_guide_is_error(tmp_path: Path):
    with pytest.raises(FileNotFoundError):
        prompt.load_content_guide(tmp_path)
    empty = tmp_path / "Docs"
    empty.mkdir()
    (empty / "CONTENT-GUIDE.md").write_text("  \n", encoding="utf-8")
    with pytest.raises(FileNotFoundError, match="empty"):
        prompt.load_content_guide(tmp_path)


def test_envelope_inlines_mentor_role():
    env, repair = _env(False)
    assert "BEGIN MENTOR ROLE" in env
    assert "Principal Software Architect" in env
    assert "12+ years of experience" in env
    assert "Do not ask clarifying questions" in env
    assert "CONTENT GUIDE headings" in env
    assert "BEGIN CONTENT GUIDE" in env
    assert "MENTOR ROLE and CONTENT GUIDE" in repair
    assert "@principal-software-architect-interview-mentor" not in env
    assert "Finish ALL six headings" in env
    assert "Do not emit the mentor's 1-10 thinking list" in env
    assert "Sibling questions in this topic will be filled separately" in env
    assert "Stop after ## Key takeaways" in env
    assert "The answers should be human readable and easily understandable." in env
    assert "Re-emit the FULL document" in repair


def test_repair_continues_when_partial_document():
    repair = prompt.repair_prompt(
        ['missing "## Example"', 'missing "## Pitfalls"'],
        wrap=False,
        keep_existing=True,
        missing=["## Example", "## Pitfalls", "## Follow-up questions", "## Key takeaways"],
    )
    assert "Continue from where you stopped" in repair
    assert "## Example" in repair
    assert "Do not start over at Short answer" in repair
    assert "Re-emit the FULL document" not in repair
    assert "MENTOR ROLE and CONTENT GUIDE" in repair
    assert "Do not wrap" in repair


def test_mentor_role_drops_agent_meta():
    role = prompt.mentor_role(prompt.load_mentor_skill(repo_root()))
    assert "## Role" in role
    assert "You are my Principal Software Architect" in role
    assert "picker, chip glue" not in role
    assert "`prompt.py`" not in role


def test_missing_mentor_skill_is_error(tmp_path: Path):
    with pytest.raises(FileNotFoundError):
        prompt.load_mentor_skill(tmp_path)
    docs = tmp_path / "Docs"
    docs.mkdir()
    (docs / "MENTOR-SKILL.md").write_text("  \n", encoding="utf-8")
    with pytest.raises(FileNotFoundError, match="empty"):
        prompt.load_mentor_skill(tmp_path)
    (docs / "MENTOR-SKILL.md").write_text("# Title only\n", encoding="utf-8")
    with pytest.raises(FileNotFoundError, match="no ## sections"):
        prompt.mentor_role(prompt.load_mentor_skill(tmp_path))
