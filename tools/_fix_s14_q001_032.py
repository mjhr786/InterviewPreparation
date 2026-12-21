"""One-off formatter for section14 q001-q032. Not a general content tool."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(r"f:\Projects\InterviewPreparation\InterviewPreparation")
FILES = [
    ROOT / "content/section14/domain-driven-design-fundamentals" / f"q{i:03d}.md"
    for i in range(1, 9)
] + [
    ROOT / "content/section14/ubiquitous-language" / f"q{i:03d}.md"
    for i in range(9, 17)
] + [
    ROOT / "content/section14/bounded-contexts" / f"q{i:03d}.md"
    for i in range(17, 25)
] + [
    ROOT / "content/section14/subdomains-core-supporting-and-generic" / f"q{i:03d}.md"
    for i in range(25, 33)
]

CELL_SEP = "\n\n\t\n\n"
ROW_SEP = "\n\n\n\n\n"


def add_reviewed(text: str) -> str:
    if re.search(r"^reviewed:", text, re.M):
        text = re.sub(r"^reviewed:.*$", "reviewed: 2026-12-19", text, count=1, flags=re.M)
        return text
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
    if s.startswith("```"):
        return False
    if s.startswith("### Q:"):
        return False
    # Allow a false heading that was a table header named Example
    if s.startswith("## ") and not s.startswith("## Example"):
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
            end = s.find("\n\n", pos)
            if end < 0:
                cell = s[pos:]
                if not looks_like_cell(cell):
                    return None
                cells.append(cell.strip())
                return cells, len(s)
            cell = s[pos:end]
            if not looks_like_cell(cell):
                return None
            cells.append(cell.strip())
            return cells, end
    return cells, pos


def consume_table(text: str, first_sep: int) -> tuple[int, int, str] | None:
    # first cell starts after the previous blank paragraph
    para = text.rfind("\n\n", 0, first_sep)
    if para < 0:
        start = 0
    else:
        start = para + 2
    first_cell = text[start:first_sep]
    if not looks_like_cell(first_cell):
        return None

    remaining = text[start:]
    first_row_end = remaining.find(ROW_SEP)
    if first_row_end < 0:
        # maybe a single-row table ending at \n\n after last cell
        return None
    first_row = remaining[:first_row_end]
    headers = [c.strip() for c in first_row.split(CELL_SEP)]
    if len(headers) < 2:
        return None
    if any(not looks_like_cell(h) for h in headers):
        return None
    ncols = len(headers)
    rows = [headers]
    pos = first_row_end + len(ROW_SEP)

    while pos < len(remaining):
        got = read_row(remaining[pos:], ncols)
        if not got:
            break
        cells, consumed = got
        # consumed is index into remaining[pos:], pointing at \n\n after last cell
        rows.append(cells)
        abs_end = pos + consumed
        after = remaining[abs_end:]
        if after.startswith(ROW_SEP):
            pos = abs_end + len(ROW_SEP)
            continue
        if after.startswith("\n\n"):
            pos = abs_end
            break
        pos = abs_end
        break

    if len(rows) < 2:
        return None

    end = start + pos
    lines = []
    lines.append("| " + " | ".join(gfm_cell(c) for c in rows[0]) + " |")
    lines.append("|" + "|".join("---" for _ in rows[0]) + "|")
    for r in rows[1:]:
        lines.append("| " + " | ".join(gfm_cell(c) for c in r) + " |")
    return start, end, "\n".join(lines)


def convert_tables(text: str) -> tuple[str, int]:
    count = 0
    guard = 0
    while guard < 80:
        guard += 1
        idx = text.find(CELL_SEP)
        if idx < 0:
            break
        got = consume_table(text, idx)
        if not got:
            # skip this separator so we do not loop
            text = text[:idx] + "\n\n \n\n" + text[idx + len(CELL_SEP) :]
            continue
        start, end, table = got
        text = text[:start] + table + text[end:]
        count += 1
    return text, count


HEADING_RE = re.compile(r"^(?P<n>\d+)\. (?P<title>[^\n]+)$", re.M)


def convert_numbered_headings(text: str) -> tuple[str, int]:
    """Turn standalone numbered titles (followed by a paragraph) into ### headings."""
    parts = re.split(r"^(## .+)$", text, flags=re.M)
    # parts: preamble, heading, body, heading, body...
    out = [parts[0]]
    changed = 0
    i = 1
    while i < len(parts):
        heading = parts[i]
        body = parts[i + 1] if i + 1 < len(parts) else ""
        if heading in ("## Detailed explanation", "## Pitfalls"):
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
        # same-line explanation: keep as list item
        if ":" in title and len(title) > 80:
            out.append(lines[i])
            i += 1
            continue
        # consecutive numbered list?
        j = i + 1
        while j < len(lines) and lines[j] == "":
            j += 1
        next_is_numbered = j < len(lines) and re.match(r"^\d+\. ", lines[j])
        if next_is_numbered:
            out.append(lines[i])
            i += 1
            continue
        # followed by paragraph or subheading
        if j < len(lines) and not lines[j].startswith("#") and not lines[j].startswith("```"):
            # avoid converting very long imperative sentences that are single list items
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


def main() -> None:
    for path in FILES:
        original = path.read_text(encoding="utf-8")
        text = original
        text = add_reviewed(text)
        text, ntables = convert_tables(text)
        text, nheads = convert_numbered_headings(text)
        if text != original:
            path.write_text(text, encoding="utf-8", newline="\n")
        leftover = text.count("\n\n\t\n\n")
        print(f"{path.name}: tables={ntables} headings={nheads} leftover_tabs={leftover} reviewed={'reviewed: 2026-12-19' in text}")


if __name__ == "__main__":
    main()
