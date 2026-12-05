"""Build the fill-agent envelope from Docs/CONTENT-GUIDE.md and Docs/MENTOR-SKILL.md."""

from __future__ import annotations

import re
from pathlib import Path

from gemini_agent.validator import code_lang_for

WRAP_WHOLE_DOC = False

DROP_GUIDE_HEADINGS = (
    "Duplicates",
    "Verification (run before finishing)",
    "Review stage (independent)",
)

ENVELOPE_HEAD = """Adopt the mentor role below. Then write the interview-answer Markdown for THIS question only.

----- BEGIN MENTOR ROLE -----
{persona}
----- END MENTOR ROLE -----

Output contract (wins over the mentor role if they conflict):
- This is not a live mock interview. Do not ask clarifying questions. Write the full document now.
- Use exactly the CONTENT GUIDE headings: Short answer, Detailed explanation, Example, Pitfalls, Follow-up questions, Key takeaways. The mentor's 10-part list is how to think, not heading names to emit.
- Finish ALL six headings in this single response. A complete six-heading document beats a long treatise that stops mid-way.
- In ## Detailed explanation, use ### subheadings as needed. Do not emit the mentor's 1-10 thinking list as numbered body sections.
- Stay on THIS question. Sibling questions in this topic will be filled separately. Do not expand into them.
- Stop after ## Key takeaways.
- The answers should be human readable and easily understandable.

THIS QUESTION (the only one to answer):
Section: {section_title} ({section_id})
Topic: {topic_title}
Question {number}: {title}

Do not answer any other question number. Ignore any other question that may be visible in this chat.

Follow the writing guide below exactly. Use the same heading order and rigor as the Section 1 gold-standard answers: Short answer, Detailed explanation, Example, Pitfalls, Follow-up questions, Key takeaways.

Return ONLY the answer document. No greeting, no "sure", no closing offer.
{wrap_line}
Do not include a thinking/reasoning transcript.

Frontmatter override (the guide mentions keeping id/number/title/order;
the agent owns those — do not emit them):
- Emit YAML with exactly `difficulty` (easy|medium|hard) and 2-4 lowercase `tags`.
- Do not emit id, number, title, order, status, or reviewed.
{example_language_contract}

----- BEGIN CONTENT GUIDE -----
{rules}
----- END CONTENT GUIDE -----

Again: write the document for Question {number} only: {title}
"""


def example_language_contract(section_id: str) -> str:
    """Envelope override for the section's example fence language."""
    lang = code_lang_for(section_id)
    if lang == "sql":
        return (
            "- Prefer a real ```sql T-SQL example. If an example would be fake, set tag `no-code`\n"
            "  and still include a short ## Example in prose.\n"
            "- This section is SQL Server. Use ```sql fences for T-SQL. Do not wrap T-SQL in\n"
            "  ```csharp or in `public class Program`. Put result sets in `-- comments`.\n"
            "- The CONTENT GUIDE csharp compilation rules apply to C# sections. For this section they yield to ```sql."
        )
    if lang == "typescript":
        if section_id == "section20":
            return (
                "- Include a real React code example in ```typescript. Write function components,\n"
                "  hooks, and JSX. Do not answer with C#, Angular, or TypeScript that is not React.\n"
                "  If an example would be fake, set tag `no-code` and still include a short ## Example\n"
                "  in prose.\n"
                "- This section is React. Use ```typescript fences for function components, hooks,\n"
                "  React Router, and ASP.NET Core client integration. Write JSX inside those typescript\n"
                "  fences. Companion ```html and ```json fences are fine. Do not use ```csharp,\n"
                "  `public class Program`, or any C# unless the question is specifically about the\n"
                "  .NET host; the required example language is typescript. ## Example must contain\n"
                "  React code unless tagged `no-code`.\n"
                "- Ignore the mentor skill's .NET/C# example defaults for this section. Examples are React.\n"
                "- The CONTENT GUIDE csharp compilation rules apply to C# sections. For this section they yield to ```typescript."
            )
        return (
            "- Prefer a real ```typescript Angular example. If an example would be fake, set tag `no-code`\n"
            "  and still include a short ## Example in prose.\n"
            "- This section is Angular. Use ```typescript fences for standalone components, services,\n"
            "  signals, and RxJS. Companion ```html template fences are fine. Do not use ```csharp,\n"
            "  `public class Program`, or any C#. The required example language is typescript.\n"
            "- The CONTENT GUIDE csharp compilation rules apply to C# sections. For this section they yield to ```typescript."
        )
    if lang == "dockerfile":
        return (
            "- Prefer a real ```dockerfile example. If an example would be fake, set tag `no-code`\n"
            "  and still include a short ## Example in prose.\n"
            "- This section is Docker and Containerization. Use ```dockerfile fences for images.\n"
            "  Companion ```bash CLI and ```yaml Compose fences are fine. Do not wrap Dockerfiles\n"
            "  in ```csharp or in `public class Program`. A small C# snippet is allowed only when\n"
            "  the question is about the app inside the image; the required example language is dockerfile.\n"
            "- The CONTENT GUIDE csharp compilation rules apply to C# sections. For this section they yield to ```dockerfile."
        )
    if lang == "bash":
        return (
            "- Prefer a real ```bash Git CLI example. If an example would be fake, set tag `no-code`\n"
            "  and still include a short ## Example in prose.\n"
            "- This section is Git. Use ```bash fences for git commands (`git init`, `git switch`,\n"
            "  `git rebase`, `git log`). Companion ```text output/diagrams, ```gitignore, and\n"
            "  ```ini config fences are fine. Do not wrap Git commands in ```csharp or in\n"
            "  `public class Program`. A small C# snippet is allowed only when the question is\n"
            "  about calling Git from .NET; the required example language is bash.\n"
            "- The CONTENT GUIDE csharp compilation rules apply to C# sections. For this section they yield to ```bash."
        )
    if section_id == "section21":
        return (
            "- Prefer a real ```csharp example using Azure.Identity and the current Azure SDK.\n"
            "  If an example would be fake, set tag `no-code` and still include a short ## Example in prose.\n"
            "- This section is Azure for senior .NET fullstack. Use ```csharp fences. Azure SDK types\n"
            "  (DefaultAzureCredential, ServiceBusClient, BlobServiceClient, SecretClient) are not in\n"
            "  the check-code csproj: tag those fences ```csharp no-compile and add a BCL-only\n"
            "  public class Program { public static void Main() } that still teaches the point when\n"
            "  you can. Companion ```bicep, ```yaml (pipelines), and ```json fences are fine.\n"
            "  The required example language is still csharp.\n"
            "- Claims must match current Azure (Entra ID, isolated worker, Flex Consumption,\n"
            "  Key Vault RBAC default, Azure Managed Redis). Do not teach the in-process Functions\n"
            "  model as the default; support ends 10 November 2026."
        )
    if section_id == "section22":
        return (
            "- Prefer a real ```csharp example using ASP.NET Core Web API (controllers, Minimal APIs,\n"
            "  middleware, JwtBearer, IExceptionHandler). If an example would be fake, set tag `no-code`\n"
            "  and still include a short ## Example in prose.\n"
            "- This section is .NET Web API for senior .NET fullstack. Use ```csharp fences.\n"
            "  ASP.NET Core types (WebApplication, HttpContext, IExceptionHandler, HybridCache) are not in\n"
            "  the check-code csproj: tag those fences ```csharp no-compile and add a BCL-only\n"
            "  public class Program { public static void Main() } that still teaches the point when\n"
            "  you can. Companion ```json (OpenAPI, appsettings) and ```yaml fences are fine.\n"
            "  The required example language is still csharp.\n"
            "- Claims must match current ASP.NET Core as of 2026 (.NET 10 LTS, .NET 11 STS from 10 November 2026,\n"
            "  built-in OpenAPI, HybridCache, IExceptionHandler, AddValidation() for Minimal APIs,\n"
            "  RFC 9457 Problem Details). Do not teach Swashbuckle as the default for new .NET 9+ apps\n"
            "  or classic ASP.NET Web API 2 as the current stack."
        )
    return (
        "- Prefer a real ```csharp example. If an example would be fake, set tag `no-code`\n"
        "  and still include a short ## Example in prose."
    )


def wrap_line(wrap: bool | None = None) -> str:
    flag = WRAP_WHOLE_DOC if wrap is None else wrap
    if flag:
        return (
            "Wrap the whole document in one markdown fence "
            "(```markdown ... ```). Nothing outside it."
        )
    return "Do not wrap the whole document in a markdown code fence."


def load_content_guide(repo_root: Path) -> str:
    path = repo_root / "Docs" / "CONTENT-GUIDE.md"
    if not path.is_file():
        raise FileNotFoundError(f"Docs/CONTENT-GUIDE.md is missing at {path}")
    text = path.read_text(encoding="utf-8")
    if not text.strip():
        raise FileNotFoundError("Docs/CONTENT-GUIDE.md is empty")
    return text


def writing_rules(guide: str) -> str:
    """Keep Priorities, File format, Code examples, Mistakes.

    Split on /^## /m; drop DROP_GUIDE_HEADINGS and the H1/intro (that intro
    names q001.md and the fill agent). Rejoin.
    """
    parts = re.split(r"(?m)^## ", guide)
    # Drop the H1 + intro (names q001.md and the fill agent). Only ## sections go out.
    chunks: list[str] = []
    for part in parts[1:]:
        heading = part.split("\n", 1)[0].strip()
        if any(heading.startswith(drop) for drop in DROP_GUIDE_HEADINGS):
            continue
        chunks.append("## " + part.strip())
    return "\n\n".join(chunks).strip() + "\n"


def load_mentor_skill(repo_root: Path) -> str:
    path = repo_root / "Docs" / "MENTOR-SKILL.md"
    if not path.is_file():
        raise FileNotFoundError(f"Docs/MENTOR-SKILL.md is missing at {path}")
    text = path.read_text(encoding="utf-8")
    if not text.strip():
        raise FileNotFoundError("Docs/MENTOR-SKILL.md is empty")
    return text


def mentor_role(text: str) -> str:
    """Keep ## Role through ## Objective. Drop the H1/agent-meta intro."""
    parts = re.split(r"(?m)^## ", text)
    chunks: list[str] = []
    for part in parts[1:]:
        chunks.append("## " + part.strip())
    body = "\n\n".join(chunks).strip()
    if not body:
        raise FileNotFoundError("Docs/MENTOR-SKILL.md has no ## sections")
    return body + "\n"


def envelope(
    *,
    section_title: str,
    section_id: str,
    topic_title: str,
    number: int,
    title: str,
    rules: str,
    persona: str = "",
    wrap: bool | None = None,
) -> str:
    return ENVELOPE_HEAD.format(
        section_title=section_title,
        section_id=section_id,
        topic_title=topic_title,
        number=number,
        title=title,
        wrap_line=wrap_line(wrap),
        rules=rules.rstrip(),
        persona=(persona or "").rstrip(),
        example_language_contract=example_language_contract(section_id),
    )


def repair_prompt(
    reasons: list[str],
    wrap: bool | None = None,
    *,
    keep_existing: bool = False,
    missing: list[str] | None = None,
) -> str:
    joined = "; ".join(reasons) if reasons else "structure invalid"
    tail = (
        "Follow the MENTOR ROLE and CONTENT GUIDE in the previous message "
        "(same heading order, code rules, and depth).\n"
        f"No preamble. {wrap_line(wrap)} No thinking transcript.\n"
        "Do not emit id, number, title, order, status, or reviewed.\n"
    )
    if keep_existing:
        remaining = ", ".join(missing) if missing else "the headings listed in the error"
        return (
            f"Your previous document is missing or invalid: {joined}.\n"
            "Do not rewrite headings that already exist. Do not start over at "
            "Short answer.\n"
            "Continue from where you stopped. Emit only the remaining headings, "
            f"in this order: {remaining}.\n"
            "If the last section was cut mid-sentence, finish that sentence "
            "first, then start the next heading.\n"
            "This is a continuation, not a replacement. Keep the earlier text.\n"
            f"{tail}"
        )
    return (
        f"Your previous document is missing or invalid: {joined}.\n"
        "Re-emit the FULL document from frontmatter through Key takeaways.\n"
        f"{tail}"
    )
