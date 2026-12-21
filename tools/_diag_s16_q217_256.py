"""Diagnostic for section16 q217-q256 after format pass."""
from __future__ import annotations
import re
from pathlib import Path

ROOT = Path(r"f:\Projects\InterviewPreparation\InterviewPreparation")
CONTENT = ROOT / "content" / "section16"
FOLDERS = [
    CONTENT / "test-data-builders-autofixture-and-bogus",
    CONTENT / "fakelogger-fluentvalidation-and-testable-adapters",
    CONTENT / "webapplicationfactory-edges",
    CONTENT / "sqlite-in-memory-versus-real-engines",
    CONTENT / "assertion-licenses-and-named-test-smells",
]
REQUIRED = [
    "## Short answer",
    "## Detailed explanation",
    "## Example",
    "## Pitfalls",
    "## Follow-up questions",
    "## Key takeaways",
]

files = []
for folder in FOLDERS:
    files.extend(sorted(folder.glob("q*.md")))

print(f"files: {len(files)}")
for p in files:
    text = p.read_text(encoding="utf-8")
    issues = []
    fm = text.split("---", 2)
    front = fm[1] if len(fm) > 2 else ""
    body = fm[2] if len(fm) > 2 else text
    if "status: todo" in front or "status: draft" in front:
        issues.append("STATUS_NOT_DONE")
    if "reviewed: 2026-12-19" not in front:
        issues.append("NO_REVIEWED")
    if re.search(r"tags:\s*\[\s*\]", front) or re.search(r"^tags:\s*$", front, flags=re.M):
        issues.append("EMPTY_TAGS")
    if not body.strip():
        issues.append("EMPTY_BODY")
    for h in REQUIRED:
        if h not in body:
            issues.append(f"MISSING_{h}")
    n_example = len(re.findall(r"^## Example", body, flags=re.M))
    if n_example > 1:
        issues.append(f"DUP_EXAMPLE_{n_example}")
    fu = re.findall(r"^### Q: .+", body, flags=re.M)
    if len(fu) < 3:
        issues.append(f"FOLLOWUPS_{len(fu)}")
    m = re.search(r"## Key takeaways\n(.*)", body, flags=re.S)
    if m:
        tk = m.group(1)
        nxt = re.search(r"^## ", tk, flags=re.M)
        if nxt:
            tk = tk[: nxt.start()]
        bullets = re.findall(r"^- ", tk, flags=re.M)
        if len(bullets) == 0:
            issues.append("TAKEAWAYS_NOT_BULLETS")
        elif len(bullets) > 4:
            issues.append(f"TAKEAWAYS_{len(bullets)}")
    if "\n\n\t\n\n" in body:
        issues.append("LEFTOVER_TAB_TABLE")
    if "ChatGPT said:" in body:
        issues.append("CHATGPT_SAID")
    if re.search(r"^\+1\s*$", body, flags=re.M):
        issues.append("PLUS1")
    if "Microsoft Learn" in body:
        issues.append("MS_LEARN")
    if "—" in body:
        issues.append("EMDASH")
    # unclosed fences
    fences = re.findall(r"^```", body, flags=re.M)
    if len(fences) % 2:
        issues.append("UNCLOSED_FENCE")
    csharp = re.findall(r"```csharp([^\n]*)\n", body)
    compileable = [c for c in csharp if "no-compile" not in c]
    nocompile = [c for c in csharp if "no-compile" in c]
    if not csharp:
        issues.append("NO_CSHARP")
    # follow-up truncated
    for block in re.split(r"^### Q: ", body, flags=re.M)[1:]:
        first = block.split("\n", 1)[0].strip()
        rest = block.split("\n", 1)[1] if "\n" in block else ""
        ans = rest.split("### Q:")[0].split("## ")[0].strip()
        if len(ans) < 40:
            issues.append(f"SHORT_FU:{first[:50]}")
    if issues:
        print(f"{p.name}: {', '.join(issues)} compileable={len(compileable)} nocompile={len(nocompile)}")
    else:
        print(f"{p.name}: OK compileable={len(compileable)} nocompile={len(nocompile)}")
