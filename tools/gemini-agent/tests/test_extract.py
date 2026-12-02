from pathlib import Path

from gemini_agent.extract import (
    clean,
    from_clipboard,
    from_html,
    looks_like_envelope,
    looks_like_markdown,
    missing_headings,
    promote_lang_labels,
    promote_plain_guide,
    stitch,
)
from gemini_agent.validator import validate_body

FIXTURES = Path(__file__).parent / "fixtures"


def test_clean_good_looks_like_markdown():
    raw = (FIXTURES / "gemini_good.md").read_text(encoding="utf-8")
    cleaned = clean(raw)
    assert looks_like_markdown(cleaned.body)
    assert cleaned.body.startswith("## Short answer")
    assert cleaned.difficulty == "medium"
    assert "aspnet-core" in cleaned.tags
    assert "id" not in cleaned.raw_yaml or "id" not in (cleaned.raw_yaml or {})


def test_unwrap_wrapped_fixture():
    raw = (FIXTURES / "gemini_wrapped.md").read_text(encoding="utf-8")
    cleaned = clean(raw)
    assert cleaned.body.startswith("## Short answer")
    assert "```csharp" in cleaned.body
    assert not cleaned.body.strip().startswith("```markdown")


def test_strip_preamble():
    raw = (FIXTURES / "gemini_preamble.md").read_text(encoding="utf-8")
    cleaned = clean(raw)
    assert cleaned.body.startswith("## Short answer")
    assert "Sure, here" not in cleaned.body
    assert "Would you like" not in cleaned.body


def test_strip_thinking():
    raw = (FIXTURES / "gemini_thinking.md").read_text(encoding="utf-8")
    cleaned = clean(raw)
    assert cleaned.body.startswith("## Short answer")
    assert "Thinking about the request" not in cleaned.body


def test_missing_heading_still_looks_like_markdown():
    raw = (FIXTURES / "gemini_missing_heading.md").read_text(encoding="utf-8")
    cleaned = clean(raw)
    assert looks_like_markdown(cleaned.body)
    assert "## Pitfalls" not in cleaned.body


def test_drops_id_and_reviewed_from_yaml():
    raw = "---\nid: s2-q001\nreviewed: 2026-11-23\ndifficulty: hard\ntags:\n  - jwt\n  - auth\n---\n\n## Short answer\n\nHi.\n"
    cleaned = clean(raw)
    assert cleaned.difficulty == "hard"
    assert cleaned.tags == ["jwt", "auth"]
    assert "id" not in cleaned.raw_yaml
    assert "reviewed" not in cleaned.raw_yaml


def test_clean_recovers_bare_yaml_tag_slugs():
    """ChatGPT s18-q203: tags as bare slugs, no dashes. PyYAML ScannerError."""
    raw = (
        "ChatGPT said:\n\n"
        "---\n"
        "difficulty: medium\n"
        "tags:\n\n"
        "git\n\n"
        "code-review\n\n"
        "collaboration\n\n"
        "best-practices\n"
        "---\n\n"
        "Short answer\n\n"
        "A 40-commit WIP pull request is an author failure.\n\n"
        "Detailed explanation\n\n"
        "The author owns making the change reviewable.\n\n"
        "Example\n\n"
        "Bash\n"
        "git rebase -i origin/main\n"
        "git push --force-with-lease\n\n"
        "Those commands rewrite a private feature branch.\n\n"
        "Pitfalls\n\n"
        "Do not dump 40 checkpoint commits on reviewers.\n\n"
        "Follow-up questions\n"
        "Q: When is a draft PR appropriate?\n\n"
        "Use a draft when you want architectural feedback before the change is ready to merge.\n\n"
        "Q: Why squash temporary commits before review?\n\n"
        "Reviewers should see the intended final steps, not every local experiment and fixup.\n\n"
        "Q: What belongs in the PR description?\n\n"
        "Purpose, scope, tests, and risk so reviewers do not reconstruct that from the commit list.\n\n"
        "Key takeaways\n\n"
        "Prepare the PR; do not transfer that work to the reviewer.\n"
    )
    cleaned = clean(raw)
    assert cleaned.body.startswith("## Short answer")
    assert cleaned.difficulty == "medium"
    assert cleaned.tags == [
        "git",
        "code-review",
        "collaboration",
        "best-practices",
    ]
    assert "```bash" in cleaned.body
    assert "ChatGPT said" not in cleaned.body
    assert validate_body(cleaned.body, cleaned.tags, section_id="section18") == []


def test_clean_recovers_bare_yaml_tags_when_headings_already_present():
    raw = (
        "---\n"
        "difficulty: hard\n"
        "tags:\n\n"
        "git\n\n"
        "code-review\n"
        "---\n\n"
        "## Short answer\n\n"
        "A 40-commit WIP pull request is an author failure.\n\n"
        "## Detailed explanation\n\n"
        "The author owns making the change reviewable.\n\n"
        "## Example\n\n"
        "```bash\n"
        "git rebase -i origin/main\n"
        "```\n\n"
        "## Pitfalls\n\n"
        "Do not dump 40 checkpoint commits on reviewers.\n\n"
        "## Follow-up questions\n\n"
        "### Q: When is a draft PR appropriate?\n\n"
        "Use a draft when you want architectural feedback before the change is ready to merge.\n\n"
        "### Q: Why squash temporary commits before review?\n\n"
        "Reviewers should see the intended final steps, not every local experiment and fixup.\n\n"
        "### Q: What belongs in the PR description?\n\n"
        "Purpose, scope, tests, and risk so reviewers do not reconstruct that from the commit list.\n\n"
        "## Key takeaways\n\n"
        "Prepare the PR; do not transfer that work to the reviewer.\n"
    )
    cleaned = clean(raw)
    assert cleaned.body.startswith("## Short answer")
    assert cleaned.difficulty == "hard"
    assert cleaned.tags == ["git", "code-review"]
    assert validate_body(cleaned.body, cleaned.tags, section_id="section18") == []


def test_clean_garbage_yaml_keeps_body():
    raw = (
        "---\n"
        ":::: not yaml at all\n"
        "git\n"
        "---\n\n"
        "## Short answer\n\n"
        "Body survives a broken override.\n"
    )
    cleaned = clean(raw)
    assert cleaned.body.startswith("## Short answer")
    assert "Body survives" in cleaned.body
    assert cleaned.tags == []
    assert cleaned.difficulty == "medium"


def test_from_clipboard_waits_for_change(monkeypatch):
    class Page:
        def __init__(self) -> None:
            self.clip = "Q1 leftover answer " * 20
            self.reads = 0

        def evaluate(self, script):
            if "writeText" in script:
                self.clip = ""
                return ""
            self.reads += 1
            if self.reads >= 2:
                self.clip = (
                    "## Short answer\n\n"
                    + ("Q2 body. " * 30)
                    + "\n```csharp\nclass C {}\n```\n"
                )
            return self.clip

        def wait_for_timeout(self, ms):
            return None

    monkeypatch.setattr(
        "gemini_agent.locators.click_copy_last_response", lambda p: None
    )
    text = from_clipboard(Page(), previous="Q1 leftover answer " * 20)
    assert "Q2 body" in text
    assert "Q1 leftover" not in text


def test_from_clipboard_rejects_unchanged_previous(monkeypatch):
    class Page:
        def __init__(self) -> None:
            self.clip = "Q1 leftover answer " * 20

        def evaluate(self, script):
            if "writeText" in script:
                raise RuntimeError("denied")
            return self.clip

        def wait_for_timeout(self, ms):
            return None

    monkeypatch.setattr(
        "gemini_agent.locators.click_copy_last_response", lambda p: None
    )
    stale = "Q1 leftover answer " * 20
    text = from_clipboard(Page(), previous=stale, timeout_s=0.4)
    assert text.strip() == stale.strip()


def test_from_html_headings_and_csharp():
    html = "<h2>Short answer</h2><p>Hello.</p><pre><code class='language-csharp'>class C {}</code></pre>"
    md = from_html(html)
    assert "## Short answer" in md
    assert "```csharp" in md
    assert "class C {}" in md


def test_promote_plain_guide_chatgpt_inner_text():
    raw = (
        "ChatGPT said:\n\n"
        "difficulty: medium\n"
        "tags:\n\n"
        "aspnet-core\n\n"
        "middleware\n\n"
        "Short answer\n\n"
        "Middleware is a pipeline component that inspects HttpContext.\n\n"
        "Detailed explanation\n\n"
        "The pipeline is a chain of delegates.\n\n"
        "C#\n"
        "public delegate Task RequestDelegate(HttpContext context);\n\n"
        "Each middleware receives the next RequestDelegate and can decide whether to invoke it.\n\n"
        "Example\n\n"
        "C#\n"
        "app.Use(async (context, next) => { await next(); });\n\n"
        "This snippet logs the incoming request path.\n\n"
        "Pitfalls\n\n"
        "Wrong order breaks authentication and authorization.\n\n"
        "Follow-up questions\n"
        "Q: What is the difference between Use(), Run(), and Map()?\n\n"
        "Use() registers middleware that can execute logic before and after calling the next middleware. Run() is terminal.\n\n"
        "Q: What happens if we do not call next() inside middleware?\n\n"
        "The remaining middleware components in that execution path are not invoked for that request at all.\n\n"
        "Q: Why is middleware execution order important in ASP.NET Core?\n\n"
        "Middleware executes in registration order for incoming requests and unwinds in reverse order for responses.\n\n"
        "Key takeaways\n\n"
        "Keep middleware lightweight and ordered carefully.\n"
    )
    promoted = promote_plain_guide(raw)
    assert "## Short answer" in promoted
    assert "ChatGPT said" not in promoted
    first_fence = promoted.split("```")[1]
    assert "RequestDelegate" in first_fence
    assert "Each middleware receives" not in first_fence
    cleaned = clean(raw)
    assert cleaned.body.startswith("## Short answer")
    assert "## Detailed explanation" in cleaned.body
    assert "## Example" in cleaned.body
    assert "```csharp" in cleaned.body
    assert "### Q: What is the difference" in cleaned.body
    assert cleaned.difficulty == "medium"
    assert "aspnet-core" in cleaned.tags
    assert "ChatGPT said" not in cleaned.body
    assert validate_body(cleaned.body, cleaned.tags) == []


def test_promote_lang_labels_sql_when_headings_already_present():
    raw = (
        "## Short answer\n\n"
        "SCOPE_IDENTITY() is safer than @@IDENTITY when triggers insert.\n\n"
        "## Detailed explanation\n\n"
        "A trigger runs in a new scope in the same session.\n\n"
        "SQL\n"
        "INSERT INTO Orders (CustomerName) VALUES ('Ada');\n"
        "SELECT SCOPE_IDENTITY() AS Id;\n"
        "-- 1\n\n"
        "That SELECT returns the order id, not the audit id.\n\n"
        "## Example\n\n"
        "SQL\n"
        "CREATE TABLE Orders\n"
        "(\n"
        "    OrderId INT IDENTITY(1,1) PRIMARY KEY,\n"
        "    CustomerName NVARCHAR(100),\n"
        "    Amount DECIMAL(18,2)\n"
        ");\n"
        "GO\n\n"
        "Here:\n\n"
        "IDENTITY(1,1) means the starting value is 1 and the increment is 1.\n\n"
        "## Pitfalls\n\n"
        "@@IDENTITY follows the trigger insert.\n\n"
        "## Follow-up questions\n\n"
        "### Q: Why is SCOPE_IDENTITY() safer than @@IDENTITY?\n\n"
        "Because a trigger insert in the same session changes @@IDENTITY but not SCOPE_IDENTITY().\n\n"
        "### Q: Can IDENT_CURRENT see another session?\n\n"
        "Yes, IDENT_CURRENT is table-scoped across sessions, so it is not safe for the row you just inserted.\n\n"
        "### Q: What happens if the insert rolls back?\n\n"
        "The identity is consumed. SCOPE_IDENTITY() still reports it inside the same batch until the next insert.\n\n"
        "## Key takeaways\n\n"
        "- Prefer SCOPE_IDENTITY() or OUTPUT INSERTED.\n"
    )
    promoted = promote_lang_labels(raw)
    assert "```sql" in promoted
    assert promoted.count("```sql") == 2
    import re as _re
    fences = _re.findall(r"```sql\n(.*?)```", promoted, _re.S)
    assert len(fences) == 2
    assert "OrderId INT IDENTITY" in fences[1]
    assert "GO" in fences[1]
    assert "That SELECT returns" not in fences[1]
    assert "IDENTITY(1,1) means" not in fences[1]
    cleaned = clean(raw)
    assert "```sql" in cleaned.body
    assert validate_body(cleaned.body, [], section_id="section5") == []


def test_promote_lang_labels_typescript_when_headings_already_present():
    raw = (
        "## Short answer\n\n"
        "Angular is a TypeScript framework; AngularJS is a JavaScript framework.\n\n"
        "## Detailed explanation\n\n"
        "Standalone components replace NgModules for feature code.\n\n"
        "TypeScript\n"
        "import { Component, signal } from '@angular/core';\n"
        "@Component({ selector: 'app-hello', standalone: true, template: '<p>{{ n() }}</p>' })\n"
        "export class HelloComponent { n = signal(1); }\n\n"
        "That component owns its template and signal state.\n\n"
        "## Example\n\n"
        "TypeScript\n"
        "import { Component } from '@angular/core';\n"
        "@Component({ selector: 'app-root', standalone: true, template: '<h1>Hi</h1>' })\n"
        "export class AppComponent {}\n\n"
        "Here:\n\n"
        "The selector is the element name Angular matches in the DOM.\n\n"
        "## Pitfalls\n\n"
        "Do not treat AngularJS digest as Angular change detection.\n\n"
        "## Follow-up questions\n\n"
        "### Q: Why did Angular drop NgModules as the default?\n\n"
        "Standalone components made the compiler and lazy loading simpler without a module graph.\n\n"
        "### Q: What replaced AngularJS two-way ng-model in modern Angular?\n\n"
        "Signals and reactive forms own state; templates bind with [] and () rather than digest watchers.\n\n"
        "### Q: Is AngularJS still supported?\n\n"
        "No. AngularJS reached end of support in January 2022, so new work should use modern Angular.\n\n"
        "## Key takeaways\n\n"
        "- Prefer standalone components and typescript fences, not C#.\n"
    )
    promoted = promote_lang_labels(raw)
    assert "```typescript" in promoted
    assert promoted.count("```typescript") == 2
    assert "```csharp" not in promoted
    import re as _re
    fences = _re.findall(r"```typescript\n(.*?)```", promoted, _re.S)
    assert len(fences) == 2
    assert "HelloComponent" in fences[0]
    assert "AppComponent" in fences[1]
    assert "That component owns" not in fences[0]
    assert "The selector is the element name" not in fences[1]
    cleaned = clean(raw)
    assert "```typescript" in cleaned.body
    assert validate_body(cleaned.body, [], section_id="section8") == []


def test_promote_lang_labels_dockerfile_and_bash_when_headings_already_present():
    raw = (
        "## Short answer\n\n"
        "Docker packages an app and its runtime into an image.\n\n"
        "## Detailed explanation\n\n"
        "The CLI talks to dockerd, which delegates to containerd and runc.\n\n"
        "dockerfile\n"
        "FROM mcr.microsoft.com/dotnet/aspnet:10.0 AS runtime\n"
        "WORKDIR /app\n"
        "COPY --from=build /app/publish .\n"
        "RUN dotnet --info\n"
        "ENTRYPOINT [\"dotnet\", \"Orders.Api.dll\"]\n\n"
        "That image is the runtime stage of a multi-stage build.\n\n"
        "## Example\n\n"
        "Bash\n"
        "docker build -t orders-api:1.0 .\n"
        "docker run -d -p 8080:8080 orders-api:1.0\n\n"
        "Here:\n\n"
        "The CLI sends the run request to dockerd over the Engine API.\n\n"
        "YAML\n"
        "services:\n"
        "  orders-api:\n"
        "    image: orders-api:1.0\n"
        "    ports:\n"
        "      - \"8080:8080\"\n\n"
        "Compose is a file format, not an orchestrator.\n\n"
        "## Pitfalls\n\n"
        "Do not wrap a Dockerfile in public class Program.\n\n"
        "## Follow-up questions\n\n"
        "### Q: Why is the aspnet image the runtime base?\n\n"
        "The SDK image compiles; the aspnet image is smaller and is what production runs.\n\n"
        "### Q: What does EXPOSE actually do?\n\n"
        "EXPOSE documents a port. Publishing still needs -p or a Compose ports mapping.\n\n"
        "### Q: Why pin the base image?\n\n"
        "A floating latest tag rebuilds onto a new base without a deliberate upgrade.\n\n"
        "## Key takeaways\n\n"
        "- Prefer dockerfile fences, with companion bash and yaml.\n"
    )
    promoted = promote_lang_labels(raw)
    assert "```dockerfile" in promoted
    assert "```bash" in promoted
    assert "```yaml" in promoted
    assert "```csharp" not in promoted
    import re as _re
    dockerfiles = _re.findall(r"```dockerfile\n(.*?)```", promoted, _re.S)
    assert len(dockerfiles) == 1
    assert "FROM mcr.microsoft.com/dotnet/aspnet:10.0" in dockerfiles[0]
    assert "RUN dotnet --info" in dockerfiles[0]
    assert "That image is the runtime stage" not in dockerfiles[0]
    bashes = _re.findall(r"```bash\n(.*?)```", promoted, _re.S)
    assert len(bashes) == 1
    assert "docker build -t orders-api:1.0 ." in bashes[0]
    assert "The CLI sends the run request" not in bashes[0]
    cleaned = clean(raw)
    assert "```dockerfile" in cleaned.body
    assert validate_body(cleaned.body, [], section_id="section15") == []


def test_promote_lang_labels_git_bash_when_headings_already_present():
    raw = (
        "## Short answer\n\n"
        "Git is a distributed version control system.\n\n"
        "## Detailed explanation\n\n"
        "Every clone has the full history.\n\n"
        "Bash\n"
        "git init\n"
        "git switch -c feature/payments\n"
        "git add src/Payments\n"
        "git commit -m \"feat(payments): add capture\"\n\n"
        "Those commands stay local until you push.\n\n"
        "## Example\n\n"
        "console\n"
        "git push -u origin feature/payments\n"
        "git log --oneline -5\n\n"
        "The remote now has the same commits.\n\n"
        "## Pitfalls\n\n"
        "Do not wrap Git commands in public class Program.\n\n"
        "## Follow-up questions\n\n"
        "### Q: Why is Git distributed?\n\n"
        "Each clone is a full repository, so commits and history work offline.\n\n"
        "### Q: What does git switch change compared with checkout?\n\n"
        "git switch is the dedicated branch command; git checkout still does restore and detached HEAD.\n\n"
        "### Q: When is a bare clone used?\n\n"
        "A central server repository has no working tree, so developers push and fetch against it.\n\n"
        "## Key takeaways\n\n"
        "- Prefer bash Git CLI fences.\n"
    )
    promoted = promote_lang_labels(raw)
    assert "```bash" in promoted
    assert "```csharp" not in promoted
    import re as _re
    bashes = _re.findall(r"```bash\n(.*?)```", promoted, _re.S)
    assert len(bashes) == 2
    assert "git init" in bashes[0]
    assert "Those commands stay local until you push." not in bashes[0]
    assert "git push -u origin feature/payments" in bashes[1]
    cleaned = clean(raw)
    assert "```bash" in cleaned.body
    assert validate_body(cleaned.body, [], section_id="section18") == []


def test_clean_promotes_live_q011_dom_text():
    raw_path = (
        Path(__file__).resolve().parents[1] / "logs" / "raw" / "s2-q011.md"
    )
    if not raw_path.exists():
        return
    raw = raw_path.read_text(encoding="utf-8")
    if "Short answer" not in raw:
        return
    cleaned = clean(raw)
    assert cleaned.body.startswith("## Short answer")
    assert "```csharp" in cleaned.body
    assert validate_body(cleaned.body, cleaned.tags) == []


def test_clean_recovers_live_q203_malformed_yaml():
    raw_path = (
        Path(__file__).resolve().parents[1] / "logs" / "raw" / "s18-q203.md"
    )
    if not raw_path.exists():
        return
    raw = raw_path.read_text(encoding="utf-8")
    if "Short answer" not in raw:
        return
    cleaned = clean(raw)
    assert cleaned.body.startswith("## Short answer")
    assert cleaned.difficulty == "medium"
    assert "git" in cleaned.tags
    assert "code-review" in cleaned.tags
    assert "```bash" in cleaned.body


def test_missing_headings_q070_shape():
    body = "## Short answer\n\nAsync avoids blocking.\n\n## Detailed explanation\n\n5. Understanding Task, Task\n"
    missing = missing_headings(body)
    assert missing == [
        "## Example",
        "## Pitfalls",
        "## Follow-up questions",
        "## Key takeaways",
    ]


def test_stitch_appends_remainder():
    first = (
        "## Short answer\n\nAsync avoids blocking.\n\n"
        "## Detailed explanation\n\nI/O does not need a thread.\n"
    )
    cont = (
        "## Example\n\n```csharp\nclass Program { public static void Main() {} }\n```\n\n"
        "## Pitfalls\n\n- Blocking on Result.\n\n"
        "## Follow-up questions\n\n"
        "### Q: Does async create a thread?\nNo. Await yields the thread during I/O and resumes later on a pool thread.\n\n"
        "### Q: When is Task.Run correct?\nCPU-bound work you must not run on the request thread.\n\n"
        "### Q: What is TAP?\nTask-based Asynchronous Pattern: return Task or Task<T>, not callbacks.\n\n"
        "## Key takeaways\n\n- Await I/O.\n- Do not block.\n"
    )
    merged = stitch(first, cont)
    assert merged.startswith("## Short answer")
    assert "## Detailed explanation" in merged
    assert merged.index("## Short answer") < merged.index("## Example")
    assert merged.count("## Short answer") == 1
    assert validate_body(merged, []) == []


def test_stitch_prefers_full_rewrite():
    first = "## Short answer\n\nOld.\n\n## Detailed explanation\n\nCut off\n"
    rewrite = (
        "## Short answer\n\nNew short.\n\n"
        "## Detailed explanation\n\nNew detail.\n\n"
        "## Example\n\n```csharp\nclass Program { public static void Main() {} }\n```\n\n"
        "## Pitfalls\n\n- Trap.\n\n"
        "## Follow-up questions\n\n"
        "### Q: One?\nAnswer one is long enough to pass the forty character rule here.\n\n"
        "### Q: Two?\nAnswer two is long enough to pass the forty character rule here.\n\n"
        "### Q: Three?\nAnswer three is long enough to pass the forty character rule here.\n\n"
        "## Key takeaways\n\n- One.\n"
    )
    merged = stitch(first, rewrite)
    assert "New short." in merged
    assert "Old." not in merged


def test_stitch_keeps_prefix_then_remaining_heading():
    first = "## Short answer\n\nAsync.\n\n## Detailed explanation\n\n5. Understanding Task, Task"
    cont = "<T> is the TAP return type.\n\n## Example\n\nA short example in prose.\n"
    merged = stitch(first, cont)
    assert "Understanding Task, Task" in merged
    assert "<T> is the TAP return type." in merged
    assert "## Example" in merged


def test_looks_like_envelope_rejects_prompt_clipboard():
    prompt = (
        "Adopt the mentor role below. Then write the interview-answer Markdown.\n"
        "----- BEGIN MENTOR ROLE -----\nYou are a mentor.\n"
        "## Short answer\n\nTemplate heading.\n```csharp\nclass C {}\n```\n"
    )
    assert looks_like_envelope(prompt)
    assert looks_like_markdown(prompt)
    answer = "## Short answer\n\nMiddleware is a pipeline component.\n```csharp\nclass C {}\n```\n"
    assert not looks_like_envelope(answer)
    assert looks_like_markdown(answer)
