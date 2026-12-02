"""argparse CLI for python -m gemini_agent."""

from __future__ import annotations

import argparse
import sys

from gemini_agent import paths, prompt
from gemini_agent.identity import DEFAULT_GEM_NAME, DEFAULT_PROVIDER
from gemini_agent.parser import parse_docs


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="gemini_agent",
        description="Fill content/<section>/<topic>/qNNN.md from Docs/<section>.md via ChatGPT (default) or Gemini.",
    )
    p.add_argument("section", nargs="?", help="Section id, e.g. section2 (Docs/section2.md)")
    p.add_argument(
        "--login",
        action="store_true",
        help="Open the agent Chrome window and a ChatGPT tab (headed only; --provider gemini for Gemini)",
    )
    p.add_argument(
        "--probe",
        action="store_true",
        help="One question, headed, write only logs/raw/. Go/no-go gate.",
    )
    p.add_argument("--offline-file", metavar="PATH", help="Skip browser; clean + write one saved raw response")
    p.add_argument("--start", type=int, default=None, help="Inclusive question number")
    p.add_argument("--end", type=int, default=None, help="Inclusive question number")
    p.add_argument("--dry-run", action="store_true", help="Parse and print paths; no Gemini, no writes")
    headed = p.add_mutually_exclusive_group()
    headed.add_argument("--headed", dest="headed", action="store_true", default=True)
    headed.add_argument("--headless", dest="headless", action="store_true", default=False)
    p.add_argument(
        "--browser",
        choices=("chrome", "msedge", "chromium"),
        default="chrome",
        help="Ignored: the agent attaches to the Chrome you already opened",
    )
    p.add_argument(
        "--cdp-url",
        default="http://127.0.0.1:9222",
        help="Chrome DevTools URL (start Chrome with --remote-debugging-port=9222)",
    )
    p.add_argument(
        "--restart-chrome",
        action="store_true",
        help="Relaunch only the agent Chrome window (everyday Chrome is not closed)",
    )
    p.add_argument(
        "--provider",
        choices=("chatgpt", "gemini"),
        default=DEFAULT_PROVIDER,
        help="chatgpt (default) drives chatgpt.com. gemini is the old Google UI.",
    )
    p.add_argument("--account", choices=("personal", "workspace", "auto"), default="auto")
    p.add_argument(
        "--surface",
        choices=("prompt", "gems", "skills", "auto"),
        default="auto",
        help="auto/prompt = inline mentor in the envelope (no @). skills = @ invoke. gems = Workspace gallery.",
    )
    p.add_argument("--gem-name", default=DEFAULT_GEM_NAME)
    p.add_argument("--gem-url", default=None, help="Workspace Gem definition URL (not a conversation)")
    p.add_argument("--delay", nargs=2, type=float, default=[8.0, 15.0], metavar=("A", "B"))
    p.add_argument("--timeout", type=float, default=180.0)
    p.add_argument("--abort-after", type=int, default=3)
    p.add_argument("--trace", action="store_true")
    p.add_argument("--validate", action="store_true")
    p.add_argument("--check-code", action="store_true")
    p.add_argument(
        "--section-title",
        default=None,
        help="SPA display title. Optional for a new Docs/sectionN.md (defaults to 'Section N').",
    )
    p.add_argument("--section-description", default=None)
    p.add_argument("--section-order", type=int, default=None)
    p.add_argument("--write-skeletons", action="store_true")
    p.add_argument(
        "--wrap-whole-doc",
        action="store_true",
        help="Ask the model to wrap the whole document in one markdown fence (PR0 pivot)",
    )
    return p


def _load_section(section_id: str):
    docs = paths.docs_section(section_id)
    if not docs.is_file():
        print(f"Missing {docs}", file=sys.stderr)
        raise SystemExit(2)
    return parse_docs(docs, section_id)


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    args.headless = bool(getattr(args, "headless", False))
    if args.headless:
        print(
            "--headless is ignored: the agent uses a headed Chrome window",
            file=sys.stderr,
        )
        args.headless = False

    prompt.WRAP_WHOLE_DOC = bool(args.wrap_whole_doc)

    if args.login:
        from gemini_agent.factory import make_session

        session = make_session(args)
        try:
            session.login_only()
        except Exception as exc:
            from gemini_agent.browser import ChromeNotAvailable

            if isinstance(exc, ChromeNotAvailable):
                print(str(exc), file=sys.stderr)
                return 3
            raise
        finally:
            session.close()
        return 0

    if not args.section:
        print("section id required (unless --login)", file=sys.stderr)
        return 2

    # Missing guide or mentor skill is a startup error before the browser opens.
    try:
        prompt.load_content_guide(paths.repo_root())
        prompt.load_mentor_skill(paths.repo_root())
    except FileNotFoundError as exc:
        print(str(exc), file=sys.stderr)
        return 2

    parsed = _load_section(args.section)
    from gemini_agent import orchestrator

    if args.dry_run:
        return orchestrator.dry_run(args, parsed)
    if args.write_skeletons:
        return orchestrator.write_skeletons(args, parsed)
    if args.offline_file:
        if args.start is None and args.end is None:
            args.start, args.end = 1, 1
        return orchestrator.offline_one(args, parsed)
    if args.probe:
        if args.start is None and args.end is None:
            args.start, args.end = 1, 1
        args.headless = False
        return orchestrator.run_batch(args, parsed)
    return orchestrator.run_batch(args, parsed)
