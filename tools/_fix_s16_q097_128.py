"""One-off formatter for section16 q097-q128. Not a general content tool."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(r"f:\Projects\InterviewPreparation\InterviewPreparation")
CONTENT = ROOT / "content" / "section16"

FILES = [
    CONTENT / "database-integration-tests-testcontainers-and-respawn" / f"q{n:03d}.md"
    for n in range(97, 105)
] + [
    CONTENT / "testing-async-time-ioptions-and-ilogger" / f"q{n:03d}.md"
    for n in range(105, 113)
] + [
    CONTENT / "testing-httpclient-background-services-and-messaging" / f"q{n:03d}.md"
    for n in range(113, 121)
] + [
    CONTENT / "coverage-mutation-testing-and-test-quality" / f"q{n:03d}.md"
    for n in range(121, 129)
]

CELL_SEP = "\n\n\t\n\n"
ROW_SEP = "\n\n\n"

SCRAPE_LINE = re.compile(
    r"^(?:"
    r"Sources?:\s*"
    r"|Official references:?\s*"
    r"|Official documentation:?\s*"
    r"|ChatGPT said:\s*"
    r"|Docker Docs"
    r"|Microsoft Learn"
    r"|GitHub"
    r"|WireMock"
    r"|Quartz\.NET"
    r"|Hangfire Documentation"
    r"|Testcontainers for \.NET"
    r"|Respawn documentation and examples"
    r"|Respawn official GitHub repository and documentation"
    r"|Respawn release history and API changes"
    r"|Testcontainers for \.NET:.*$"
    r"|Docker: Getting started with Testcontainers for \.NET\.?"
    r"|Docker: Testcontainers for \.NET guide\.?"
    r"|Testcontainers: Wait strategies\.?"
    r"|Microsoft Learn:.*$"
    r"|Microsoft \.NET Blog:.*$"
    r"|WireMock\.Net(?:\.Testcontainers)? documentation"
    r"|WireMock\.Net GitHub repository"
    r")$",
    re.M,
)

PLUS_N = re.compile(r"^\+\d+\s*$", re.M)

NO_COMPILE = re.compile(
    r"(?:using\s+(?:Xunit|Testcontainers|Moq|MassTransit|NServiceBus|Npgsql|"
    r"Respawn|WireMock|Hangfire|Quartz|Confluent|Azure\.|RabbitMQ|"
    r"Microsoft\.(?:EntityFrameworkCore|Extensions|AspNetCore|Data\.(?:SqlClient|Sqlite)))"
    r"|\[Fact\]|\[Theory|IAsyncLifetime|IClassFixture|ICollectionFixture"
    r"|BackgroundService|IHostedService|WebApplicationFactory"
    r"|FakeTimeProvider|FakeLogger|IOptions(?:Snapshot|Monitor)?"
    r"|ILogger<|UseInMemoryDatabase|UseSqlServer|UseNpgsql|UseSqlite"
    r"|AddHttpClient|IDistributedCache|AddStackExchangeRedisCache"
    r"|GetConnectionString\(\)|Respawner|MsSqlBuilder|PostgreSqlBuilder"
    r"|RabbitMqBuilder|KafkaBuilder|RedisBuilder|ServiceBusBuilder"
    r"|WireMockServer|AddMassTransitTestHarness|RecurringJob"
    r"|TriggerBuilder|Host\.Create|services\.AddSingleton<TimeProvider)"
)

FORMULA_BLOCKS = [
    (
        re.compile(
            r"Line\s+Coverage\s*\n=\nExecuted[^\n]*\nTotal[^\n]*\n×\n100\n"
            r"Line\s+Coverage=\nTotal[^\n]*\nExecuted[^\n]*\n\t​\n\n×100",
            re.S,
        ),
        "Line coverage = (executed executable lines / total executable lines) * 100.",
    ),
]


def add_reviewed(text: str) -> str:
    text = re.sub(r"^status:\s*draft\s*$", "status: done", text, flags=re.M)
    if re.search(r"^reviewed:", text, re.M):
        return re.sub(r"^reviewed:.*$", "reviewed: 2026-12-19", text, count=1, flags=re.M)
    return re.sub(
        r"(^status: done\n)",
        r"\1reviewed: 2026-12-19\n",
        text,
        count=1,
        flags=re.M,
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
    while guard < 400:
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
    in_fence = False
    while i < len(lines):
        line = lines[i]
        if line.startswith("```"):
            in_fence = not in_fence
            out.append(line)
            i += 1
            continue
        if in_fence:
            out.append(line)
            i += 1
            continue
        m = re.match(r"^(\d+)\. (.+)$", line)
        if not m:
            out.append(line)
            i += 1
            continue
        title = m.group(2)
        if title.startswith("**Q:"):
            out.append(line)
            i += 1
            continue
        j = i + 1
        while j < len(lines) and lines[j] == "":
            j += 1
        next_is_numbered = j < len(lines) and re.match(r"^\d+\. ", lines[j])
        if next_is_numbered:
            out.append(line)
            i += 1
            continue
        if j < len(lines) and not lines[j].startswith("#") and not lines[j].startswith("```"):
            if title.endswith(".") and len(title) > 90:
                out.append(line)
                i += 1
                continue
            out.append(f"### {m.group(1)}. {title}")
            changed += 1
            i += 1
            continue
        out.append(line)
        i += 1
    return "\n".join(out), changed


def promote_bare_headings(text: str) -> str:
    """Turn unheaded section titles after Detailed explanation into ### headings."""
    parts = re.split(r"^(## Detailed explanation)\n", text, maxsplit=1, flags=re.M)
    if len(parts) < 3:
        return text
    head, heading, rest = parts[0], parts[1], parts[2]
    nxt = re.search(r"^## ", rest, re.M)
    body, tail = (rest[: nxt.start()], rest[nxt.start() :]) if nxt else (rest, "")
    lines = body.split("\n")
    out: list[str] = []
    in_fence = False
    for i, line in enumerate(lines):
        if line.startswith("```"):
            in_fence = not in_fence
            out.append(line)
            continue
        if in_fence:
            out.append(line)
            continue
        if (
            line
            and not line.startswith("#")
            and not line.startswith("- ")
            and not line.startswith("|")
            and not line.startswith(">")
            and not re.match(r"^\d+\. ", line)
            and line[0].isupper()
            and line.endswith("?")
            and len(line) < 90
            and i + 1 < len(lines)
            and lines[i + 1] == ""
        ):
            out.append(f"### {line}")
            continue
        out.append(line)
    return head + heading + "\n" + "\n".join(out) + tail


def strip_scrape(text: str) -> str:
    text = re.split(r"^ChatGPT said:\s*$", text, maxsplit=1, flags=re.M)[0]
    text = re.sub(r"&#x20;", " ", text)
    text = re.sub(r"<text[^>]*>Result: Deadlock\.</text>", "Result: deadlock.", text)
    cleaned: list[str] = []
    for line in text.split("\n"):
        stripped = line.strip()
        if PLUS_N.match(stripped):
            continue
        if SCRAPE_LINE.match(stripped):
            continue
        if stripped in {
            "Docker Docs",
            "Microsoft Learn",
            "GitHub",
            "WireMock",
            "Quartz.NET",
            "Hangfire Documentation",
            "Testcontainers for .NET",
        }:
            continue
        cleaned.append(line)
    text = "\n".join(cleaned)
    text = re.sub(r"\n{4,}", "\n\n\n", text)
    return text.rstrip() + "\n"


def tag_no_compile(text: str) -> tuple[str, int]:
    n = 0

    def repl(m: re.Match[str]) -> str:
        nonlocal n
        info, body = m.group(1), m.group(2)
        if "no-compile" in info:
            return m.group(0)
        if NO_COMPILE.search(body):
            n += 1
            return f"```csharp no-compile{info[len('csharp'):] if info.startswith('csharp') else ''}\n{body}```"
        return m.group(0)

    return re.sub(r"```(csharp[^\n]*)\n([\s\S]*?)```", repl, text), n


def xml_itemgroups(text: str) -> str:
    text = re.sub(
        r"(?m)^XML\n(<ItemGroup>[\s\S]*?</ItemGroup>\n)",
        r"```xml\n\1```\n",
        text,
    )
    return text


def fix_formulas(text: str) -> str:
    # Flatten scraped stacked formulas into one-line prose.
    text = re.sub(
        r"Line\s+Coverage\n=\nExecuted[^\n]*\nTotal[^\n]*\n×\n100\n"
        r"Line\s+Coverage=\nTotal[^\n]*\nExecuted[^\n]*\n\s*​?\n?\n?×100(?:\n=\n80\n%\nLine\s+Coverage=\n200\n160\n\s*​?\n?\n?×100=80%)?",
        "Line coverage = (executed executable lines / total executable lines) * 100.",
        text,
    )
    text = re.sub(
        r"Line\s+Coverage\n=\nExecuted[^\n]*\nTotal[^\n]*\n×\n100\n"
        r"Line\s+Coverage=\nTotal[^\n]*\nExecuted[^\n]*\n\s*.*\n×100",
        "Line coverage = (executed executable lines / total executable lines) * 100.",
        text,
    )
    text = re.sub(
        r"Branch\s+Coverage\n=\nExecuted[^\n]*\nTotal[^\n]*\n×\n100\n"
        r"Branch\s+Coverage=\nTotal[^\n]*\nExecuted[^\n]*\n\s*.*\n×100",
        "Branch coverage = (executed branch outcomes / total branch outcomes) * 100.",
        text,
    )
    # Mutation score stacked dumps: collapse remaining isolated unicode formula lines
    text = re.sub(r"(?m)^𝑀\n", "", text)
    text = re.sub(r"(?m)^𝑢\n", "", text)
    text = re.sub(r"(?m)^𝑡\n", "", text)
    text = re.sub(r"(?m)^𝑎\n", "", text)
    text = re.sub(r"(?m)^𝑖\n", "", text)
    text = re.sub(r"(?m)^𝑜\n", "", text)
    text = re.sub(r"(?m)^𝑛\n", "", text)
    text = re.sub(r"(?m)^𝑆\n", "", text)
    text = re.sub(r"(?m)^𝑐\n", "", text)
    text = re.sub(r"(?m)^𝑟\n", "", text)
    text = re.sub(r"(?m)^𝑒\n", "", text)
    text = re.sub(r"(?m)^𝐾\n", "", text)
    text = re.sub(r"(?m)^𝑙\n", "", text)
    text = re.sub(r"(?m)^𝑑\n", "", text)
    text = re.sub(r"(?m)^𝑉\n", "", text)
    text = re.sub(r"(?m)^𝐸\n", "", text)
    text = re.sub(r"(?m)^𝑞\n", "", text)
    text = re.sub(r"(?m)^𝑥\n", "", text)
    text = re.sub(r"(?m)^Original\n\(\n𝑥\n\)\n=\nMutant\n\(\n𝑥\n\)\nOriginal\(x\)=Mutant\(x\)", "Original(x) = Mutant(x)", text)
    text = re.sub(
        r"Mutation\s+Score\n=\nKilled[^\n]*\n(?:Valid|Total)[^\n]*\n(?:−\nEquivalent[^\n]*\n)?×\n100\n"
        r"Mutation\s+Score=\n[^\n]+\nKilled[^\n]*\n\s*.*\n×100",
        "Mutation score = killed mutants / (valid mutants - equivalent mutants) * 100.",
        text,
    )
    text = re.sub(
        r"Mutation\s+Score\n=\nKilled[^\n]*\n(?:Valid|Total)[^\n]*\n−\nEquivalent[^\n]*\n×\n100\n"
        r"Mutation\s+Score=\n[^\n]+\nKilled[^\n]*\n\s*.*\n×100",
        "Mutation score = killed mutants / (valid mutants - equivalent mutants) * 100.",
        text,
    )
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
    raw = [ln.rstrip() for ln in body.strip("\n").split("\n")]
    items: list[str] = []
    buf: list[str] = []

    def flush() -> None:
        s = " ".join(x.strip() for x in buf).strip()
        buf.clear()
        if not s:
            return
        s = re.sub(r"^[-*]\s+", "", s)
        if s.lower().startswith("references"):
            return
        items.append(s)

    for ln in raw:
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
    items = [i for i in items if i and "documentation" not in i.lower()]
    items = items[:4]
    out = heading + "\n\n" + "\n".join(f"- {i}" for i in items) + "\n"
    return head + out


def process_pass2(path: Path) -> dict[str, int | str]:
    original = path.read_text(encoding="utf-8")
    text = original.replace("\n\n## Example\n\n\t\n\n", "\n\nExample\n\n\t\n\n")
    text, tables = convert_tables(text)
    text = bullet_takeaways(text)
    text = fix_formulas(text)
    text = re.sub(r"\n{4,}", "\n\n\n", text)
    if not text.endswith("\n"):
        text += "\n"
    if text != original:
        path.write_text(text, encoding="utf-8")
    return {"file": path.name, "tables": tables, "changed": int(text != original)}


def main() -> None:
    for p in FILES:
        stats = process_pass2(p)
        print(f"{stats['file']}: tables={stats['tables']} changed={stats['changed']}")


if __name__ == "__main__":
    main()
