"""Second pass: space-tables, leaked fences, incomplete csharp, q303 table."""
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

SPACE_SEP = "\n\n \n\n"
HAS_MAIN = re.compile(r"static\s+(async\s+)?(void|Task|int)\s+Main\s*\(")


def gfm_cell(s: str) -> str:
    s = s.strip()
    if s == "## Example":
        s = "Example"
    s = re.sub(r"^##\s+", "", s)
    return s.replace("\n", "<br>").replace("|", "\\|")


def looks_like_cell(s: str) -> bool:
    s = s.strip()
    if not s:
        return False
    if s == "## Example":
        return True
    if s.startswith("```"):
        return False
    if s.startswith("### "):
        return False
    if s.startswith("## "):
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
            sep = s.find(SPACE_SEP, pos)
            if sep < 0:
                return None
            cell = s[pos:sep]
            if not looks_like_cell(cell):
                return None
            cells.append(cell.strip())
            pos = sep + len(SPACE_SEP)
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
    return None


def first_row(s: str) -> tuple[list[str], int] | None:
    cells: list[str] = []
    pos = 0
    while True:
        sep = s.find(SPACE_SEP, pos)
        nn = s.find("\n\n", pos)
        if nn < 0:
            rest = s[pos:].strip()
            if rest and looks_like_cell(rest):
                cells.append(rest)
            return (cells, len(s)) if len(cells) >= 2 else None
        if sep == nn:
            cell = s[pos:sep]
            if not looks_like_cell(cell):
                return (cells, pos) if len(cells) >= 2 else None
            cells.append(cell.strip())
            pos = sep + len(SPACE_SEP)
            continue
        cell = s[pos:nn]
        if not looks_like_cell(cell):
            return (cells, pos) if len(cells) >= 2 else None
        cells.append(cell.strip())
        return (cells, nn) if len(cells) >= 2 else None


def consume_table(text: str, first_sep: int) -> tuple[int, int, str] | None:
    para = text.rfind("\n\n", 0, first_sep)
    start = 0 if para < 0 else para + 2
    first_cell = text[start:first_sep]
    if first_cell.strip() == "## Example":
        first_cell = "Example"
        # keep start at ## Example so we replace the heading
    elif not looks_like_cell(first_cell):
        return None
    remaining = text[start:]
    got = first_row(remaining)
    if not got:
        return None
    headers, row_end = got
    ncols = len(headers)
    if ncols < 2:
        return None
    rows = [headers]
    pos = row_end
    if remaining[pos:pos + 2] == "\n\n":
        pos += 2
    while pos < len(remaining):
        got_row = read_row(remaining[pos:], ncols)
        if not got_row:
            break
        cells, consumed = got_row
        rows.append(cells)
        abs_end = pos + consumed
        after = remaining[abs_end:]
        if after.startswith("\n\n"):
            pos = abs_end + 2
            continue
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
    return start, end, "\n".join(lines) + "\n"


def convert_tables(text: str) -> tuple[str, int]:
    count = 0
    guard = 0
    while guard < 200:
        guard += 1
        idx = text.find(SPACE_SEP)
        if idx < 0:
            break
        got = consume_table(text, idx)
        if not got:
            text = text[:idx] + "\n\n" + text[idx + len(SPACE_SEP) :]
            continue
        start, end, table = got
        text = text[:start] + table + text[end:]
        count += 1
    return text, count


def tag_no_compile(text: str) -> str:
    def repl(m: re.Match[str]) -> str:
        lang = m.group(1)
        code = m.group(2)
        if "no-compile" in lang:
            return m.group(0)
        if not HAS_MAIN.search(code):
            return f"```csharp no-compile\n{code}```"
        return m.group(0)

    return re.sub(r"```(csharp[^\n]*)\n([\s\S]*?)```", repl, text)


def fix_leaked(path: Path, text: str) -> str:
    if path.name == "q260.md":
        text = text.replace(
            """```csharp no-compile
services.AddApplication();

Use that same extension in:

Program.cs.

Integration tests.
```
Other application composition roots where appropriate.""",
            """```csharp no-compile
services.AddApplication();
```

Use that same extension in Program.cs, integration tests, and other application composition roots where appropriate.""",
        )
        # in case no-compile was not applied yet
        text = text.replace(
            """```csharp
services.AddApplication();

Use that same extension in:

Program.cs.

Integration tests.
```
Other application composition roots where appropriate.""",
            """```csharp no-compile
services.AddApplication();
```

Use that same extension in Program.cs, integration tests, and other application composition roots where appropriate.""",
        )
    if path.name == "q261.md":
        text = re.sub(
            r"Mathematically:\n\n(?:[𝑓𝑥=\(\)\n]+\n)+f\(f\(x\)\)=f\(x\)\n",
            "Mathematically: `f(f(x)) = f(x)`.\n\n",
            text,
        )
    if path.name == "q267.md":
        text = text.replace(
            """Project requirement: A .NET 10 console project with the ASP.NET Core shared framework reference.

XML
<Project Sdk="Microsoft.NET.Sdk.Web">
  <PropertyGroup>
    <TargetFramework>net10.0</TargetFramework>
    <OutputType>Exe</OutputType>
    <ImplicitUsings>enable</ImplicitUsings>
    <Nullable>enable</Nullable>
  </PropertyGroup>
</Project>
""",
            """Project requirement: A .NET 10 console project with the ASP.NET Core shared framework reference.

```xml
<Project Sdk="Microsoft.NET.Sdk.Web">
  <PropertyGroup>
    <TargetFramework>net10.0</TargetFramework>
    <OutputType>Exe</OutputType>
    <ImplicitUsings>enable</ImplicitUsings>
    <Nullable>enable</Nullable>
  </PropertyGroup>
</Project>
```
""",
        )
        text = text.replace(
            "## Pitfalls\n1. Using ReadAsStringAsync in streaming tests\n",
            "## Pitfalls\n\n### 1. Using ReadAsStringAsync in streaming tests\n",
        )
        text = text.replace(
            "2. Using ToListAsync unnecessarily\n",
            "### 2. Using ToListAsync unnecessarily\n",
        )
    if path.name == "q275.md":
        text = text.replace(
            """```protobuf
syntax = "proto3";

option csharp_namespace = "GrpcIntegration";

package orders;

service OrderService {
  rpc GetOrder (GetOrderRequest) returns (GetOrderResponse);
}
```

message GetOrderRequest {
  int32 order_id = 1;
}

message GetOrderResponse {
  int32 order_id = 1;
  string status = 2;
}
""",
            """```protobuf
syntax = "proto3";

option csharp_namespace = "GrpcIntegration";

package orders;

service OrderService {
  rpc GetOrder (GetOrderRequest) returns (GetOrderResponse);
}

message GetOrderRequest {
  int32 order_id = 1;
}

message GetOrderResponse {
  int32 order_id = 1;
  string status = 2;
}
```
""",
        )
    if path.name == "q291.md":
        text = text.replace(
            """```bash
dotnet list tests/MyApplication.Tests package --include-transitive

I would also inspect:

.csproj and Directory.Packages.props.

packages.lock.json, if lock files are enabled.

NuGet package metadata.
```
The CI license scanner's policy report.

The pull request or commit that introduced the version change.
""",
            """```bash
dotnet list tests/MyApplication.Tests package --include-transitive
```

I would also inspect `.csproj` and `Directory.Packages.props`, `packages.lock.json` if lock files are enabled, NuGet package metadata, the CI license scanner's policy report, and the pull request or commit that introduced the version change.
""",
        )
        text = text.replace(
            """XML
<ItemGroup>
  <PackageReference Include="FluentAssertions"
                    Version="7.0.0" />
</ItemGroup>
""",
            """```xml
<ItemGroup>
  <PackageReference Include="FluentAssertions"
                    Version="7.0.0" />
</ItemGroup>
```
""",
        )
    if path.name == "q303.md":
        old = """Aspect

 

State verification

 

Interaction verification

Focus

 

What happened?

 

Which dependency was called?

## Example

 

An order was persisted with the correct total.

 

Mapper was called before repository.

Coupling

 

Generally lower

 

Can be higher

Refactoring tolerance

 

Generally better

 

Depends on the interaction contract

Best suited for

 

Business outcomes

 

Important collaboration contracts
"""
        new = """| Aspect | State verification | Interaction verification |
|---|---|---|
| Focus | What happened? | Which dependency was called? |
| Example | An order was persisted with the correct total. | Mapper was called before repository. |
| Coupling | Generally lower | Can be higher |
| Refactoring tolerance | Generally better | Depends on the interaction contract |
| Best suited for | Business outcomes | Important collaboration contracts |
"""
        text = text.replace(old, new)
    return text


def process(path: Path) -> dict[str, int | str]:
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n").replace("\r", "\n")
    text = fix_leaked(path, text)
    text, tables = convert_tables(text)
    text = tag_no_compile(text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    if not text.endswith("\n"):
        text += "\n"
    path.write_text(text, encoding="utf-8", newline="\n")
    leftover = text.count(SPACE_SEP)
    return {"file": path.name, "tables": tables, "leftover": leftover}


def main() -> None:
    for r in [process(p) for p in FILES]:
        extra = f" leftover={r['leftover']}" if r["leftover"] else ""
        print(f"{r['file']}: tables={r['tables']}{extra}")


if __name__ == "__main__":
    main()
