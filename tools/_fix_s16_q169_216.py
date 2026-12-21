"""One-off formatter for section16 q169-q216. Not a general content tool."""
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

CELL_SEP = "\n\n\t\n\n"
ROW_SEP = "\n\n\n\n\n"

SCRAPE_LINE = re.compile(
    r"^(?:"
    r"Sources?:\s*"
    r"|Official references:?\s*"
    r"|Official documentation:?\s*"
    r"|ChatGPT said:\s*"
    r"|Docker Docs"
    r"|Microsoft Learn"
    r"|GitHub"
    r"|xunit\.net"
    r"|TUnit official documentation"
    r"|xUnit v3: Microsoft Testing Platform"
    r"|xUnit v3: Native AOT support"
    r"|xUnit v3: Test projects are standalone.*"
    r"|Getting Started with xUnit v3"
    r"|Sharing Context Between Tests and Assembly Fixtures"
    r"|xUnit v2 to v3 Migration Guide"
    r"|Aspire testing overview\.?"
    r"|Microsoft Learn: .+"
    r"|Testcontainers for \.NET: .+"
    r")$",
    re.M,
)

PLUS_N = re.compile(r"^\+\d+\s*$", re.M)
SOURCE_INLINE = re.compile(
    r"^Source: .*(?:Docker Docs|Microsoft Learn|GitHub|xunit).*$", re.M
)

FRAMEWORK_RE = re.compile(
    r"(?:"
    r"\bXunit\b|\bNUnit\b|\bMSTest\b|\bMoq\b|\bNSubstitute\b|\bFakeItEasy\b|"
    r"\bTUnit\b|\bWebApplicationFactory\b|\bMicrosoft\.AspNetCore\b|"
    r"\bControllerBase\b|\bIActionResult\b|\bIHostedService\b|"
    r"\bDbContext\b|\bEntityFramework\b|\bTestcontainers\b|"
    r"\bFluentAssertions\b|\bShouldly\b|\bVerifyTests\b|"
    r"using Verify|Verifier\.|await Verify\(|"
    r"\bFakeTimeProvider\b|\bFakeLogger\b|\bILogger\b|\bIOptions\b|"
    r"\bIClassFixture\b|\bICollectionFixture\b|\bIAsyncLifetime\b|"
    r"\bRespawn\b|\bWireMock\b|\bICustomerRepository\b|"
    r"\[Fact\]|\[Theory\]|\[InlineData|\[MemberData|\[ClassData|"
    r"\[Test\]|\[Arguments|Mock<|It\.Is|ReturnsAsync|"
    r"ConfigureTestServices|CreatedAtActionResult|"
    r"Microsoft\.Extensions\.|"
    r"using Moq|using Xunit|using TUnit"
    r")",
    re.I,
)


def add_reviewed(text: str) -> str:
    text = re.sub(r"^status:\s*(todo|draft)\s*$", "status: done", text, flags=re.M)
    if re.search(r"^reviewed:", text, re.M):
        return re.sub(r"^reviewed:.*$", "reviewed: 2026-12-19", text, count=1, flags=re.M)
    return re.sub(r"(^status: done\n)", r"\1reviewed: 2026-12-19\n", text, count=1, flags=re.M)


def gfm_cell(s: str) -> str:
    s = s.strip()
    s = re.sub(r"^##\s+", "", s)
    s = s.replace("\n", "<br>").replace("|", "\\|")
    return s


def looks_like_cell(s: str) -> bool:
    s = s.strip()
    if not s:
        return False
    if "\n\n" in s:
        return False
    if s.startswith("```"):
        return False
    if s.startswith("### Q:") or s.startswith("### "):
        return False
    if s.startswith("#"):
        return False
    if len(s) > 400:
        return False
    if s.count("\n") > 6:
        return False
    return True


def read_row(s: str, ncols: int) -> tuple[list[str], int] | None:
    cells: list[str] = []
    pos = 0
    for i in range(ncols):
        if i < ncols - 1:
            sep = s.find(CELL_SEP, pos)
            if sep < 0:
                return None
            cell = s[pos:sep]
            if not looks_like_cell(cell):
                return None
            cells.append(cell.strip())
            pos = sep + len(CELL_SEP)
        else:
            rest = s[pos:]
            nl = rest.find("\n\n")
            if nl < 0:
                cell = rest
                if not looks_like_cell(cell):
                    return None
                cells.append(cell.strip())
                return cells, len(s)
            cell = rest[:nl]
            if not looks_like_cell(cell):
                return None
            cells.append(cell.strip())
            j = nl
            while j < len(rest) and rest[j] == "\n":
                j += 1
            return cells, pos + j
    return cells, pos


def consume_table(text: str, first_sep: int) -> tuple[int, int, str] | None:
    para = text.rfind("\n\n", 0, first_sep)
    start = 0 if para < 0 else para + 2
    first_cell = text[start:first_sep]
    if not looks_like_cell(first_cell):
        return None

    remaining = text[start:]
    hdr_end = remaining.find(ROW_SEP)
    if hdr_end < 0:
        return None
    headers = [c.strip() for c in remaining[:hdr_end].split(CELL_SEP)]
    if len(headers) < 2 or any(not looks_like_cell(h) for h in headers):
        return None
    ncols = len(headers)
    rows = [headers]
    pos = hdr_end
    while pos < len(remaining) and remaining[pos] == "\n":
        pos += 1

    while pos < len(remaining):
        got = read_row(remaining[pos:], ncols)
        if not got:
            break
        cells, consumed = got
        if len(cells) != ncols:
            break
        rows.append(cells)
        pos += consumed

    if len(rows) < 2:
        return None

    end = start + pos
    lines = [
        "| " + " | ".join(gfm_cell(c) for c in rows[0]) + " |",
        "|" + "|".join("---" for _ in rows[0]) + "|",
    ]
    for r in rows[1:]:
        lines.append("| " + " | ".join(gfm_cell(c) for c in r) + " |")
    return start, end, "\n".join(lines)


def convert_tables(text: str) -> tuple[str, int]:
    count = 0
    search_from = 0
    guard = 0
    while guard < 200:
        guard += 1
        idx = text.find(CELL_SEP, search_from)
        if idx < 0:
            break
        # skip if inside a fence
        before = text[:idx]
        if before.count("```") % 2 == 1:
            search_from = idx + 1
            continue
        got = consume_table(text, idx)
        if not got:
            search_from = idx + 1
            continue
        start, end, table = got
        text = text[:start] + table + text[end:]
        search_from = start + len(table)
        count += 1
    return text, count


def convert_numbered_headings(text: str) -> tuple[str, int]:
    parts = re.split(r"^(## .+)$", text, flags=re.M)
    out = [parts[0]]
    changed = 0
    i = 1
    while i < len(parts):
        heading = parts[i]
        body = parts[i + 1] if i + 1 < len(parts) else ""
        if heading in ("## Detailed explanation", "## Pitfalls", "## Example"):
            new_body, n = _headings_in_section(body)
            changed += n
            out.append(heading)
            out.append(new_body)
        else:
            out.append(heading)
            out.append(body)
        i += 2
    return "".join(out), changed


def _headings_in_section(body: str) -> tuple[str, int]:
    lines = body.split("\n")
    changed = 0
    i = 0
    out: list[str] = []
    in_fence = False
    while i < len(lines):
        if lines[i].startswith("```"):
            in_fence = not in_fence
            out.append(lines[i])
            i += 1
            continue
        if in_fence:
            out.append(lines[i])
            i += 1
            continue
        m = re.match(r"^(\d+)\. (.+)$", lines[i])
        if not m:
            out.append(lines[i])
            i += 1
            continue
        title = m.group(2)
        if title.startswith("**Q:"):
            out.append(lines[i])
            i += 1
            continue
        if ":" in title and len(title) > 70:
            out.append(lines[i])
            i += 1
            continue
        j = i + 1
        while j < len(lines) and lines[j] == "":
            j += 1
        next_is_numbered = j < len(lines) and re.match(r"^\d+\. ", lines[j])
        if next_is_numbered:
            out.append(lines[i])
            i += 1
            continue
        if j < len(lines) and not lines[j].startswith("#") and not lines[j].startswith("```"):
            if title.endswith(".") and len(title) > 90:
                out.append(lines[i])
                i += 1
                continue
            out.append(f"### {m.group(1)}. {title}")
            changed += 1
            i += 1
            continue
        out.append(lines[i])
        i += 1
    return "\n".join(out), changed


def strip_scrape(text: str) -> str:
    text = re.split(r"^ChatGPT said:\s*$", text, maxsplit=1, flags=re.M)[0]
    text = re.sub(r"&#x20;", " ", text)
    text = re.sub(r"^### \*\*Q:", "### Q:", text, flags=re.M)
    cleaned: list[str] = []
    for line in text.split("\n"):
        if PLUS_N.match(line):
            continue
        if SCRAPE_LINE.match(line.strip()):
            continue
        if SOURCE_INLINE.match(line):
            continue
        if line.strip() in {
            "Docker Docs",
            "Microsoft Learn",
            "GitHub",
            "xunit.net",
            "References",
        }:
            continue
        cleaned.append(line)
    text = "\n".join(cleaned)
    text = re.sub(r"\n{4,}", "\n\n\n", text)
    return text


def bullet_takeaways(text: str) -> str:
    parts = re.split(r"^(## Key takeaways)\n", text, maxsplit=1, flags=re.M)
    if len(parts) < 3:
        return text
    head, heading, body = parts[0], parts[1], parts[2]
    rest = ""
    m = re.search(r"^## ", body, re.M)
    if m:
        rest = body[m.start() :]
        body = body[: m.start()]
    lines = [ln.rstrip() for ln in body.strip("\n").split("\n")]
    items: list[str] = []
    buf: list[str] = []

    def flush() -> None:
        s = " ".join(x.strip() for x in buf).strip()
        buf.clear()
        if not s:
            return
        s = re.sub(r"^[-*]\s+", "", s)
        s = re.sub(r"^\*\*(.+?)\*\*:\s*", r"\1: ", s)
        items.append(s)

    for ln in lines:
        if not ln.strip():
            flush()
            continue
        if ln.strip().startswith("- ") or ln.strip().startswith("* "):
            flush()
            buf.append(ln.strip()[2:])
            flush()
            continue
        buf.append(ln)
    flush()
    drop_prefixes = (
        "official",
        "references",
        "microsoft learn",
        "sources",
        "tunit official",
        "xunit v2 to v3",
        "getting started",
        "sharing context",
        "aspire testing",
        "testcontainers for",
    )
    kept: list[str] = []
    for i in items:
        low = i.lower()
        if any(low.startswith(p) for p in drop_prefixes):
            continue
        kept.append(i)
    kept = kept[:4]
    if not kept:
        return text
    out = heading + "\n\n" + "\n\n".join(f"- {i}" for i in kept) + "\n"
    _ = rest
    return head + out


def preprocess_false_example_heading(text: str) -> str:
    text = text.replace("\n\n## Example\n\n\t\n\n", "\n\nExample\n\n\t\n\n")
    text = text.replace("\n\n\n\n\n## Example\n\n\t\n\n", "\n\n\n\n\nExample\n\n\t\n\n")
    text = text.replace("\n\n\t\n\n## Example\n\n\t\n\n", "\n\n\t\n\nExample\n\n\t\n\n")
    return text


def fix_followup_bold(text: str) -> str:
    text = re.sub(r"^### \*\*Q: (.+?)\*\*\s*$", r"### Q: \1", text, flags=re.M)
    text = re.sub(r"^### \*\*Q: (.+)$", r"### Q: \1", text, flags=re.M)
    return text


def tag_no_compile(text: str) -> tuple[str, int]:
    n = 0

    def repl(m: re.Match[str]) -> str:
        nonlocal n
        flags = m.group(1)
        code = m.group(2)
        if "no-compile" in flags:
            return m.group(0)
        if FRAMEWORK_RE.search(code):
            n += 1
            extra = flags.strip()
            suffix = f" {extra}" if extra else ""
            return f"```csharp no-compile{suffix}\n{code}```"
        return m.group(0)

    return re.sub(r"```csharp([^\n]*)\n([\s\S]*?)```", repl, text), n


def wrap_bare_xml(text: str) -> str:
    def repl(m: re.Match[str]) -> str:
        body = m.group(1).rstrip()
        return f"```xml\n{body}\n```\n"

    text = re.sub(
        r"(?m)^XML\n((?:<[^\n]+>\n(?:[ \t].*\n)*)+)",
        repl,
        text,
    )
    return text


def fill_q183_tags(path: Path, text: str) -> str:
    if path.name != "q183.md":
        return text
    if re.search(r"^tags:\s*\[\s*\]\s*$", text, re.M):
        text = re.sub(
            r"^tags:\s*\[\s*\]\s*$",
            "tags:\n  - moq\n  - debugging\n  - unit-testing\n  - mocking",
            text,
            count=1,
            flags=re.M,
        )
    return text


def files() -> list[Path]:
    out: list[Path] = []
    for folder in FOLDERS:
        out.extend(sorted(folder.glob("q*.md")))
    return out


def main() -> None:
    for path in files():
        original = path.read_text(encoding="utf-8")
        text = original.replace("\r\n", "\n")
        text = fill_q183_tags(path, text)
        text = preprocess_false_example_heading(text)
        text, ntables = convert_tables(text)
        text = add_reviewed(text)
        text = strip_scrape(text)
        text = fix_followup_bold(text)
        text, nheads = convert_numbered_headings(text)
        text = wrap_bare_xml(text)
        text, ncs = tag_no_compile(text)
        text = bullet_takeaways(text)
        if not text.endswith("\n"):
            text += "\n"
        leftover = text.count("\n\n\t\n\n")
        if text != original.replace("\r\n", "\n") or text != original:
            path.write_text(text, encoding="utf-8", newline="\n")
        print(
            f"{path.parent.name}/{path.name}: tables={ntables} headings={nheads} "
            f"nocompile={ncs} leftover_tabs={leftover} changed={text != original}"
        )


if __name__ == "__main__":
    main()
