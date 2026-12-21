"""One-off formatter for section15 q169-q216. Not a general content tool."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(r"f:\Projects\InterviewPreparation\InterviewPreparation")
CONTENT = ROOT / "content" / "section15"

FOLDERS = [
    CONTENT / "production-scenarios-and-follow-ups",
    CONTENT / "when-docker-is-overkill",
    CONTENT / "tooling-and-docker-in-2026",
    CONTENT / "anti-patterns-and-interview-discipline",
    CONTENT / "debugging-containers-and-incident-response",
]

CELL_SEP = "\n\n\t\n\n"
ROW_SEP = "\n\n\n\n\n"

SCRAPE_LINE = re.compile(
    r"^(?:"
    r"Sources?:\s*"
    r"|Official references:?\s*"
    r"|Official documentation:?\s*"
    r"|Official Docker Engine documentation\.?"
    r"|Official Microsoft \.NET container documentation\.?"
    r"|Docker Engine 29 release notes\.?"
    r"|Containerd image store documentation\.?"
    r"|Docker: Containerd image store with Docker Engine"
    r"|Docker Desktop: Containerd image store"
    r"|Docker HEALTHCHECK reference"
    r"|Microsoft: ASP.NET Core Health Checks"
    r"|\.NET application publishing overview"
    r"|\.NET single-file deployment"
    r"|Podman official documentation"
    r"|gasbugs\.tistory\.com"
    r"|ChatGPT said:\s*"
    r"|Docker Docs"
    r"|Microsoft Learn"
    r"|Sigstore"
    r"|GitHub"
    r"|Source: Docker containerd image store documentation\.\s*"
    r"|Source: Containerd image store\.\s*"
    r"|Source: Docker Engine 29 release notes\.\s*"
    r")$",
    re.M,
)

PLUS_N = re.compile(r"^\+\d+\s*$", re.M)
SOURCE_INLINE = re.compile(
    r"^Source: .*(?:Docker Docs|Microsoft Learn|Sigstore|GitHub).*$", re.M
)


def add_reviewed(text: str) -> str:
    text = re.sub(r"^status:\s*draft\s*$", "status: done", text, flags=re.M)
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
    """Parse one row. Returns (cells, index_just_after_trailing_newlines)."""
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
        # fall back: read until we cannot continue as cells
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
    while i < len(lines):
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
            # pitfall-style short title with following command
            if lines[i].startswith("1. ") and "without" in title.lower() and len(title) < 80:
                pass
            out.append(f"### {m.group(1)}. {title}")
            changed += 1
            i += 1
            continue
        out.append(lines[i])
        i += 1
    return "\n".join(out), changed


def strip_scrape(text: str) -> str:
    # Drop ChatGPT dump after takeaways
    text = re.split(r"^ChatGPT said:\s*$", text, maxsplit=1, flags=re.M)[0]
    text = re.sub(r"&#x20;", " ", text)
    text = re.sub(r"^### \*\*Q:", "### Q:", text, flags=re.M)
    text = re.sub(r"^### \*\*(\d+)\.", r"### \1.", text, flags=re.M)
    # Isolated citation leftovers
    cleaned: list[str] = []
    for line in text.split("\n"):
        if PLUS_N.match(line):
            continue
        if SCRAPE_LINE.match(line.strip()):
            continue
        if SOURCE_INLINE.match(line):
            continue
        if line.strip() in {"Docker Docs", "Microsoft Learn", "Sigstore", "GitHub"}:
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
    # stop at next heading if any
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
    items = [i for i in items if i and not i.lower().startswith("official")]
    items = items[:4]
    out = heading + "\n\n" + "\n\n".join(f"- {i}" for i in items) + "\n"
    if rest.strip():
        # leftover after takeaways is scrape; drop it
        pass
    return head + out


def preprocess_false_example_heading(text: str) -> str:
    # q201: table cell became ## Example
    text = text.replace("\n\n## Example\n\n\t\n\n", "\n\nExample\n\n\t\n\n")
    text = text.replace("\n\n\n\n\n## Example\n\n\t\n\n", "\n\n\n\n\nExample\n\n\t\n\n")
    return text


def fix_followup_bold(text: str) -> str:
    text = re.sub(r"^### \*\*Q: (.+?)\*\*\s*$", r"### Q: \1", text, flags=re.M)
    text = re.sub(r"^### \*\*Q: (.+)$", r"### Q: \1", text, flags=re.M)
    return text


def files() -> list[Path]:
    out: list[Path] = []
    for folder in FOLDERS:
        out.extend(sorted(folder.glob("q*.md")))
    return [p for p in out if p.name != "q178.md"]


def main() -> None:
    for path in files():
        original = path.read_text(encoding="utf-8")
        text = original
        text = preprocess_false_example_heading(text)
        text, ntables = convert_tables(text)
        text = add_reviewed(text)
        text = strip_scrape(text)
        text = fix_followup_bold(text)
        text, nheads = convert_numbered_headings(text)
        text = bullet_takeaways(text)
        text = text.replace("\r\n", "\n")
        if not text.endswith("\n"):
            text += "\n"
        leftover = text.count("\n\n\t\n\n")
        if text != original:
            path.write_text(text, encoding="utf-8", newline="\n")
        print(
            f"{path.parent.name}/{path.name}: tables={ntables} headings={nheads} "
            f"leftover_tabs={leftover} changed={text != original}"
        )


if __name__ == "__main__":
    main()
