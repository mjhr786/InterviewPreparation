"""One-off formatter for section16 q065-q096. Not a general content tool."""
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

CELL_SEP = "\n\n\t\n\n"
ROW_SEP = "\n\n\n\n\n"

ASPNET_MARKERS = (
    "Microsoft.AspNetCore",
    "Microsoft.Extensions.DependencyInjection",
    "Microsoft.Extensions.Hosting",
    "Microsoft.Extensions.Configuration",
    "Microsoft.Extensions.Logging",
    "Microsoft.Extensions.Options",
    "Microsoft.EntityFrameworkCore",
    "Microsoft.IdentityModel",
    "System.IdentityModel.Tokens.Jwt",
    "Microsoft.Data.Sqlite",
    "Npgsql",
    "WebApplication",
    "WebApplicationFactory",
    "IWebHostBuilder",
    "TestServer",
    "ControllerBase",
    "IActionResult",
    "ActionResult",
    "HttpContext",
    "DefaultHttpContext",
    "IResult",
    "TypedResults",
    "Results<",
    "AuthenticationHandler",
    "IAntiforgery",
    "JwtBearer",
    "AddAuthentication",
    "AddAuthorization",
    "AddControllers",
    "MapGet",
    "MapPost",
    "MapControllers",
    "[Fact]",
    "[Theory]",
    "Xunit",
    "using Xunit",
    "using Moq",
    "Moq.",
    "NSubstitute",
    "FluentAssertions",
    "IClassFixture",
    "ICollectionFixture",
    "ConfigureTestServices",
    "CreateClient()",
    "StatusCodes.",
    "OkObjectResult",
    "NotFoundResult",
    "BadRequestObjectResult",
    "ValidationProblemDetails",
    "ProblemDetails",
    "FromServices",
    "FromBody",
    "FromQuery",
    "[ApiController]",
    "[Authorize",
    "[HttpGet",
    "[HttpPost",
    "IHostEnvironment",
    "IWebHostEnvironment",
)

SCRAPE_LINE = re.compile(
    r"^(?:ChatGPT said:|Sources:|Official reference:?|Official documentation:.*|"
    r"Microsoft Learn.*|Reqnroll Documentation.*|docs\.reqnroll\.net.*|"
    r"Cucumber\s*$|GitHub\s*$|\+\d+\s*)$",
    re.I,
)


def add_reviewed(text: str) -> str:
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
    if s.startswith("```"):
        return False
    if s.startswith("### Q:"):
        return False
    if s.startswith("## ") and not s.startswith("## Example"):
        return False
    if len(s) > 500:
        return False
    if s.count("\n") > 8:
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
    while guard < 80:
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
        title = m.group(2).strip()
        if title.startswith("**") and title.endswith("**"):
            out.append(line)
            i += 1
            continue
        if ":" in title and len(title) > 80:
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


def strip_scrape(text: str) -> tuple[str, int]:
    lines = text.split("\n")
    out: list[str] = []
    n = 0
    i = 0
    while i < len(lines):
        raw = lines[i].strip()
        if SCRAPE_LINE.match(raw) or re.fullmatch(r"\+\d+", raw):
            n += 1
            i += 1
            while i < len(lines) and lines[i].strip() == "":
                i += 1
            continue
        if raw.lower().startswith("official reference"):
            n += 1
            i += 1
            while i < len(lines) and (
                lines[i].strip() == ""
                or lines[i].strip().startswith("Microsoft Learn")
                or lines[i].strip().startswith("Official")
            ):
                i += 1
            continue
        out.append(lines[i])
        i += 1
    # collapse 3+ blank lines
    cleaned = re.sub(r"\n{3,}", "\n\n", "\n".join(out))
    return cleaned, n


def tag_no_compile(text: str) -> tuple[str, int]:
    n = 0

    def repl(m: re.Match[str]) -> str:
        nonlocal n
        info = m.group(1)
        body = m.group(2)
        if "no-compile" in info:
            return m.group(0)
        if any(marker in body or marker in info for marker in ASPNET_MARKERS):
            n += 1
            return f"```csharp no-compile\n{body}```"
        return m.group(0)

    new = re.sub(r"```csharp([^\n]*)\n([\s\S]*?)```", repl, text)
    return new, n


def bullets_takeaways(text: str) -> tuple[str, int]:
    m = re.search(r"^## Key takeaways\n", text, re.M)
    if not m:
        return text, 0
    start = m.end()
    nxt = re.search(r"^## ", text[start:], re.M)
    end = start + nxt.start() if nxt else len(text)
    section = text[start:end]
    if re.search(r"^\s*- ", section, re.M):
        bullets = [ln for ln in section.split("\n") if ln.strip().startswith("- ")]
        if len(bullets) <= 4:
            return text, 0
        # keep first 3 and merge rest into 4th
        merged = bullets[3][2:].strip()
        for extra in bullets[4:]:
            merged += " " + extra[2:].strip()
        new_bullets = bullets[:3] + ["- " + merged]
        # rebuild section preserving non-bullet trailing notes by dropping extras
        new_section = "\n".join(new_bullets) + "\n"
        return text[:start] + new_section + text[end:], 1

    paras = [p.strip() for p in re.split(r"\n\s*\n", section.strip()) if p.strip()]
    paras = [p for p in paras if not p.startswith("```") and not p.startswith("#")]
    if not paras:
        return text, 0
    if len(paras) > 4:
        rest = " ".join(paras[3:])
        paras = paras[:3] + [rest]
    new_section = "\n\n".join("- " + p.replace("\n", " ") for p in paras) + "\n"
    return text[:start] + "\n" + new_section + ("\n" if not text[end:end + 1] else "") + text[end:], 1


def fence_gherkin(text: str) -> tuple[str, int]:
    n = 0
    # unfenced blocks starting with "gherkin" then Feature:
    pattern = re.compile(
        r"(?m)^(gherkin)\n(Feature:[\s\S]*?)(?=\n(?:```|TDD implementation|Corresponding C#|## |\Z))",
    )

    def repl(m: re.Match[str]) -> str:
        nonlocal n
        n += 1
        body = m.group(2).rstrip()
        return f"```gherkin\n{body}\n```\n"

    return pattern.sub(repl, text), n


def main() -> None:
    for path in FILES:
        original = path.read_text(encoding="utf-8")
        text = original
        text = add_reviewed(text)
        text, ntables = convert_tables(text)
        text, nheads = convert_numbered_headings(text)
        text, nscrape = strip_scrape(text)
        text, ntag = tag_no_compile(text)
        text, ntake = bullets_takeaways(text)
        text, ngher = fence_gherkin(text)
        text = re.sub(r"\n{3,}", "\n\n", text)
        if not text.endswith("\n"):
            text += "\n"
        if text != original:
            path.write_text(text, encoding="utf-8", newline="\n")
        leftover = text.count("\n\n\t\n\n")
        print(
            f"{path.name}: tables={ntables} heads={nheads} scrape={nscrape} "
            f"nocompile={ntag} take={ntake} gherkin={ngher} leftover_tabs={leftover}"
        )


if __name__ == "__main__":
    main()
