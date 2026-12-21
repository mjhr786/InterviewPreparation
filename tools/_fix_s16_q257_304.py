"""One-off formatter for section16 q257-q304. Not a general content tool."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(r"f:\Projects\InterviewPreparation\InterviewPreparation")
FILES = [
    ROOT / "content/section16/testing-validators-handlers-and-mediatr" / f"q{i:03d}.md"
    for i in range(257, 265)
] + [
    ROOT / "content/section16/culture-timezones-cancellation-and-streaming" / f"q{i:03d}.md"
    for i in range(265, 273)
] + [
    ROOT / "content/section16/factory-hosted-services-signalr-and-grpc" / f"q{i:03d}.md"
    for i in range(273, 281)
] + [
    ROOT / "content/section16/more-glassdoor-and-company-prompts" / f"q{i:03d}.md"
    for i in range(281, 289)
] + [
    ROOT / "content/section16/more-production-drills-and-isolation-failures" / f"q{i:03d}.md"
    for i in range(289, 297)
] + [
    ROOT / "content/section16/more-production-drills-and-anti-patterns" / f"q{i:03d}.md"
    for i in range(297, 305)
]

CELL_SEP = "\n\n\t\n\n"
ROW_SEP = "\n\n\n\n\n"

SCRAPE_LINE = re.compile(
    r"^(?:"
    r"FluentValidation documentation"
    r"|Fluent Assertions"
    r"|Microsoft Learn"
    r"|GitHub"
    r"|Docker Docs"
    r"|Sources:\s*"
    r"|Official reference:.*"
    r"|Official references:"
    r"|Verify: Scrubbers documentation"
    r"|\+\d+"
    r")\s*$"
)

NON_BCL = re.compile(
    r"(?:"
    r"\bXunit\b|\bMediatR\b|\bFluentValidation\b|\bFluentAssertions\b|\bMoq\b"
    r"|\bWebApplication\b|\bWebApplicationFactory\b|\bHubConnection\b|\bGrpcChannel\b"
    r"|\bMicrosoft\.AspNetCore\b|\bMicrosoft\.Extensions\.DependencyInjection\b"
    r"|\bMicrosoft\.Extensions\.Hosting\b|\bIPipelineBehavior\b|\bIRequestHandler\b"
    r"|\bTestValidate\b|\bIHostedService\b|\bFakeTimeProvider\b"
    r"|\[Fact\]|\[Theory\]|\bShouldly\b|\bNSubstitute\b"
    r"|\bAddMediatR\b|\bAddHostedService\b|\bConfigureTestServices\b"
    r"|\bIClassFixture\b|\bISender\b|\bIMediator\b|\bIPublisher\b"
    r"|\bGrpc\.Net\.Client\b|\bIOutputCacheStore\b"
    r"|\bMicrosoft\.AspNetCore\.Mvc\.Testing\b"
    r"|\bFluentAssertions\.Extensibility\b"
    r"|\bBogus\b|\bAutoFixture\b|\bVerifyXunit\b|\bVerifyTests\b"
    r"|\bMicrosoft\.Extensions\.TimeProvider\.Testing\b"
    r"|\bGrpc\.Core\b|\bRpcException\b"
    r"|\bHttpTransportType\b|\bTestServer\b"
    r")"
)


def add_reviewed(text: str) -> str:
    text = re.sub(r"^reviewed:.*\n", "", text, flags=re.M)
    text = re.sub(r"^status: draft\n", "status: done\n", text, count=1, flags=re.M)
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
    if s.startswith("### "):
        return False
    if s.startswith("## "):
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
    while guard < 160:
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


def dash_takeaways(text: str) -> str:
    parts = re.split(r"^(## Key takeaways)\s*$", text, maxsplit=1, flags=re.M)
    if len(parts) != 3:
        return text
    body = parts[2]
    rest = ""
    nxt = re.search(r"^## ", body, re.M)
    if nxt:
        rest = body[nxt.start() :]
        body = body[: nxt.start()]
    paras = [p.strip() for p in re.split(r"\n\s*\n", body.strip()) if p.strip()]
    bullets: list[str] = []
    for p in paras:
        if p.lower().startswith("official"):
            continue
        if p.startswith("```"):
            continue
        lines = p.split("\n")
        if all(re.match(r"^[-*] ", ln) or not ln.strip() for ln in lines if ln.strip()):
            for ln in lines:
                ln = ln.strip()
                if ln.startswith("- ") or ln.startswith("* "):
                    bullets.append(ln[2:].strip())
            continue
        bullets.append(re.sub(r"^[-*]\s+", "", p).strip())
    bullets = [b for b in bullets if b][:4]
    if not bullets:
        return text
    out = "\n".join(f"- {b}" for b in bullets) + "\n\n"
    return parts[0] + "## Key takeaways\n\n" + out + rest


def tag_no_compile(text: str) -> str:
    def repl(m: re.Match[str]) -> str:
        lang = m.group(1)
        code = m.group(2)
        if "no-compile" in lang:
            return m.group(0)
        if NON_BCL.search(code):
            return f"```csharp no-compile\n{code}```"
        return m.group(0)

    return re.sub(r"```(csharp[^\n]*)\n([\s\S]*?)```", repl, text)


def fill_q270_tags(path: Path, text: str) -> str:
    if path.name != "q270.md":
        return text
    return re.sub(
        r"^tags: \[\]\n",
        "tags:\n  - xunit\n  - events\n  - unit-testing\n  - dotnet\n",
        text,
        count=1,
        flags=re.M,
    )


Q267_FOLLOWUPS = """## Follow-up questions

### Q: What is the difference between ResponseContentRead and ResponseHeadersRead?

`ResponseContentRead` is the default completion behavior of `HttpClient.GetAsync`. It waits until the response content is buffered before completing. `ResponseHeadersRead` completes when the headers are available, so the caller can consume the body stream while it is still arriving. For a streaming JSON endpoint, use `ResponseHeadersRead` so the test does not wait for the entire payload.

### Q: Does DeserializeAsyncEnumerable prove the server is actually streaming?

No. Incremental client deserialization proves the consumer can process a JSON array without `ToList` or `ReadAsStringAsync`. The server might still buffer the whole response before sending it. To prove end-to-end streaming, coordinate a slow producer with the client and assert the first item arrives while the response is still open.

### Q: How should CancellationToken cancel an IAsyncEnumerable stream?

Pass the token into the iterator, typically with `[EnumeratorCancellation]`, and observe it on every `MoveNextAsync`, delay, and I/O call. The test should cancel after the first item and assert `OperationCanceledException` (or the documented cancellation type) with no further yields. A token that is accepted but never observed is not a passing cancellation test.

### Q: Should production code call ToList on the stream just to make the test easy?

No. Materializing with `ToListAsync` or `ReadAsStringAsync` hides backpressure, cancellation, and memory behavior. Enumerate with `await foreach` or `GetAsyncEnumerator`. Keep collection-wide assertions for deliberately small fixtures, not as the production consumption path.

## Key takeaways

- Enumerate `IAsyncEnumerable<T>` with `await foreach` or `IAsyncEnumerator<T>`; do not `ToList` the stream in production just to make a test easy.
- Use `HttpCompletionOption.ResponseHeadersRead` plus `JsonSerializer.DeserializeAsyncEnumerable<T>` so the client does not buffer the whole JSON body.
- CancellationToken must actually cancel the iterator and downstream I/O; passing a token is not enough.
- Incremental deserialization is not proof of server-side streaming; prove flush-before-complete when that contract matters.
"""


Q267_BCL = """
Companion BCL example: incremental JSON array deserialization and cancellation without ASP.NET types.

```csharp
using System;
using System.Collections.Generic;
using System.IO;
using System.Runtime.CompilerServices;
using System.Text;
using System.Text.Json;
using System.Threading;
using System.Threading.Tasks;

namespace StreamingJsonTests
{
    public sealed record OrderEvent(int EventId, string Status);

    public static class OrderEventStream
    {
        public static async IAsyncEnumerable<OrderEvent> ProduceAsync(
            [EnumeratorCancellation] CancellationToken cancellationToken = default)
        {
            yield return new OrderEvent(1, "Created");
            cancellationToken.ThrowIfCancellationRequested();
            yield return new OrderEvent(2, "PaymentAuthorized");
            cancellationToken.ThrowIfCancellationRequested();
            yield return new OrderEvent(3, "Dispatched");
            await Task.CompletedTask;
        }
    }

    public class Program
    {
        public static async Task Main()
        {
            var json = "[{\\"eventId\\":1,\\"status\\":\\"Created\\"},"
                + "{\\"eventId\\":2,\\"status\\":\\"PaymentAuthorized\\"},"
                + "{\\"eventId\\":3,\\"status\\":\\"Dispatched\\"}]";

            await using var stream = new MemoryStream(Encoding.UTF8.GetBytes(json));

            var options = new JsonSerializerOptions(JsonSerializerDefaults.Web);
            var count = 0;

            await foreach (var item in JsonSerializer.DeserializeAsyncEnumerable<OrderEvent>(
                stream,
                options))
            {
                if (item is null)
                {
                    throw new InvalidOperationException("Unexpected null event.");
                }

                count++;
                Console.WriteLine($"{item.EventId}: {item.Status}");
                // 1: Created
                // 2: PaymentAuthorized
                // 3: Dispatched
            }

            Console.WriteLine($"Total events: {count}");
            // Total events: 3

            using var cts = new CancellationTokenSource();
            var received = 0;

            await using var enumerator =
                OrderEventStream.ProduceAsync(cts.Token).GetAsyncEnumerator();

            if (!await enumerator.MoveNextAsync())
            {
                throw new InvalidOperationException("Expected the first event.");
            }

            received++;
            cts.Cancel();

            var canceled = false;
            try
            {
                await enumerator.MoveNextAsync();
            }
            catch (OperationCanceledException)
            {
                canceled = true;
            }

            Console.WriteLine($"Received before cancel: {received}");
            // Received before cancel: 1

            Console.WriteLine($"Canceled: {canceled}");
            // Canceled: True
        }
    }
}
```
"""


def fix_q267(path: Path, text: str) -> str:
    if path.name != "q267.md":
        return text
    text = text.replace("ChatGPT said:\n", "")
    text = re.sub(
        r"^XML\n(<Project Sdk=\"Microsoft\\.NET\\.Sdk\\.Web\">[\s\S]*?</Project>)\n",
        r"```xml\n\1\n```\n\n",
        text,
        count=1,
        flags=re.M,
    )
    text = text.replace("\nProgram.cs\n\n```csharp", "\n```csharp")
    # Drop truncated follow-ups and incomplete takeaways; replace from Follow-up onward.
    idx = text.find("## Follow-up questions")
    if idx >= 0:
        text = text[:idx] + Q267_FOLLOWUPS
    # Insert BCL companion before Pitfalls
    pit = text.find("## Pitfalls")
    if pit >= 0 and "Companion BCL example" not in text:
        text = text[:pit] + Q267_BCL + "\n" + text[pit:]
    return text


def wrap_unlabeled_xml_proto(text: str) -> str:
    text = re.sub(
        r"(?m)^XML\n(<ItemGroup>[\s\S]*?</ItemGroup>)\n",
        r"```xml\n\1\n```\n\n",
        text,
    )
    text = re.sub(
        r"(?m)^protobuf\n(syntax = \"proto3\";[\s\S]*?^})\n",
        r"```protobuf\n\1\n```\n\n",
        text,
    )
    return text


def process(path: Path) -> dict[str, int | str]:
    original = path.read_text(encoding="utf-8")
    text = original.replace("\r\n", "\n").replace("\r", "\n")
    text = fill_q270_tags(path, text)
    text = add_reviewed(text)
    text = strip_scrape(text)
    text, tables = convert_tables(text)
    text, heads = convert_numbered_headings(text)
    text = wrap_unlabeled_xml_proto(text)
    text = fix_q267(path, text)
    text = dash_takeaways(text)
    text = tag_no_compile(text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    if not text.endswith("\n"):
        text += "\n"
    path.write_text(text, encoding="utf-8")
    leftover = text.count("\n\n\t\n\n")
    take = re.split(r"^## Key takeaways\s*$", text, maxsplit=1, flags=re.M)
    n_take = 0
    if len(take) == 2:
        body = take[1].split("\n## ")[0]
        n_take = len(re.findall(r"(?m)^- ", body))
    fu = re.split(r"^## Follow-up questions\s*$", text, maxsplit=1, flags=re.M)
    n_fu = 0
    short_fu = 0
    if len(fu) == 2:
        items = re.split(r"^### ", fu[1], flags=re.M)[1:]
        n_fu = len(items)
        for item in items:
            ans = "\n".join(item.split("\n")[1:]).strip()
            if len(ans) < 40:
                short_fu += 1
    return {
        "file": path.name,
        "tables": tables,
        "heads": heads,
        "leftover_tabs": leftover,
        "takeaways": n_take,
        "followups": n_fu,
        "short_fu": short_fu,
        "changed": int(text != original),
    }


def main() -> None:
    rows = [process(p) for p in FILES]
    for r in rows:
        flags = []
        if r["leftover_tabs"]:
            flags.append(f"tabs={r['leftover_tabs']}")
        if r["takeaways"] > 4 or r["takeaways"] < 1:
            flags.append(f"take={r['takeaways']}")
        if r["followups"] < 3:
            flags.append(f"fu={r['followups']}")
        if r["short_fu"]:
            flags.append(f"short={r['short_fu']}")
        extra = (" " + " ".join(flags)) if flags else ""
        print(
            f"{r['file']}: tables={r['tables']} heads={r['heads']} "
            f"fu={r['followups']} take={r['takeaways']}{extra}"
        )


if __name__ == "__main__":
    main()
