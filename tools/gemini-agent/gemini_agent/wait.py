"""Wait until generation finishes. Clock is float monotonic seconds."""

from __future__ import annotations

import time

from gemini_agent import locators as default_ui


class UnusualTraffic(Exception):
    pass


class RateLimitError(Exception):
    pass


class GenerationTimeout(Exception):
    def __init__(self, waited_s: float) -> None:
        self.waited_s = waited_s
        super().__init__(f"generation timed out after {waited_s:.1f}s")


class RealClock:
    def now(self) -> float:
        return time.monotonic()

    def sleep(self, seconds: float) -> None:
        time.sleep(seconds)


DEFAULT_HARD_CAP_S = 1200.0


def _call(fn, *args, default=None):
    if not callable(fn):
        return default
    try:
        return fn(*args)
    except Exception:
        return default


def _payload(page, loc) -> str:
    """Last-turn markdown when the UI exposes it, else response inner_text.

    ChatGPT writing-block inner_text is a virtualized viewport (s8-q001: inner
    text stuck on Example while data-markdown-copy-text kept growing).
    `wait_payload` returns the last canvas attribute even when empty so a
    new repair canvas is not mistaken for the previous turn.
    """
    payload_fn = getattr(loc, "wait_payload", None)
    if callable(payload_fn):
        try:
            return str(payload_fn(page) or "")
        except Exception:
            pass
    md_fn = getattr(loc, "markdown_copy_text", None)
    md = str(_call(md_fn, page, default="") or "")
    inner = loc.response_text(page) or ""
    if md.strip():
        return md
    return inner


def wait_until_complete(
    page,
    clock,
    timeout_s: float = 180.0,
    *,
    baseline_text: str = "",
    hard_cap_s: float = DEFAULT_HARD_CAP_S,
    ui=None,
) -> str:
    """Copy only after this turn finishes.

    Stop visible, thinking-dots, or composer still in the generating slot
    (Send/Voice hidden) = still generating. Do not fire the idle timeout
    while that is true (Q011 dump: Stop response square still up after 180s;
    s8-q001: canvas finished and Start Voice returned, but wait had already
    armed the 180s idle timer because Stop was missed and inner_text did
    not grow). Stop-gone starts a 2.5s stability window.
    Never complete on the previous turn's leftover text (`baseline_text`).
    Prefer: saw Stop, then Stop gone, length frozen, Copy visible.
    ChatGPT: writing-block (canvas) Copy, bubble-turn Copy, or sr-only
    "Response complete" also count as copy_ok once Stop/thinking are gone.
    `ui` is the locator module (Gemini locators or chatgpt_locators).
    """
    loc = ui or default_ui
    t0 = clock.now()
    deadline = t0 + timeout_s
    cap = max(float(hard_cap_s), float(timeout_s))
    saw_stop = False
    stable_since: float | None = None
    last_len = -1
    last_blocks = -1
    baseline = (baseline_text or "").strip()

    while True:
        now = clock.now()
        if loc.unusual_traffic(page):
            raise UnusualTraffic()
        if loc.rate_limited(page):
            raise RateLimitError()

        thinking = loc.thinking_visible(page)
        stop_on = loc.stop_visible(page)
        busy = bool(
            _call(getattr(loc, "composer_generating", None), page, default=False)
        )
        text = _payload(page, loc)
        n = len(text)
        blocks = last_blocks
        count_fn = getattr(loc, "count_present", None)
        resp = getattr(loc, "RESPONSE", None)
        if callable(count_fn) and resp is not None:
            blocks = int(_call(count_fn, page, resp, default=0) or 0)
        grew = n != last_len or blocks != last_blocks
        complete = bool(
            _call(getattr(loc, "generation_complete", None), page, default=False)
        )
        # Voice/Send locators can miss after the canvas is done. sr-only
        # "Response complete" still means this turn finished (s8-q001).
        still_going = stop_on or thinking or (busy and not complete)

        if still_going or grew:
            # Keep waiting until Stop is hidden and the stream is idle.
            deadline = max(deadline, now + timeout_s)

        if stop_on or (busy and not complete):
            saw_stop = saw_stop or stop_on
            stable_since = None
        elif stable_since is None:
            stable_since = now

        if grew:
            last_len = n
            last_blocks = blocks
            if not still_going:
                stable_since = now

        copy_visible = loc.copy_button_on_last_response(page)
        copy_ok = (
            (copy_visible or complete)
            and not thinking
            and not stop_on
            and (complete or not busy)
        )
        is_new = n > 200 and text.strip() != baseline

        if (
            copy_ok
            and stable_since is not None
            and (now - stable_since) >= 2.5
            and is_new
            and not still_going
        ):
            # Happy path: Stop appeared (generation started) then vanished.
            # sr-only "Response complete" also means this turn is done, even
            # when the Stop locator missed (s8-q001 repair canvas).
            if saw_stop or complete:
                return text
            # Stop locator missed: only then allow the 8s fallback, and only
            # if this turn grew past the previous response.
            if (now - t0) >= 8.0 and n > len(baseline):
                return text

        if now - t0 > cap:
            raise GenerationTimeout(now - t0)
        if now > deadline:
            raise GenerationTimeout(now - t0)
        clock.sleep(0.4)
