import re
from pathlib import Path

base = Path(r"f:\Projects\InterviewPreparation\InterviewPreparation\content\section16")
folders = [
    "flaky-tests-parallelism-and-ci",
    "testing-legacy-code-characterization-and-seams",
    "architecture-tests-contract-tests-and-snapshot-tests",
    "glassdoor-company-prompts",
]
for folder in folders:
    for path in sorted((base / folder).glob("q*.md")):
        text = path.read_text(encoding="utf-8")
        fences = re.findall(r"```csharp([^\n]*)\n([\s\S]*?)```", text)
        n_cs = len(fences)
        n_nc = sum(1 for info, _ in fences if "no-compile" in info)
        n_comp = n_cs - n_nc
        mains = sum(
            1
            for info, code in fences
            if "no-compile" not in info
            and re.search(r"static\s+(async\s+)?(void|Task|int)\s+Main\s*\(", code)
        )
        leftover_tabs = text.count("\n\n\t\n\n")
        extra = []
        if leftover_tabs:
            extra.append(f"tabs={leftover_tabs}")
        if n_comp and mains == 0:
            extra.append("COMPILE_NO_MAIN")
            for i, (info, code) in enumerate(fences, 1):
                if "no-compile" in info:
                    continue
                first = code.strip().splitlines()[0][:70] if code.strip() else ""
                extra.append(f"f{i}:{first}")
        print(
            f"{path.name}: cs={n_cs} compile={n_comp} main={mains}"
            + ((" " + " ".join(extra)) if extra else "")
        )
