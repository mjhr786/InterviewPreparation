# Interview Prep

Personal interview-preparation app. Sections, topics and questions with detailed answers; listen to answers; save progress; edit answers and add your own questions. Runs locally. Static build, so it can be hosted on GitHub Pages or Cloudflare Pages later without code changes.

Design and rationale: [Docs/PLAN.md](Docs/PLAN.md). How answers are written: [Docs/CONTENT-GUIDE.md](Docs/CONTENT-GUIDE.md). Generating later-section answers from ChatGPT: [Docs/GEMINI-AGENT.md](Docs/GEMINI-AGENT.md).

## Run it

```
npm install
npm run dev          # http://localhost:5173, hot-reloads when you edit content/*.md
```

**On your phone (same Wi-Fi):** `npm run build && npm run preview`, then open `http://<your-PC-IP>:4173` on the phone. Allow the port through Windows Firewall if asked. Progress is stored per device. Use the **⇅ Backup** page to move it between phone and PC.

Audio uses the browser's built-in speech voices. On phones, playback usually stops when the screen locks or the tab goes to the background. Keep the screen on while listening. (Pre-rendered audio files would remove this limit; see the plan, phase 4.)

## Where things are

| Path | What |
|---|---|
| `Docs/sectionN.md` | Raw question lists you provide |
| `Docs/GEMINI-AGENT.md` | Plan for the Python agent that fills later sections from ChatGPT (Gemini is `--provider gemini`) |
| `content/<section>/<topic>/qNNN.md` | One answer per question (frontmatter + markdown) |
| `content/<section>/aliases.json` | Duplicate question number to canonical question number |
| `src/` | The app (React + TypeScript + Vite) |
| `scripts/` | `ingest`, `validate`, `check-code` |

## Content workflow

```
npm run ingest -- Docs/section2.md section2   # question list -> skeleton files (safe to re-run; keeps written answers)
npm run validate                              # structure checks on all answers
npm run check-code                            # compile every C# example (needs .NET SDK)
npm run check-code -- --run 12 13             # compile AND run examples for these questions; compare with // output
npm test                                      # unit tests
```

Fill later sections from **ChatGPT** in the agent Chrome window. The mentor role is inlined from [Docs/MENTOR-SKILL.md](Docs/MENTOR-SKILL.md). Details: [Docs/GEMINI-AGENT.md](Docs/GEMINI-AGENT.md). Gemini remains `--provider gemini`.

Chrome 136+ cannot attach DevTools to your everyday profile. The agent opens a **separate Chrome window** (`tools/gemini-agent/.user-data`). Your everyday Chrome can stay open. Sign in to **ChatGPT** once in the agent window.

```
cd tools/gemini-agent
.\.venv\Scripts\python.exe -m gemini_agent --login
```

```
cd tools/gemini-agent
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.lock
.\.venv\Scripts\python.exe -m gemini_agent --login
.\.venv\Scripts\python.exe -m gemini_agent --probe section2
.\.venv\Scripts\python.exe -m gemini_agent --probe section3
.\.venv\Scripts\python.exe -m gemini_agent section2 --dry-run
.\.venv\Scripts\python.exe -m gemini_agent section2 --start 1 --end 5
```

## Your data

Progress, bookmarks, edits and added questions are stored in this browser (IndexedDB). They are never uploaded. Browsers can clear site data, so use **⇅ Backup** to export a JSON file now and then.

To make an edit permanent for every device, ask Claude to merge your exported backup into `content/`, or edit the `.md` file directly.

## Content status (Section 1: C# & .NET Fundamentals)

- 365 questions in 26 topics. Original Q1–Q304 answers stay as reviewed; Q305–Q375 are interview additions (CLR, modern C#, threading, records, design patterns) ingested as skeletons. 28 duplicates show a canonical answer (see `content/section1/aliases.json`).
- **Every answer was independently reviewed** (`reviewed:` in its frontmatter): claims re-verified against Microsoft Learn or by compiling on the .NET 10 SDK, examples compiled and run, follow-up questions added with full answers. About half of the answers needed at least one substantive factual correction during review.
- Per-reviewer findings, including claims that could not be verified, are in [Docs/review/](Docs/review/). Read the "could not verify" lines before relying on those specific points in an interview.
- The answer standard is [Docs/CONTENT-GUIDE.md](Docs/CONTENT-GUIDE.md). It also lists the mistake patterns reviewers keep finding.
- Whole-site checks: `npm run validate`, `npm run check-code` (451 snippets compile on .NET 10), `npm test`, `npm run build`.

Later sections are question lists plus skeletons until ChatGPT fill: Section 2 ASP.NET Core (140), Section 3 ASP.NET MVC (140), Section 4 LINQ (136), Section 5 SQL Server (195 questions in 35 topics; original Q1–Q102 kept; Q103–Q178 are interview additions for indexes, plans, locking, window functions, JSON, and recovery; Q179–Q195 are senior/lead additions for production tuning, Always On, HA/DR, Azure SQL, and stored procedures versus EF; 3 recap aliases), Section 6 Design Patterns (172 questions in 29 topics; original Q1–Q64 kept; Q65–Q172 are interview additions for remaining GoF patterns, comparisons, Singleton vs DI, .NET BCL mappings, and architectural patterns), Section 7 Performance (248 questions in 28 topics; original Q1–Q160 kept; Q161–Q248 are interview additions for container GC, HybridCache, FrozenDictionary, request pitfalls, retries/load shedding, and keyset pagination), Section 8 Angular (310 questions in 36 topics; original Q1–Q214 kept; Q215–Q310 are interview additions for view encapsulation, ExpressionChangedAfterItHasBeenCheckedError, ControlValueAccessor, NgOptimizedImage, TransferState, and Module Federation), Section 9 Microservices (316 questions in 36 topics; original Q1–Q220 kept; Q221–Q316 are interview additions for Kafka internals, Debezium, idempotency races, saga edges, Kubernetes operations, cell-based architecture, and chaos engineering), Section 10 Microservices Design Patterns (172 questions in 21 topics; original Q1–Q84 kept; Q85–Q172 are interview additions for Anti-Corruption Layer, BFF, Bulkhead, Circuit Breaker, Strangler Fig, Saga variants, CQRS versus Event Sourcing, Outbox, and Idempotent Consumer), Section 11 Entity Framework (304 questions in 36 topics; original Q1–Q216 kept; Q217–Q304 are interview additions for logging, change-tracker APIs, DDD mapping, HasTrigger, pooled tenant leaks, Testcontainers, the 2,100-parameter Contains wall, Managed Identity, and EF Core 10 LeftJoin), Section 12 System Design (304 questions in 36 topics; original Q1–Q216 kept; Q217–Q304 are interview additions for Pastebin, Instagram, Yelp, webhooks, Raft, PACELC, multi-region, ad aggregation, LSM trees, and public API design), Section 13 Clean Architecture (304 questions in 36 topics; original Q1–Q216 kept; Q217–Q304 are interview additions for domain-event dispatch, Result and Problem Details, IApplicationDbContext, REPR and FastEndpoints, Dapper read models, value objects, use-case idempotency, NsDepCop, and anemic four-project anti-patterns), Section 14 Domain-Driven Design (304 questions in 36 topics; original Q1–Q216 kept; Q217–Q304 are interview additions for reconstitution factories, Tell Don't Ask, uniqueness and domain time, state machines and Money, authorization and tenancy, Marten and Eventuous, whiteboard domain designs, and cargo-cult DDD anti-patterns), Section 15 Docker and Containerization (304 questions in 36 topics; original Q1–Q216 kept; Q217–Q304 are interview additions for ARG and COPY --chown/--link, BuildKit bake and attestations, CNM and sidecar networks, SELinux bind mounts, .NET PublishContainer, daemon logging and live restore, exit codes, GPU containers, Compose Watch, and cargo-cult Docker anti-patterns), Section 16 Unit and Integration Testing (304 questions in 36 topics; original Q1–Q216 kept; Q217–Q304 are interview additions for AutoFixture and Bogus, FakeLogger, WebApplicationFactory edges, SQLite versus real engines, FluentAssertions licensing, named test smells, MediatR handler tests, SignalR and gRPC, more Glassdoor prompts, and cargo-cult testing anti-patterns), Section 17 Scenario-Based Interviews (304 questions in 36 topics; original Q1–Q216 kept; Q217–Q304 are interview additions for clocks and certificates, Kestrel and cancellation, SignalR sticky sessions, serialization breaks, CI/CD wrong artifacts, cloud cost and disk, Native AOT and Linux, duplicate schedulers, more Glassdoor prompts, and cargo-cult Kubernetes anti-patterns), Section 18 Git (304 questions in 36 topics; original Q1–Q216 kept; Q217–Q304 are interview additions for bisect, first-parent history, skip-worktree, case-only renames, refspecs, bundles, Azure Repos, more Glassdoor prompts, and cargo-cult assume-unchanged anti-patterns).

### Known limits

- Printed output in examples was compared with the `// comments` by the reviewers, not by an automated check (`check-code -- --run` prints it for manual comparison).
- Answers target C# 12-14 / .NET 8-10. C# 15 (closed hierarchies etc.) is not covered.
- No offline/PWA support yet, and no script yet that merges an exported edit file back into `content/`.
- Answers ship as one JS chunk per `content/<section>/` so Cloudflare Workers’ 25 MiB per-asset limit is not exceeded. The first load fetches every section in parallel, then the app is ready.
