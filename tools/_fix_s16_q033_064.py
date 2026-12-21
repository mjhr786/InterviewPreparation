"""One-off formatter for section16 q033-q064. Not a general content tool."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(r"f:\Projects\InterviewPreparation\InterviewPreparation")
CONTENT = ROOT / "content" / "section16"

FILES = [
    CONTENT / "xunit-facts-theories-and-lifecycle" / f"q{n:03d}.md"
    for n in range(33, 41)
] + [
    CONTENT / "assertions-fluentassertions-and-verify" / f"q{n:03d}.md"
    for n in range(41, 49)
] + [
    CONTENT / "test-doubles-mocks-stubs-fakes-and-spies" / f"q{n:03d}.md"
    for n in range(49, 57)
] + [
    CONTENT / "moq-nsubstitute-and-fakeiteasy" / f"q{n:03d}.md"
    for n in range(57, 65)
]

# Drafts written by hand; still run reviewed/no-compile/scrape, skip table heuristics if already GFM.
HAND_WRITTEN = {"q035.md", "q036.md", "q058.md"}

CELL_SEP = "\n\n\t\n\n"
ROW_SEP = "\n\n\n\n\n"

SCRAPE_LINE = re.compile(
    r"^(?:"
    r"Sources?:\s*"
    r"|Official references:?\s*"
    r"|Official repository:.*Verify.*"
    r"|Official documentation:.*Verify.*"
    r"|xUnit v3 FactAttribute"
    r"|xUnit v3 What's New"
    r"|xUnit Analyzer xUnit1004"
    r"|Running xUnit Tests in MSBuild"
    r"|ChatGPT said:\s*"
    r"|Microsoft Learn"
    r"|GitHub"
    r")$",
    re.M,
)

PLUS_N = re.compile(r"^\+\d+\s*$", re.M)

TEST_LIB = re.compile(
    r"(?:"
    r"\bXunit\b|\bMoq\b|\bFluentAssertions\b|\bShouldly\b|\bNSubstitute\b|"
    r"\bFakeItEasy\b|\bVerifyXunit\b|\bVerifier\b|"
    r"\bITestOutputHelper\b|\bIClassFixture\b|\bICollectionFixture\b|"
    r"\bMockBehavior\b|\bMockException\b|\bMockSequence\b|"
    r"Microsoft\.AspNetCore|Microsoft\.EntityFrameworkCore|"
    r"Microsoft\.Extensions\.Options|Microsoft\.Extensions\.DependencyInjection|"
    r"\bWebApplicationFactory\b|\bProblemDetails\b|\bIHttpClientFactory\b|"
    r"\bAddHttpClient\b|\bTestcontainers\b|\bUsesVerify\b|"
    r"\[Fact\]|\[Theory\]|\[InlineData|"
    r"\bSubstitute\.For\b|\bIt\.IsAny\b|\bIt\.Is<|\bItExpr\b|"
    r"\bArg\.Any\b|\bArg\.Is\b|\bA\.CallTo\b|"
    r"\bDbSet\b|\bDbContext\b|\bToListAsync\b|"
    r"\bCollectionDefinition\b|\bCollectionBehavior\b|"
    r"\bIOptions\b|\bOptions\.Create\b|"
    r"\bHttpContext\b|\bIConfiguration\b"
    r")"
)

BCL_OK_OVERRIDE = re.compile(
    r"public static (async )?(void|Task) Main\s*\("
)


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
        if ":" in title and len(title) > 90:
            out.append(lines[i])
            i += 1
            continue
        j = i + 1
        while j < len(lines) and lines[j] == "":
            j += 1
        next_is_numbered = j < len(lines) and re.match(r"^\d+\. ", lines[j])
        # Consecutive short numbered items with no following prose look like a list.
        if next_is_numbered and (j == i + 1 or (j == i + 2 and lines[i + 1] == "")):
            # If the next numbered line is immediately after (or one blank), it may still
            # be a heading if this title is short and the following numbered item is also
            # a section title. Prefer converting when title looks like a heading.
            if len(title) < 80 and not title.endswith(".") and title[0].isupper():
                pass
            else:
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
    cleaned: list[str] = []
    for line in text.split("\n"):
        if PLUS_N.match(line):
            continue
        if SCRAPE_LINE.match(line.strip()):
            continue
        if line.strip() in {"Docker Docs", "Microsoft Learn", "GitHub", "+1"}:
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
    items = [i for i in items if i and not i.lower().startswith("official")]
    items = items[:4]
    out = heading + "\n\n" + "\n".join(f"- {i}" for i in items) + "\n"
    return head + out + rest


def tag_no_compile(text: str) -> str:
    def repl(m: re.Match[str]) -> str:
        header, body = m.group(1), m.group(2)
        if "no-compile" in header:
            return m.group(0)
        if TEST_LIB.search(body):
            return f"```csharp no-compile\n{body}```"
        return m.group(0)

    return re.sub(r"```csharp([^\n]*)\n(.*?)```", repl, text, flags=re.S)


def fix_followups(text: str) -> str:
    text = re.sub(r"^### \*\*Q: (.+?)\*\*\s*$", r"### Q: \1", text, flags=re.M)
    text = re.sub(r"^### \*\*Q: (.+)$", r"### Q: \1", text, flags=re.M)
    # Bare Q: under Follow-up questions
    parts = re.split(r"^(## Follow-up questions)\n", text, maxsplit=1, flags=re.M)
    if len(parts) < 3:
        return text
    head, heading, body = parts[0], parts[1], parts[2]
    rest = ""
    m = re.search(r"^## ", body, re.M)
    if m:
        rest = body[m.start() :]
        body = body[: m.start()]
    body = re.sub(r"^Q: ", "### Q: ", body, flags=re.M)
    return head + heading + "\n" + body + rest


def preprocess_false_example_heading(text: str) -> str:
    text = text.replace("\n\n## Example\n\n\t\n\n", "\n\nExample\n\n\t\n\n")
    text = text.replace("\n\n\n\n\n## Example\n\n\t\n\n", "\n\n\n\n\nExample\n\n\t\n\n")
    return text


def fix_broken_fences(text: str, name: str) -> str:
    # Attribute split: [Fact(\n```\n        Skip
    text = re.sub(
        r"(\[Fact\(\s*)\n```\n(\s+Skip\s*=)",
        r"\1\n\2",
        text,
    )
    # Object initializer split after a property assignment
    text = re.sub(
        r"(Id = orderId,)\n```\n(\s+CustomerId = )",
        r"\1\n\2",
        text,
    )
    if name == "q045.md":
        text = text.replace(
            "actual.Should().Be(0.3);\n\nInstead, use approximate equality:\n```\n```csharp\n"
            "actual.Should().BeApproximately(0.3, 0.000001);\n```",
            "actual.Should().Be(0.3);\n```\n\nInstead, use approximate equality:\n\n"
            "```csharp no-compile\nactual.Should().BeApproximately(0.3, 0.000001);\n```",
        )
        # MathML letter-per-line absolute tolerance
        text = re.sub(
            r"Conceptually, the assertion verifies:\n\n"
            r"∣\n(?:[^\n]\n){20,}∣actual−expected∣≤tolerance\n",
            "Conceptually, the assertion verifies `|actual - expected| <= tolerance`.\n\n",
            text,
        )
        text = re.sub(
            r"For example:\n\n"
            r"∣\n(?:[^\n]\n){40,}∣actual−expected∣≤max\(absoluteTolerance, relativeTolerance×∣expected∣\)\n",
            "For example, accept the difference when it is at most the larger of an absolute "
            "tolerance and a relative tolerance times `|expected|`.\n\n",
            text,
        )
    if name == "q046.md":
        text = text.replace(
            "Assert.Equal(expected.Currency, actual.Currency);\n\nWith a custom assertion:\n```\n```csharp\n",
            "Assert.Equal(expected.Currency, actual.Currency);\n```\n\nWith a custom assertion:\n\n```csharp no-compile\n",
        )
    if name == "q048.md":
        text = text.replace(
            "is more expressive than:\n```\n```csharp\n",
            "is more expressive than:\n\n```csharp no-compile\n",
        )
        # Closing fence after prose
        text = text.replace(
            "The application-specific types and ApiFactory must be supplied by the integration-test project; this is the focused test body rather than a standalone compilable test harness.\n```\n",
            "```\n\nThe application-specific types and `ApiFactory` must be supplied by the integration-test project; this is the focused test body rather than a standalone compilable test harness.\n",
        )
    if name == "q055.md":
        text = text.replace(
            "        CancellationToken cancellationToken)\n    {\n```\n        Order? order = await _repository.GetByIdAsync(\n",
            "        CancellationToken cancellationToken)\n    {\n        Order? order = await _repository.GetByIdAsync(\n",
        )
        text = text.replace(
            "            cancellationToken);\n    }\n}\n3. Fake repository\n```csharp\n",
            "            cancellationToken);\n    }\n}\n```\n\n### 3. Fake repository\n\n```csharp no-compile\n",
        )
    if name == "q057.md":
        # Remove the invalid GetUnconfiguredResult illustration.
        text = re.sub(
            r"\n            // 5\. Loose mock: unconfigured method\n"
            r"            int unconfiguredResult =\n"
            r"                looseMock\.Object\.GetUnconfiguredResult\(\);\n\n"
            r"            Console\.WriteLine\(\$\"Loose default: \{unconfiguredResult\}\"\);\n"
            r"            // Not applicable: GetUnconfiguredResult is not\n"
            r"            // declared on IOrderRepository\.\n",
            "\n",
            text,
        )
    if name == "q063.md":
        text = text.replace(
            "await dbContext.SaveChangesAsync();\n\nWith a real EF Core context:\n```\nThe entity is retrieved.\n```\n",
            "await dbContext.SaveChangesAsync();\n```\n\nWith a real EF Core context:\n\nThe entity is retrieved.\n",
        )
    if name == "q038.md":
        # Drop leftover official-reference list if still present as prose bullets after strip
        text = re.sub(
            r"\nOfficial references:\n\n(?:[^\n]+\n){0,8}",
            "\n",
            text,
        )
    if name == "q043.md":
        text = re.sub(
            r"\nIgnoring Verify licensing changes:.*?(?:\nGitHub\n\+1\n|\n)",
            "\nIgnoring Verify licensing changes: Verify's repository documents an Open Source Maintenance Fee for versions released after September 1, 2026, applicable to revenue-generating organizations and government agencies. Check the current licensing terms before adopting newer releases in a commercial organization.\n\n",
            text,
            count=1,
            flags=re.S,
        )
    if name == "q064.md":
        text = text.replace(
            "Required packages:\n\nXML\n<ItemGroup>\n",
            "Required packages:\n\n```xml\n<ItemGroup>\n",
        )
        if "<PackageReference Include=\"Microsoft.NET.Test.Sdk\"" in text and "</ItemGroup>\n\nFor a real project" in text:
            text = text.replace(
                "</ItemGroup>\n\nFor a real project",
                "</ItemGroup>\n```\n\nFor a real project",
            )
        text = text.replace(
            "It.IsAny<Order>()\n\nmatches any Order, while:\n```\n```csharp\n"
            "It.Is<Order>(o => o.Id == 100)\n\nmatches only an order with ID 100.\n\n"
            "Use It.IsAny when the argument's value is irrelevant and It.Is when its properties are part of the expected behavior.\n```",
            "It.IsAny<Order>()\n```\n\nmatches any Order, while:\n\n```csharp no-compile\n"
            "It.Is<Order>(o => o.Id == 100)\n```\n\nmatches only an order with ID 100.\n\n"
            "Use `It.IsAny` when the argument's value is irrelevant and `It.Is` when its properties are part of the expected behavior.\n",
        )
        text = text.replace(
            "once.\n```\nA later optimization",
            "once.\n\nA later optimization",
        )
    if name == "q060.md":
        text = text.replace(
            "once.\n```\nA later optimization",
            "once.\n\nA later optimization",
        )
    if name == "q041.md":
        # Ensure the example fence closes after Program.Main
        text = text.replace(
            "        // Run the tests using the xUnit test runner.\n    }\n}\n\nThe first test passes",
            "        // Run the tests using the xUnit test runner.\n    }\n}\n```\n\nThe first test passes",
        )
    return text


def fill_q053_tags(text: str, name: str) -> str:
    if name != "q053.md":
        return text
    return text.replace("tags: []\n", "tags:\n  - mocking\n  - moq\n  - design-smell\n  - unit-testing\n")


def promote_unnumbered_explanation_titles(text: str) -> str:
    """Turn leftover 'What is X?' style titles after ### conversion into ### if they sit as bare lines."""
    return text


def main() -> None:
    for path in FILES:
        original = path.read_text(encoding="utf-8")
        text = original
        name = path.name
        text = fill_q053_tags(text, name)
        text = preprocess_false_example_heading(text)
        text = fix_broken_fences(text, name)
        if name not in HAND_WRITTEN:
            text, ntables = convert_tables(text)
            text, nheads = convert_numbered_headings(text)
        else:
            ntables, nheads = 0, 0
        text = add_reviewed(text)
        text = strip_scrape(text)
        text = fix_followups(text)
        if name not in HAND_WRITTEN:
            text = bullet_takeaways(text)
        text = tag_no_compile(text)
        text = text.replace("\r\n", "\n")
        # em dash
        text = text.replace("\u2014", " - ")
        text = text.replace("\u2013", "-")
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
