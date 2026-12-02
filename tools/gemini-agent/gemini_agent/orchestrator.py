"""Question loop: resume, repair, retries, JSONL, exit codes."""

from __future__ import annotations

import random
import subprocess
import sys
import time
from pathlib import Path

from gemini_agent import extract, paths, prompt
from gemini_agent.browser import ChromeNotAvailable, NotSignedIn
from gemini_agent.factory import make_session
from gemini_agent.gemini_session import (
    ModelDowngrade,
    QuotaError,
    SkillChipError,
)
from gemini_agent.locators import LocatorError
from gemini_agent.logutil import JsonlLog
from gemini_agent.parser import (
    ParsedSection,
    RawQuestion,
    filename_for,
    id_of,
    load_aliases,
    parse_docs,
)
from gemini_agent.section_meta import SECTION_META, can_write_section_json, resolve_meta
from gemini_agent.validator import validate_body
from gemini_agent.wait import GenerationTimeout, RateLimitError, UnusualTraffic
from gemini_agent.writer import ensure_section_json, should_skip, write_answer, write_topic_json


class FakeSession:
    """Test double: no browser. responses is a list of raw markdown strings or exceptions."""

    def __init__(self, responses: list[object] | None = None) -> None:
        self.responses = list(responses or [])
        self.chats = 0
        self.sends = 0
        self.closed = False
        self.kind = "prompt"
        self.wrap_whole_doc = False
        self.last_prompt = ""

    def start(self) -> None:
        return None

    def close(self) -> None:
        self.closed = True

    def new_chat_and_invoke(self) -> None:
        self.chats += 1

    def send_prompt(self, text: str, **kwargs) -> None:
        self.sends += 1
        self.last_prompt = text

    def wait_response(self) -> str:
        return ""

    def extract_markdown(self) -> tuple[str, str]:
        if not self.responses:
            return "", "clipboard"
        item = self.responses.pop(0)
        if isinstance(item, Exception):
            raise item
        return str(item), "clipboard"

    def check_post_send_failures(self) -> None:
        return None


def _question_path(root: Path, section_id: str, q: RawQuestion) -> Path:
    return root / "content" / section_id / q.topic_id / filename_for(q.number)


def _merge_repair(first: extract.Cleaned, cont: extract.Cleaned) -> extract.Cleaned:
    """Keep the first turn's headings and append a remainder, or take a rewrite."""
    body = extract.stitch(first.body, cont.body)
    difficulty = first.difficulty
    if cont.raw_yaml.get("difficulty"):
        difficulty = cont.difficulty
    tags = cont.tags or first.tags
    return extract.Cleaned(
        difficulty=difficulty,
        tags=tags,
        body=body,
        raw_yaml={**first.raw_yaml, **cont.raw_yaml},
    )


def _write_raw(q: RawQuestion, raw: str) -> None:
    paths.raw_dir().mkdir(parents=True, exist_ok=True)
    (paths.raw_dir() / f"{q.id}.md").write_text(raw or "", encoding="utf-8")


def _base_for(section_id: str, q: RawQuestion, alias_of: str | None) -> dict:
    base = {
        "id": q.id,
        "number": q.number,
        "title": q.title,
        "order": q.order,
    }
    if alias_of:
        base["aliasOf"] = alias_of
    return base


def _ensure_topics(root: Path, parsed: ParsedSection) -> None:
    for topic_id, title, order in parsed.topics:
        write_topic_json(root, parsed.section_id, topic_id, title, order)


def prepare_section(args, parsed: ParsedSection) -> Path:
    root = paths.repo_root()
    meta = resolve_meta(
        parsed.section_id,
        title=args.section_title,
        description=args.section_description,
        order=args.section_order,
        topics=parsed.topics,
    )
    section_json = root / "content" / parsed.section_id / "_section.json"
    if (
        not section_json.is_file()
        and parsed.section_id not in SECTION_META
        and not args.section_title
    ):
        print(
            f"{parsed.section_id}: writing _section.json title={meta['title']!r} "
            "(pass --section-title to set the SPA display name)",
            file=sys.stderr,
        )
    if not can_write_section_json(meta):
        print(
            f"Unknown section {parsed.section_id!r}: pass --section-title",
            file=sys.stderr,
        )
        raise SystemExit(2)
    ensure_section_json(root, meta)
    _ensure_topics(root, parsed)
    return root


def dry_run(args, parsed: ParsedSection) -> int:
    root = paths.repo_root()
    aliases = load_aliases(root, parsed.section_id)
    start, end = args.start, args.end
    for q in parsed.questions:
        if start is not None and q.number < start:
            continue
        if end is not None and q.number > end:
            continue
        path = _question_path(root, parsed.section_id, q)
        rel = path.relative_to(root).as_posix()
        reason = None
        if str(q.number) in aliases:
            reason = "alias"
        else:
            reason = should_skip(path)
        extra = f"  [skip: {reason}]" if reason else ""
        print(f"{rel}  Q{q.number}  {q.title}{extra}")
    return 0


def write_skeletons(args, parsed: ParsedSection) -> int:
    root = prepare_section(args, parsed)
    aliases = load_aliases(root, parsed.section_id)
    for q in parsed.questions:
        path = _question_path(root, parsed.section_id, q)
        if path.is_file():
            continue
        alias_num = aliases.get(str(q.number))
        alias_of = id_of(parsed.section_id, alias_num) if alias_num else None
        write_answer(
            path,
            _base_for(parsed.section_id, q, alias_of),
            "medium",
            [],
            "done" if alias_of else "todo",
            "",
        )
    return 0


def _fill_from_raw(
    *,
    root: Path,
    parsed: ParsedSection,
    q: RawQuestion,
    raw: str,
    aliases: dict[str, int],
    log: JsonlLog | None,
) -> str:
    """Clean + validate + write. Returns status written."""
    alias_num = aliases.get(str(q.number))
    if alias_num:
        path = _question_path(root, parsed.section_id, q)
        write_answer(
            path,
            _base_for(parsed.section_id, q, id_of(parsed.section_id, alias_num)),
            "medium",
            [],
            "done",
            "",
        )
        return "skip-alias"

    _write_raw(q, raw)
    cleaned = extract.clean(raw)
    reasons = validate_body(
        cleaned.body, cleaned.tags, section_id=parsed.section_id
    )
    path = _question_path(root, parsed.section_id, q)
    if not reasons:
        write_answer(
            path,
            _base_for(parsed.section_id, q, None),
            cleaned.difficulty,
            cleaned.tags,
            "done",
            cleaned.body,
        )
        if log:
            log.write("written", number=q.number, status="done", id=q.id)
        return "done"
    write_answer(
        path,
        _base_for(parsed.section_id, q, None),
        cleaned.difficulty,
        cleaned.tags,
        "draft",
        cleaned.body,
    )
    if log:
        log.write("written", number=q.number, status="draft", reasons=reasons, id=q.id)
    return "draft"


def offline_one(args, parsed: ParsedSection) -> int:
    root = prepare_section(args, parsed)
    aliases = load_aliases(root, parsed.section_id)
    raw_path = Path(args.offline_file)
    raw = raw_path.read_text(encoding="utf-8")
    qs = [
        q
        for q in parsed.questions
        if (args.start is None or q.number >= args.start)
        and (args.end is None or q.number <= args.end)
    ]
    if not qs:
        print("No questions in range", file=sys.stderr)
        return 2
    q = qs[0]
    status = _fill_from_raw(
        root=root, parsed=parsed, q=q, raw=raw, aliases=aliases, log=None
    )
    print(f"Q{q.number:03d} {status} from {raw_path}")
    return 0 if status == "done" else 2


def _in_range(q: RawQuestion, start: int | None, end: int | None) -> bool:
    if start is not None and q.number < start:
        return False
    if end is not None and q.number > end:
        return False
    return True


def run_batch(args, parsed: ParsedSection, session=None) -> int:
    root = prepare_section(args, parsed)
    aliases = load_aliases(root, parsed.section_id)
    rules = prompt.writing_rules(prompt.load_content_guide(root))
    persona = prompt.mentor_role(prompt.load_mentor_skill(root))
    meta = resolve_meta(
        parsed.section_id,
        title=args.section_title,
        description=args.section_description,
        order=args.section_order,
    )
    log_name = time.strftime(f"{parsed.section_id}-%Y%m%d-%H%M%S.jsonl")
    log = JsonlLog(paths.logs_dir() / log_name)

    owns_session = session is None
    if session is None:
        session = make_session(args, log=log)
    counts = {"done": 0, "skip": 0, "draft": 0, "fail": 0}
    consecutive_ui = 0
    abort_after = args.abort_after
    delay_a, delay_b = args.delay
    wait_samples: list[float] = []
    exit_code = 0

    try:
        if owns_session:
            try:
                session.start()
            except (ChromeNotAvailable, NotSignedIn) as exc:
                print(str(exc), file=sys.stderr)
                return 3
            except (LocatorError, SkillChipError) as exc:
                print(f"Could not open chat UI: {exc}", file=sys.stderr)
                return 3
        for q in parsed.questions:
            if not _in_range(q, args.start, args.end):
                continue
            path = _question_path(root, parsed.section_id, q)
            rel = path.relative_to(root).as_posix()
            log.write("start", section=parsed.section_id, number=q.number, id=q.id, path=rel)

            alias_num = aliases.get(str(q.number))
            if alias_num:
                write_answer(
                    path,
                    _base_for(parsed.section_id, q, id_of(parsed.section_id, alias_num)),
                    "medium",
                    [],
                    "done",
                    "",
                )
                counts["skip"] += 1
                log.write("skip", number=q.number, reason="alias")
                print(f"Q{q.number:03d} SKIP alias")
                continue

            skip = should_skip(path)
            if skip:
                counts["skip"] += 1
                log.write("skip", number=q.number, reason=skip)
                print(f"Q{q.number:03d} SKIP {skip}")
                continue

            if args.probe:
                # probe writes logs/raw only
                pass

            t0 = time.monotonic()
            try:
                session.new_chat_and_invoke()
                env = prompt.envelope(
                    section_title=meta.get("title") or parsed.section_id,
                    section_id=parsed.section_id,
                    topic_title=q.topic_title,
                    number=q.number,
                    title=q.title,
                    rules=rules,
                    persona=persona,
                    wrap=prompt.WRAP_WHOLE_DOC,
                )
                session.send_prompt(env, number=q.number, title=q.title)
                log.write(
                    "sent",
                    number=q.number,
                    title=q.title,
                    prompt_chars=len(env),
                    kind=getattr(session, "kind", "prompt"),
                )
                session.wait_response()
                session.check_post_send_failures()
                raw, method = session.extract_markdown()
                wait_s = time.monotonic() - t0
                wait_samples.append(wait_s)
                log.write("complete", number=q.number, wait_s=round(wait_s, 1), extract=method)
                _write_raw(q, raw)

                if args.probe:
                    cleaned = extract.clean(raw)
                    ok = extract.looks_like_markdown(cleaned.body) and (
                        "```" in cleaned.body or "```" in raw
                    )
                    if not ok and not prompt.WRAP_WHOLE_DOC:
                        prompt.WRAP_WHOLE_DOC = True
                        session.new_chat_and_invoke()
                        env = prompt.envelope(
                            section_title=meta.get("title") or parsed.section_id,
                            section_id=parsed.section_id,
                            topic_title=q.topic_title,
                            number=q.number,
                            title=q.title,
                            rules=rules,
                            persona=persona,
                            wrap=True,
                        )
                        session.send_prompt(env, number=q.number, title=q.title)
                        session.wait_response()
                        raw, method = session.extract_markdown()
                        _write_raw(q, raw)
                        cleaned = extract.clean(raw)
                        ok = extract.looks_like_markdown(cleaned.body) and "```" in (
                            cleaned.body + raw
                        )
                    print(f"Q{q.number:03d} probe extract={method} markdown={ok}")
                    return 0 if ok else 2

                cleaned = extract.clean(raw)
                reasons = validate_body(
                    cleaned.body, cleaned.tags, section_id=parsed.section_id
                )
                if reasons:
                    first = cleaned
                    missing = extract.missing_headings(first.body)
                    keep = "## Short answer" in first.body and bool(missing)
                    log.write(
                        "repair",
                        number=q.number,
                        reasons=reasons,
                        keep_existing=keep,
                        missing=missing,
                    )
                    session.send_prompt(
                        prompt.repair_prompt(
                            reasons,
                            wrap=prompt.WRAP_WHOLE_DOC,
                            keep_existing=keep,
                            missing=missing,
                        )
                    )
                    session.wait_response()
                    session.check_post_send_failures()
                    raw, method = session.extract_markdown()
                    _write_raw(q, raw)
                    cont = extract.clean(raw)
                    cleaned = _merge_repair(first, cont)
                    reasons = validate_body(
                        cleaned.body, cleaned.tags, section_id=parsed.section_id
                    )

                if reasons:
                    write_answer(
                        path,
                        _base_for(parsed.section_id, q, None),
                        cleaned.difficulty,
                        cleaned.tags,
                        "draft",
                        cleaned.body,
                    )
                    counts["draft"] += 1
                    consecutive_ui = 0
                    print(f"Q{q.number:03d} DRAFT {'; '.join(reasons[:2])}")
                    log.write("written", number=q.number, status="draft")
                else:
                    write_answer(
                        path,
                        _base_for(parsed.section_id, q, None),
                        cleaned.difficulty,
                        cleaned.tags,
                        "done",
                        cleaned.body,
                    )
                    counts["done"] += 1
                    consecutive_ui = 0
                    print(f"Q{q.number:03d} done {wait_s:.1f}s {method}")
                    log.write("written", number=q.number, status="done")
            except QuotaError as exc:
                log.write("quota", message=str(exc), number=q.number)
                print(f"Q{q.number:03d} QUOTA {exc}", file=sys.stderr)
                return 4
            except (NotSignedIn, ChromeNotAvailable) as exc:
                print(str(exc), file=sys.stderr)
                return 3
            except (LocatorError, SkillChipError, GenerationTimeout, ModelDowngrade) as exc:
                consecutive_ui += 1
                counts["fail"] += 1
                try:
                    from gemini_agent.browser import dump as browser_dump

                    if getattr(session, "page", None) is not None:
                        browser_dump(session.page, f"{q.id}-ui")
                except Exception:
                    pass
                write_answer(
                    path,
                    _base_for(parsed.section_id, q, None),
                    "medium",
                    [],
                    "todo",
                    "",
                )
                log.write("fail", number=q.number, kind=type(exc).__name__, where=str(exc))
                print(f"Q{q.number:03d} FAIL {type(exc).__name__}")
                if consecutive_ui >= abort_after:
                    log.write("abort", reason="ui", after=consecutive_ui)
                    return 3
            except RateLimitError:
                print("rate limit: backing off 60s then 120s", file=sys.stderr)
                time.sleep(60)
                try:
                    session.new_chat_and_invoke()
                    session.send_prompt("continue")
                    session.wait_response()
                except RateLimitError:
                    time.sleep(120)
                    try:
                        session.wait_response()
                    except RateLimitError:
                        log.write("abort", reason="rate-limit")
                        return 3
            except UnusualTraffic:
                log.write("abort", reason="unusual-traffic")
                return 3
            except (KeyboardInterrupt, SystemExit):
                raise
            except Exception as exc:
                counts["fail"] += 1
                try:
                    from gemini_agent.browser import dump as browser_dump

                    if getattr(session, "page", None) is not None:
                        browser_dump(session.page, f"{q.id}-extract")
                except Exception:
                    pass
                write_answer(
                    path,
                    _base_for(parsed.section_id, q, None),
                    "medium",
                    [],
                    "todo",
                    "",
                )
                log.write(
                    "fail",
                    number=q.number,
                    kind=type(exc).__name__,
                    where=str(exc),
                )
                print(f"Q{q.number:03d} FAIL {type(exc).__name__}")

            if delay_b > 0:
                time.sleep(random.uniform(delay_a, delay_b))
    finally:
        if owns_session:
            session.close()

    if counts["draft"] or counts["fail"]:
        exit_code = 2
    print(
        f"done={counts['done']} skip={counts['skip']} "
        f"draft={counts['draft']} fail={counts['fail']}"
    )
    if wait_samples:
        ordered = sorted(wait_samples)
        p50 = ordered[len(ordered) // 2]
        p95 = ordered[min(len(ordered) - 1, int(len(ordered) * 0.95))]
        print(f"wait_s p50={p50:.1f} p95={p95:.1f}")

    if args.validate:
        subprocess.run(["npm", "run", "validate"], cwd=str(root), check=False)
    if args.check_code:
        subprocess.run(["npm", "run", "check-code"], cwd=str(root), check=False)
    return exit_code
