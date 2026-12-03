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

Progress, bookmarks are stored in this browser (IndexedDB). They are never uploaded. Browsers can clear site data, so use **⇅ Backup** to export a JSON file now and then.

### Known limits

- Printed output in examples was compared with the `// comments` by the reviewers, not by an automated check (`check-code -- --run` prints it for manual comparison).
- Answers target C# 12-14 / .NET 8-10. C# 15 (closed hierarchies etc.) is not covered.
- No offline/PWA support yet, and no script yet that merges an exported edit file back into `content/`.
