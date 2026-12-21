"""Split GFM table rows that ate the following prose. Extra no-compile tags."""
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

ROW = re.compile(
    r"^(?P<row>\|[^|\n]+(?:\|[^|\n]+)*\|)(?P<prose>[A-Z*][^|\n]+)$"
)

EXTRA = re.compile(
    r"(?:SqlConnection|SqlCommand|Npgsql|Microsoft\.Data|"
    r"System\.Data\.SqlClient|MySqlConnection|IDbContextFactory|"
    r"DbContextOptions|UseSqlServer|UseNpgsql|"
    r"DistributedApplication|Aspire\.|"
    r"ContainerTest|ContainerFixture|"
    r"NullLogger|Options\.Create|"
    r"BackgroundService)"
)


def files() -> list[Path]:
    out: list[Path] = []
    for folder in FOLDERS:
        out.extend(sorted(folder.glob("q*.md")))
    return out


def unglue(text: str) -> tuple[str, int]:
    n = 0
    lines = text.split("\n")
    out: list[str] = []
    for line in lines:
        m = ROW.match(line)
        if m and len(m.group("prose")) >= 12:
            out.append(m.group("row"))
            out.append("")
            out.append(m.group("prose"))
            n += 1
        else:
            out.append(line)
    return "\n".join(out), n


def tag_extra(text: str) -> tuple[str, int]:
    n = 0

    def repl(m: re.Match[str]) -> str:
        nonlocal n
        flags, code = m.group(1), m.group(2)
        if "no-compile" in flags:
            return m.group(0)
        if EXTRA.search(code):
            n += 1
            extra = flags.strip()
            suffix = f" {extra}" if extra else ""
            return f"```csharp no-compile{suffix}\n{code}```"
        return m.group(0)

    return re.sub(r"```csharp([^\n]*)\n([\s\S]*?)```", repl, text), n


def main() -> None:
    for path in files():
        original = path.read_text(encoding="utf-8")
        text, nu = unglue(original)
        text, nt = tag_extra(text)
        if text != original:
            path.write_text(text, encoding="utf-8", newline="\n")
        if nu or nt:
            print(f"{path.parent.name}/{path.name}: unglue={nu} extra_nc={nt}")


if __name__ == "__main__":
    main()
