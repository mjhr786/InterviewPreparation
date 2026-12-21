"""One-off formatter for section15 q257-q304. Not a general content tool."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(r"f:\Projects\InterviewPreparation\InterviewPreparation")
FILES = [
    ROOT / "content/section15/daemon-logging-drivers-and-live-restore" / f"q{i:03d}.md"
    for i in range(257, 265)
] + [
    ROOT / "content/section15/image-lifecycle-save-load-commit-and-exit-codes" / f"q{i:03d}.md"
    for i in range(265, 273)
] + [
    ROOT / "content/section15/gpu-windows-isolation-and-compose-watch" / f"q{i:03d}.md"
    for i in range(273, 281)
] + [
    ROOT / "content/section15/supply-chain-attestations-and-registry-operations" / f"q{i:03d}.md"
    for i in range(281, 289)
] + [
    ROOT / "content/section15/more-glassdoor-and-company-prompts" / f"q{i:03d}.md"
    for i in range(289, 297)
] + [
    ROOT / "content/section15/more-production-drills-and-anti-patterns" / f"q{i:03d}.md"
    for i in range(297, 305)
]

CELL_SEP = "\n\n\t\n\n"
ROW_SEP = "\n\n\n\n\n"

SCRAPE_LINE = re.compile(
    r"^(?:"
    r"Docker Docs"
    r"|Microsoft Learn"
    r"|The Linux Kernel documentation"
    r"|NVIDIA Container Toolkit"
    r"|developer\.toradex\.com"
    r"|developer\.nvidia\.com"
    r"|learning\.oreilly\.com"
    r"|packtpub\.com"
    r"|medium\.com"
    r"|Sigstore"
    r"|Docker"
    r"|Sources:\s*"
    r"|\+\d+"
    r")\s*$"
)


def add_reviewed(text: str) -> str:
    if re.search(r"^reviewed:", text, re.M):
        return re.sub(r"^reviewed:.*$", "reviewed: 2026-12-19", text, count=1, flags=re.M)
    if re.search(r"^status: done\n", text, re.M):
        return re.sub(r"(^status: done\n)", r"\1reviewed: 2026-12-19\n", text, count=1, flags=re.M)
    return text


def strip_scrape(text: str) -> str:
    lines = text.split("\n")
    out: list[str] = []
    for line in lines:
        if SCRAPE_LINE.match(line.strip()):
            continue
        out.append(line)
    text = "\n".join(out)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text


def collapse_empty_fences(text: str) -> str:
    # Empty language fence immediately followed by the same language fence.
    return re.sub(
        r"```(dockerfile|bash|yaml|json|text)\n\n```\n```\1\n",
        r"```\1\n",
        text,
    )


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
    para = text.rfind("\n\n", 0, first_sep)
    start = 0 if para < 0 else para + 2
    first_cell = text[start:first_sep]
    if not looks_like_cell(first_cell):
        return None

    remaining = text[start:]
    first_row_end = remaining.find(ROW_SEP)
    if first_row_end < 0:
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
    lines = [
        "| " + " | ".join(gfm_cell(c) for c in rows[0]) + " |",
        "|" + "|".join("---" for _ in rows[0]) + "|",
    ]
    for r in rows[1:]:
        lines.append("| " + " | ".join(gfm_cell(c) for c in r) + " |")
    return start, end, "\n".join(lines)


def convert_tables(text: str) -> tuple[str, int]:
    count = 0
    guard = 0
    while guard < 120:
        guard += 1
        idx = text.find(CELL_SEP)
        if idx < 0:
            break
        got = consume_table(text, idx)
        if not got:
            text = text[:idx] + "\n\n \n\n" + text[idx + len(CELL_SEP) :]
            continue
        start, end, table = got
        text = text[:start] + table + text[end:]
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
        if heading in ("## Detailed explanation", "## Example", "## Pitfalls"):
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
        if ":" in title and len(title) > 80:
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


def report(path: Path, text: str) -> None:
    leftover = text.count("\n\n\t\n\n")
    take = re.split(r"^## Key takeaways\s*$", text, maxsplit=1, flags=re.M)
    n_take = 0
    if len(take) == 2:
        body = take[1].split("\n## ")[0]
        n_take = len(re.findall(r"(?m)^(?:- |\* |\d+\. )", body.strip() + "\n") or [])
        # also count non-empty paragraphs that look like bullets without markers
        paras = [p.strip() for p in re.split(r"\n\s*\n", body.strip()) if p.strip()]
        # if no markdown bullets, count short paragraphs before Official
        if n_take == 0:
            n_take = sum(1 for p in paras if not p.lower().startswith("official") and not p.startswith("```"))
    fu = re.split(r"^## Follow-up questions\s*$", text, maxsplit=1, flags=re.M)
    short_fu: list[str] = []
    n_fu = 0
    if len(fu) == 2:
        items = re.split(r"^### ", fu[1], flags=re.M)[1:]
        n_fu = len(items)
        for item in items:
            ans = "\n".join(item.split("\n")[1:]).strip()
            if len(ans) < 40:
                q = item.split("\n", 1)[0][:60]
                short_fu.append(f"{q} ({len(ans)})")
    tags = re.search(r"^tags:\n((?:  - .+\n)*)", text, re.M)
    empty_tags = (not tags) or tags.group(1).strip() == ""
    emdash = "—" in text or "–" in text
    scrape = bool(SCRAPE_LINE.search("\n".join(line.strip() for line in text.splitlines())))
    print(
        f"{path.name}: leftover_tabs={leftover} takeaways~{n_take} followups={n_fu} "
        f"short_fu={short_fu or '-'} empty_tags={empty_tags} emdash={emdash} scrape={scrape}"
    )


def main() -> None:
    for path in FILES:
        original = path.read_text(encoding="utf-8")
        text = original
        text = add_reviewed(text)
        text, ntables = convert_tables(text)
        text, nheads = convert_numbered_headings(text)
        text = strip_scrape(text)
        text = collapse_empty_fences(text)
        if text != original:
            path.write_text(text, encoding="utf-8", newline="\n")
        print(f"{path.name}: tables={ntables} headings={nheads} written={text != original}")
        report(path, text)


if __name__ == "__main__":
    main()
