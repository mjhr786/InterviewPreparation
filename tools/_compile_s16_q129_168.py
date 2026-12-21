"""Isolated compile of section16 q129-q168 compileable csharp fences."""
from __future__ import annotations

import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(r"f:\Projects\InterviewPreparation\InterviewPreparation")
CONTENT = ROOT / "content" / "section16"
FOLDERS = [
    CONTENT / "flaky-tests-parallelism-and-ci",
    CONTENT / "testing-legacy-code-characterization-and-seams",
    CONTENT / "architecture-tests-contract-tests-and-snapshot-tests",
    CONTENT / "glassdoor-company-prompts",
]
OUT = ROOT / ".codecheck" / "s16-q129-168"
CS_RE = re.compile(r"```csharp([^\n]*)\n([\s\S]*?)```")


def files() -> list[Path]:
    out: list[Path] = []
    for folder in FOLDERS:
        out.extend(sorted(folder.glob("q*.md")))
    return out


def wrap(ns: str, code: str) -> str:
    lines = code.split("\n")
    usings = [
        l
        for l in lines
        if re.match(r"^\s*(global\s+)?using\s+[\w.]+\s*;", l)
        or re.match(r"^\s*using\s+\w+\s*=", l)
    ]
    rest = "\n".join(l for l in lines if l not in usings)
    return f"{chr(10).join(usings)}\nnamespace {ns}\n{{\n{rest}\n}}\n"


def main() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    (OUT / "check.csproj").write_text(
        """<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <OutputType>Library</OutputType>
    <TargetFramework>net10.0</TargetFramework>
    <ImplicitUsings>enable</ImplicitUsings>
    <Nullable>enable</Nullable>
    <LangVersion>latest</LangVersion>
    <NoWarn>$(NoWarn);CS0168;CS0219;CS0169;CS0414;CS8618;CS8600;CS8601;CS8602;CS8603;CS8604;CS8625;CS0162;CS0067;CS1998;CS0649;CS0108;CS0114;CS0659;CS0661;CS8632;SYSLIB0011;CS0105;IDE0051</NoWarn>
    <TreatWarningsAsErrors>false</TreatWarningsAsErrors>
  </PropertyGroup>
</Project>
""",
        encoding="utf-8",
    )
    n = 0
    for path in files():
        q = int(re.search(r"q(\d+)", path.name).group(1))
        text = path.read_text(encoding="utf-8")
        i = 0
        for info, code in CS_RE.findall(text):
            if "no-compile" in info:
                continue
            i += 1
            n += 1
            ns = f"Q{q}_{i}"
            (OUT / f"{ns}.cs").write_text(wrap(ns, code), encoding="utf-8")
    print(f"compiling {n} snippets...")
    b = subprocess.run(
        ["dotnet", "build", str(OUT / "check.csproj"), "-nologo", "-clp:ErrorsOnly", "-v", "q"],
        capture_output=True,
        text=True,
    )
    text = (b.stdout or "") + (b.stderr or "")
    errs = []
    for line in text.splitlines():
        if re.search(r"error\s+\w+\d+", line):
            errs.append(line.strip())
    for e in dict.fromkeys(errs):
        print(e)
    print(f"status={b.returncode} unique_errors={len(set(errs))} snippets={n}")
    sys.exit(b.returncode)


if __name__ == "__main__":
    main()
