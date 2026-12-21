"""Second pass: unglue table-following prose for section16 q217-q256."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(r"f:\Projects\InterviewPreparation\InterviewPreparation")
CONTENT = ROOT / "content" / "section16"
FOLDERS = [
    CONTENT / "test-data-builders-autofixture-and-bogus",
    CONTENT / "fakelogger-fluentvalidation-and-testable-adapters",
    CONTENT / "webapplicationfactory-edges",
    CONTENT / "sqlite-in-memory-versus-real-engines",
    CONTENT / "assertion-licenses-and-named-test-smells",
]

SKIP = {"q227.md", "q235.md", "q240.md"}

GLUED = re.compile(r"^(\|.+\|)([A-Z][^\n]+)$", re.M)


def main() -> None:
    for folder in FOLDERS:
        for path in sorted(folder.glob("q*.md")):
            if path.name in SKIP:
                continue
            original = path.read_text(encoding="utf-8")
            text, n = GLUED.subn(r"\1\n\n\2", original)
            if text != original:
                path.write_text(text, encoding="utf-8", newline="\n")
            print(f"{path.name}: unglued={n} changed={text != original}")


if __name__ == "__main__":
    main()
