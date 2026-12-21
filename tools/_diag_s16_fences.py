"""Diagnose fence and compile issues in section16 q065-q096."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(r"f:\Projects\InterviewPreparation\InterviewPreparation")
FILES = [
    ROOT / "content/section16/tdd-bdd-atdd-and-london-versus-detroit" / f"q{i:03d}.md"
    for i in range(65, 73)
] + [
    ROOT / "content/section16/testing-asp-net-core-controllers-and-minimal-apis" / f"q{i:03d}.md"
    for i in range(73, 81)
] + [
    ROOT / "content/section16/webapplicationfactory-and-the-http-pipeline" / f"q{i:03d}.md"
    for i in range(81, 89)
] + [
    ROOT / "content/section16/testing-authentication-authorization-and-httpcontext" / f"q{i:03d}.md"
    for i in range(89, 97)
]

PROSE_START = re.compile(
    r"^(The |This |What |Consider |For |In |A |An |If |When |Although |"
    r"Required |Corresponding |Important |LightBDD |SpecFlow |Reqnroll |"
    r"How |Choose |These |Assuming |Never |Use |Keep |Avoid |Direct |"
    r"Custom |Orders |Application |Several |My |We |I |Recommended )",
)


def fences(text: str) -> list[tuple[int, str, str, int, int]]:
    """Return (start_line, lang, body, start_idx, end_idx) 1-based lines."""
    out = []
    i = 0
    lines = text.splitlines(keepends=True)
    abs_pos = 0
    line_no = 1
    while i < len(lines):
        m = re.match(r"^```([^\n]*)\n?$", lines[i])
        if not m:
            abs_pos += len(lines[i])
            line_no += 1
            i += 1
            continue
        lang = m.group(1).strip()
        start_line = line_no
        start_idx = abs_pos
        abs_pos += len(lines[i])
        i += 1
        line_no += 1
        body = []
        while i < len(lines) and not lines[i].startswith("```"):
            body.append(lines[i])
            abs_pos += len(lines[i])
            i += 1
            line_no += 1
        closed = i < len(lines) and lines[i].startswith("```")
        if closed:
            abs_pos += len(lines[i])
            i += 1
            line_no += 1
        out.append((start_line, lang, "".join(body), start_idx, abs_pos, closed))
    return out


def looks_like_prose_inside(body: str) -> list[str]:
    hits = []
    for ln in body.splitlines():
        s = ln.strip()
        if not s:
            continue
        if PROSE_START.match(s) and not s.endswith(";") and not s.endswith("{") and not s.endswith("}"):
            if len(s) > 40 and " " in s:
                hits.append(s[:80])
    return hits[:5]


def csharp_would_fail(body: str, info: str) -> str | None:
    if "no-compile" in info:
        return None
    code = body
    if re.search(r"\b(Assert|It\.|Mock<|Substitute\.|A\.Fake|\[Fact\]|\[Theory\])\b", code):
        return "test-framework"
    asp = (
        "Microsoft.AspNetCore", "WebApplication", "ControllerBase", "IActionResult",
        "HttpContext", "IResult", "TypedResults", "WebApplicationFactory",
        "IWebHostBuilder", "AddAuthentication", "MapGet", "MapPost",
        "AuthenticationHandler", "DefaultHttpContext", "OkObjectResult",
    )
    if any(a in code for a in asp):
        return "aspnet"
    # fragment: no type declaration
    if not re.search(r"\b(class|struct|record|interface|enum|delegate)\b", code):
        if re.search(r"^\s*(using |namespace )", code, re.M) or re.search(r"^\s*(public |private |protected |internal |static |async |\[)", code, re.M):
            return "fragment-no-type"
        if re.search(r"^\s*\w+\.", code, re.M) or "=>" in code:
            return "fragment-stmt"
    # unmatched braces
    if code.count("{") != code.count("}"):
        return "unmatched-braces"
    return None


def main() -> None:
    for path in FILES:
        text = path.read_text(encoding="utf-8")
        fs = fences(text)
        odd = sum(1 for f in fs if not f[5])
        issues = []
        if odd:
            issues.append(f"UNCLOSED={odd}")
        for f in fs:
            start, lang, body, *_rest, closed = f
            if not closed:
                issues.append(f"  L{start} unclosed lang={lang!r}")
                continue
            if lang.startswith("csharp"):
                why = csharp_would_fail(body, lang)
                if why:
                    issues.append(f"  L{start} csharp FAIL {why}")
            prose = looks_like_prose_inside(body)
            if prose and not lang.startswith("text") and not lang.startswith("gherkin"):
                issues.append(f"  L{start} {lang!r} PROSE: {prose[0]!r}")
        # leftover labels
        for i, ln in enumerate(text.splitlines(), 1):
            if ln.strip() in ("gherkin", "XML", "xml", "powershell", "json", "yaml"):
                issues.append(f"  L{i} unfenced label {ln.strip()}")
        if issues:
            print(f"=== {path.name} ===")
            for x in issues:
                print(x)


if __name__ == "__main__":
    main()
