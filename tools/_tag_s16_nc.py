import re
from pathlib import Path

base = Path(r"f:\Projects\InterviewPreparation\InterviewPreparation\content\section16")
folders = [
    "flaky-tests-parallelism-and-ci",
    "testing-legacy-code-characterization-and-seams",
    "architecture-tests-contract-tests-and-snapshot-tests",
    "glassdoor-company-prompts",
]
NON = re.compile(
    r"Types\.InAssembly|GrpcChannel|WebApplication|HotChocolate|AddOpenApi|MapOpenApi|"
    r"OrdersClient|factory\.CreateClient|factory\.Server|Microsoft\.EntityFrameworkCore|"
    r"AddGraphQLServer|AddGrpc|Grpc\.Core|NpgsqlCommand|Testcontainers"
)
count = 0
for folder in folders:
    for path in sorted((base / folder).glob("q*.md")):
        text = path.read_text(encoding="utf-8")

        def repl(m: re.Match[str]) -> str:
            global count
            info, code = m.group(1), m.group(2)
            if "no-compile" in info:
                return m.group(0)
            if NON.search(code):
                count += 1
                print(path.name, "tag")
                return "```csharp no-compile" + info + "\n" + code + "```"
            return m.group(0)

        new = re.sub(r"```csharp([^\n]*)\n([\s\S]*?)```", repl, text)
        if new != text:
            path.write_text(new, encoding="utf-8", newline="\n")
print("tagged", count)
