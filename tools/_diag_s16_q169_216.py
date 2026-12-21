"""Diagnostic for section16 q169-q216. Not a content tool."""
from __future__ import annotations
import re
from pathlib import Path

ROOT = Path(r"f:\Projects\InterviewPreparation\InterviewPreparation")
CONTENT = ROOT / "content" / "section16"
FOLDERS = [
    CONTENT / "production-scenarios-and-follow-ups",
    CONTENT / "when-unit-tests-are-overkill",
    CONTENT / "tooling-and-testing-in-2026",
    CONTENT / "anti-patterns-and-interview-discipline",
    CONTENT / "live-coding-katas-and-whiteboard-tests",
]

REQUIRED = [
    "## Short answer",
    "## Detailed explanation",
    "## Example",
    "## Pitfalls",
    "## Follow-up questions",
    "## Key takeaways",
]

SCRAPE = re.compile(
    r"^(Sources?:|Official references?:|Official documentation:?|ChatGPT said:|"
    r"Microsoft Learn|^\+\d+\s*$|Source:)",
    re.M,
)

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
    if "status: todo" in front:
        issues.append("STATUS_TODO")
    if "reviewed:" not in front:
        issues.append("NO_REVIEWED")
    if re.search(r"tags:\s*\[\s*\]", front) or re.search(r"^tags:\s*$", front, re.M):
        issues.append("EMPTY_TAGS")
    if not body.strip():
        issues.append("EMPTY_BODY")
    for h in REQUIRED:
        if h not in body:
            issues.append(f"MISSING_{h}")
    n_example = len(re.findall(r"^## Example", body, re.M))
    if n_example > 1:
        issues.append(f"DUP_EXAMPLE_{n_example}")
    fu = re.findall(r"^### Q: .+", body, re.M)
    if len(fu) < 3 and body.strip():
        issues.append(f"FOLLOWUPS_{len(fu)}")
    # takeaways
    m = re.search(r"## Key takeaways\n(.*)", body, re.S)
    if m:
        tk = m.group(1)
        bullets = re.findall(r"^- ", tk, re.M)
        paras = [ln for ln in tk.splitlines() if ln.strip() and not ln.startswith("-") and not ln.startswith("#") and not ln.startswith("```")]
        if len(bullets) == 0:
            issues.append(f"TAKEAWAYS_NOT_BULLETS paras={len([p for p in paras if p])}")
        elif len(bullets) > 4:
            issues.append(f"TAKEAWAYS_{len(bullets)}")
        if any(x in tk.lower() for x in ["official", "references", "microsoft learn", "sources:"]):
            issues.append("TAKEAWAYS_HAS_REFS")
    # scrape
    for line in body.splitlines():
        s = line.strip()
        if s in ("Sources:", "Source:", "Official references", "Official references:", "Official documentation", "Official documentation:", "ChatGPT said:", "Microsoft Learn", "+1") or s.startswith("Microsoft Learn:") or s.startswith("Sources:"):
            issues.append(f"SCRAPE:{s[:60]}")
        if s == "+1":
            issues.append("PLUS1")
    if "—" in body or "–" in body:
        issues.append("EMDASH_OR_ENDASH")
    csharp = re.findall(r"```csharp([^\n]*)\n", body)
    n_plain = sum(1 for f in csharp if "no-compile" not in f)
    n_nc = sum(1 for f in csharp if "no-compile" in f)
    if n_plain:
        issues.append(f"CSHARP_PLAIN={n_plain}")
    if n_nc:
        issues.append(f"CSHARP_NC={n_nc}")
    # numbered sections that should be ###
    nums = re.findall(r"^(\d+)\.\s+[A-Z].{8,}", body, re.M)
    if nums:
        issues.append(f"NUMBERED_SECTIONS={len(nums)}")
    # tab tables
    if "\t" in body:
        issues.append("HAS_TABS")
    if issues:
        print(f"{p.parent.name}/{p.name}: {'; '.join(issues)}")
