"""Local mirror of scripts/validate.ts done-answer body rules."""

from __future__ import annotations

import re

# Mirrors scripts/validate.ts:
#   const REQUIRED = ['## Short answer', '## Detailed explanation', '## Pitfalls',
#                     '## Follow-up questions', '## Key takeaways'];
#   plus /^## Example/m, ```{codeLangFor(section)} unless tags includes 'no-code',
#   follow-ups via sectionText(body, 'Follow-up questions') split /^### /m.
#   codeLangFor: default csharp; section5 sql; section8 typescript;
#   section15 dockerfile; section18 bash; section20 typescript.
#   Keep in sync with src/lib/codeLang.ts.

DEFAULT_CODE_LANG = "csharp"
SECTION_CODE_LANG = {
    "section5": "sql",
    "section8": "typescript",
    "section15": "dockerfile",
    "section18": "bash",
    "section20": "typescript",
}


def code_lang_for(section_id: str | None = None) -> str:
    """Example-fence language for a section.

    Default csharp; SQL Server is sql; Angular and React are typescript;
    Docker is dockerfile; Git is bash.
    """
    if not section_id:
        return DEFAULT_CODE_LANG
    return SECTION_CODE_LANG.get(section_id, DEFAULT_CODE_LANG)


REQUIRED = [
    "## Short answer",
    "## Detailed explanation",
    "## Pitfalls",
    "## Follow-up questions",
    "## Key takeaways",
]


def section_text(body: str, heading: str) -> str:
    """Text of a '## Heading' section, up to the next '## ' heading."""
    parts = re.split(r"(?m)^## ", body)
    hit = next((p for p in parts if p.startswith(heading)), None)
    if hit is None:
        return ""
    nl = hit.find("\n")
    return hit[nl + 1 :] if nl >= 0 else ""


def validate_body(
    body: str,
    tags: list[str] | None = None,
    *,
    section_id: str | None = None,
) -> list[str]:
    """Return a list of reasons the body would fail validate.ts. Empty = ok."""
    tags = tags or []
    errors: list[str] = []
    for h in REQUIRED:
        if h not in body:
            errors.append(f'missing "{h}"')
    if not re.search(r"(?m)^## Example", body):
        errors.append('missing "## Example" section')
    lang = code_lang_for(section_id)
    if not re.search(rf"```{re.escape(lang)}", body) and "no-code" not in tags:
        errors.append(f"no {lang} code block (add tag no-code if intentional)")
    fu = section_text(body, "Follow-up questions")
    items = re.split(r"(?m)^### ", fu)[1:]
    good = [
        i
        for i in items
        if re.match(r"^Q: .+", i)
        and len("\n".join(i.split("\n")[1:]).strip()) >= 40
    ]
    if len(good) < 3:
        errors.append(
            f'needs >= 3 follow-ups in the form "### Q: ..." each followed by '
            f"an answer (found {len(good)})"
        )
    if len(items) != len(good):
        errors.append(
            'a follow-up has no answer or is not formatted "### Q: ..."'
        )
    return errors
