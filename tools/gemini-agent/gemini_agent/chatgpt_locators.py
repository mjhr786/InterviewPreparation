"""ChatGPT web UI locator cascade. Unverified until a headed --probe comments them.

ARIA / data-testid first, CSS last. NEVER page-wide get_by_text(/thinking/i) —
answer bodies use that word.

ChatGPT answers in two shapes on this account (dump s2-q011-ui 24 Nov 2026):
- bubble: `[data-content-search-unit-key$=":assistant"]` / `[data-response-body]`,
  Copy on the last `.turn-action-controls` of that turn.
- canvas: `[data-testid="chatgpt-writing-block"]` inside the same assistant
  unit, Copy on the writing-block header, markdown on `data-markdown-copy-text`.
Wait/copy/extract pick the shape that is present. Never click the hidden
user-message Copy or an in-snippet csharp Copy. Conversation locators are
scoped to `[data-app-shell-active-page="true"]` because New chat leaves the
previous thread in the DOM as `display:none`.
"""

from __future__ import annotations

import re
from collections.abc import Callable, Sequence

from gemini_agent.locators import (
    LocatorError,
    click_first_visible,
    click_when_visible,
    first_present,
    first_visible,
    wait_first_visible,
)

# Re-export helpers so wait.py can take this module as `ui`.
__all__ = [
    "BUBBLE",
    "COPY",
    "COPY_BUBBLE",
    "COPY_DOCUMENT",
    "LocatorError",
    "NEW_CHAT",
    "PROMPT",
    "QUOTA",
    "RATE_LIMIT",
    "RESPONSE",
    "RESPONSE_COMPLETE",
    "SEND",
    "SIGN_IN",
    "STOP",
    "THINKING",
    "UNUSUAL",
    "USER_BUBBLE",
    "WRITING_BLOCK",
    "click_copy_last_response",
    "click_first_visible",
    "click_when_visible",
    "composer_generating",
    "composer_text",
    "composer_visible",
    "copy_button_on_last_response",
    "count_present",
    "first_present",
    "first_visible",
    "flash_downgrade",
    "generation_complete",
    "quota_hit",
    "response_kind",
    "rate_limited",
    "response_text",
    "sign_in_visible",
    "stop_visible",
    "thinking_visible",
    "unusual_traffic",
    "wait_first_visible",
    "wait_payload",
    "writing_block_markdown",
    "markdown_copy_text",
    "markdown_copy_texts",
    "last_turn_markdown",
    "RESPONSE_last",
    "active_root",
    "on_home_landing",
]


def _is_playwright(page: object) -> bool:
    return hasattr(page, "get_by_role")


def _last_visible(loc, timeout_ms: int = 200):
    """Last matching element that Playwright considers visible."""
    try:
        n = loc.count()
    except Exception:
        return None
    for i in range(n - 1, -1, -1):
        el = loc.nth(i)
        try:
            if el.is_visible(timeout=timeout_ms):
                return el
        except Exception:
            continue
    return None


def _any_visible(page, locators: Sequence[Callable], timeout_ms: int = 200) -> bool:
    for make in locators:
        try:
            loc = make(page)
            if loc.count() > 0 and loc.first.is_visible(timeout=timeout_ms):
                return True
        except Exception:
            continue
    return False


# ChatGPT app shell keeps previous threads in the DOM after New chat
# (dump transcript-not-empty 24 Nov 2026):
#   data-app-shell-active-page="false"  style="display:none !important"
#   still has user=1 + assistant=1 from the last turn.
#   data-app-shell-active-page="true" data-rail-home-surface="home"
#   is the empty landing ("Hey, … Ready to dive in?").
# Page-wide USER_BUBBLE/RESPONSE counts then fail empty-transcript.
# Sidebar New chat lives *outside* this node — keep NEW_CHAT on `page`.
ACTIVE_PAGE = '[data-app-shell-active-page="true"]'
HOME_SURFACE = '[data-rail-home-surface="home"]'


def active_root(page):
    """Visible ChatGPT page. Hidden previous threads stay in the shell."""
    if not _is_playwright(page):
        return page
    try:
        loc = page.locator(ACTIVE_PAGE)
        if loc.count() > 0:
            return loc.first
    except Exception:
        pass
    return page


def on_home_landing(page) -> bool:
    """True on the empty New-chat home (data-rail-home-surface=home)."""
    if not _is_playwright(page):
        return bool(getattr(page, "home", False))
    try:
        loc = page.locator(HOME_SURFACE)
        return loc.count() > 0
    except Exception:
        return False


def RESPONSE_last(page):
    """first_present(RESPONSE).last, or an empty locator."""
    if not _is_playwright(page):
        return getattr(page, "response_last", page)
    loc = first_present(page, RESPONSE)
    if loc is None:
        return page.locator("chatgpt-agent-no-response")
    return loc.last


# --- cascades (ARIA / data-testid first, CSS last) ---
# Live dump s2-q011-ui 24 Nov 2026 (signed-in home): composer is
# <div contenteditable role="textbox" class="ProseMirror" aria-label="Ask ChatGPT"
#  data-composer-markdown> with inner <p data-placeholder="Ask ChatGPT">.
# No #prompt-textarea, no data-testid=prompt-textarea. Form has
# data-chatgpt-composer / data-thread-find-composer. Empty composer shows
# Voice ("Start Voice"), not Send — Send appears after text (or Enter sends).
# New chat: aria-label="New chat" (not create-new-chat-button).

PROMPT = [
    lambda p: active_root(p).get_by_role("textbox", name=re.compile(r"ask chatgpt|ask anything|message chatgpt|send a message", re.I)),
    lambda p: active_root(p).locator("[data-chatgpt-composer]").get_by_role("textbox"),
    lambda p: active_root(p).get_by_label(re.compile(r"ask chatgpt|ask anything|message chatgpt", re.I)),
    lambda p: active_root(p).get_by_placeholder(re.compile(r"ask chatgpt|ask anything|message chatgpt", re.I)),
    lambda p: active_root(p).locator('[data-chatgpt-composer] [contenteditable="true"][role="textbox"]'),
    lambda p: active_root(p).locator("[data-composer-markdown]"),
    lambda p: active_root(p).locator('form[data-chatgpt-composer] div.ProseMirror[contenteditable="true"]'),
    lambda p: active_root(p).locator("#prompt-textarea"),
    lambda p: active_root(p).locator('[data-testid="prompt-textarea"]'),
    lambda p: active_root(p).locator('div#prompt-textarea[contenteditable="true"]'),
    lambda p: active_root(p).locator('form[data-type="unified-composer"] #prompt-textarea'),
    lambda p: active_root(p).locator('[contenteditable="true"][data-lexical-editor="true"]'),
    lambda p: active_root(p).locator('textarea[name="prompt-textarea"]'),
]
SEND = [
    lambda p: active_root(p).get_by_role("button", name=re.compile(r"^send( prompt| message)?$", re.I)),
    lambda p: active_root(p).get_by_label(re.compile(r"^send( prompt| message)?$", re.I)),
    lambda p: active_root(p).locator('[data-testid="send-button"]'),
    lambda p: active_root(p).locator("#composer-submit-button"),
    lambda p: active_root(p).locator('button[data-testid*="composer-send"]'),
    lambda p: active_root(p).locator("[data-composer-send]"),
    lambda p: active_root(p).locator('form[data-chatgpt-composer] button[type="submit"]'),
]
STOP = [
    lambda p: active_root(p).get_by_role("button", name=re.compile(r"^stop( generating| streaming| response)?$", re.I)),
    lambda p: active_root(p).get_by_label(re.compile(r"^stop( generating| streaming| response)?$", re.I)),
    lambda p: active_root(p).get_by_role("button", name=re.compile(r"^stop\b", re.I)),
    lambda p: active_root(p).locator('[data-testid="stop-button"]'),
    lambda p: active_root(p).locator('[data-testid="composer-stop-button"]'),
    lambda p: active_root(p).locator('button[aria-label="Stop streaming"]'),
    lambda p: active_root(p).locator('button[aria-label="Stop generating"]'),
    lambda p: active_root(p).locator('button[aria-label="Stop"]'),
    lambda p: active_root(p).locator('[data-chatgpt-composer] button[aria-label*="Stop" i]'),
]
# Empty composer shows Start Voice. During generation that slot is Stop
# (often an unnamed square). Send/Voice both hidden => still generating.
START_VOICE = [
    lambda p: active_root(p).get_by_role("button", name=re.compile(r"^start voice$", re.I)),
    lambda p: active_root(p).locator('button[aria-label="Start Voice"]'),
]
# Live dump s2-q011-ui 24 Nov 2026: both shapes share the new Chat/Work
# layout. Classic data-message-author-role / copy-turn-action-button are
# absent. Turns are data-content-search-unit-key …:user / …:assistant.
# Canvas (optional) is a writing-block inside data-response-body.
# Markdown for canvas is data-markdown-copy-text. sr-only status:
# "Response complete". Do not use data-conversation-role for RESPONSE
# inner_text — that node is an sr-only h4 ("ChatGPT said:").
WRITING_BLOCK = [
    lambda p: active_root(p).locator('[data-testid="chatgpt-writing-block"]'),
    lambda p: active_root(p).locator("[data-oai-writing-block-surface]"),
    lambda p: active_root(p).locator('[data-writing-block-variant="document"]'),
    lambda p: active_root(p).locator('[data-markdown-copy="rich-block"]'),
    lambda p: active_root(p).locator("[data-markdown-copy-text]"),
]
BUBBLE = [
    lambda p: active_root(p).locator('[data-content-search-unit-key$=":assistant"]'),
    lambda p: active_root(p).locator('[data-chatgpt-search-unit-key$=":assistant"]'),
    lambda p: active_root(p).locator("[data-response-body]"),
    lambda p: active_root(p).locator('[data-message-author-role="assistant"]'),
    lambda p: active_root(p).locator('section[data-turn="assistant"]'),
    lambda p: active_root(p).locator('[data-testid^="conversation-turn-"][data-turn="assistant"]'),
]
RESPONSE = WRITING_BLOCK + BUBBLE
USER_BUBBLE = [
    lambda p: active_root(p).locator("[data-user-message-bubble]"),
    lambda p: active_root(p).locator('[data-user-message-has-prompt="true"]'),
    lambda p: active_root(p).locator('[data-content-search-unit-key$=":user"]'),
    lambda p: active_root(p).locator('[data-chatgpt-search-unit-key$=":user"]'),
    lambda p: active_root(p).locator('[data-message-author-role="user"]'),
    lambda p: active_root(p).locator('section[data-turn="user"]'),
    lambda p: active_root(p).locator('[data-testid^="conversation-turn-"][data-turn="user"]'),
]
# Canvas header Copy. loc.first — loc.last can be a code-block Copy.
COPY_DOCUMENT = [
    lambda p: active_root(p).locator('[data-testid="chatgpt-writing-block"] header button[aria-label="Copy"]'),
    lambda p: active_root(p).locator('[data-testid="chatgpt-writing-block"] button[aria-label="Copy"]'),
    lambda p: active_root(p).locator("[data-oai-writing-block-surface] header button[aria-label='Copy']"),
]
# Bubble Copy lives on the last .turn-action-controls of the last turn
# (sibling of data-response-body, not always a descendant). loc.last
# skips the user-message Copy on the first action row.
COPY_BUBBLE = [
    lambda p: active_root(p).locator("[data-content-search-turn-key]").last.locator(".turn-action-controls").last.get_by_role(
        "button", name=re.compile(r"^copy( response)?$", re.I)
    ),
    lambda p: active_root(p).locator('[data-content-search-unit-key$=":assistant"]').last.locator(
        ".turn-action-controls"
    ).get_by_role("button", name=re.compile(r"^copy( response)?$", re.I)),
    lambda p: active_root(p).locator(".turn-action-controls").last.get_by_role(
        "button", name=re.compile(r"^copy( response)?$", re.I)
    ),
    lambda p: active_root(p).locator('[data-testid="copy-turn-action-button"]'),
]
# Classic / in-turn Copy. Scope to last response so csharp Copy is not last.
COPY_TURN = [
    lambda p: RESPONSE_last(p).get_by_role("button", name=re.compile(r"^copy( response)?$", re.I)),
    lambda p: RESPONSE_last(p).locator('[data-testid="copy-turn-action-button"]'),
    lambda p: RESPONSE_last(p).locator('button[aria-label="Copy response"]'),
    lambda p: RESPONSE_last(p).locator('button[aria-label="Copy"]'),
]
COPY = COPY_DOCUMENT + COPY_BUBBLE + COPY_TURN
RESPONSE_COMPLETE = [
    lambda p: active_root(p).get_by_role("status", name=re.compile(r"^response complete$", re.I)),
    # s8-q001 dump: sr-only "Response complete" sits outside the first
    # data-app-shell-active-page node (zoom overlay / live region).
    lambda p: p.get_by_role("status", name=re.compile(r"^response complete$", re.I)),
]
NEW_CHAT = [
    lambda p: p.get_by_role("button", name=re.compile(r"^new chat$", re.I)),
    lambda p: p.get_by_role("link", name=re.compile(r"^new chat$", re.I)),
    lambda p: p.get_by_label(re.compile(r"^new chat$", re.I)),
    lambda p: p.get_by_title(re.compile(r"new chat", re.I)),
    lambda p: p.locator('[aria-label="New chat"]'),
    lambda p: p.locator('[data-testid="create-new-chat-button"]'),
    lambda p: p.locator('a[data-testid="create-new-chat-button"]'),
]
SIDEBAR_OPEN = [
    lambda p: p.get_by_role("button", name=re.compile(r"open sidebar", re.I)),
    lambda p: p.get_by_label(re.compile(r"open sidebar|main menu|^menu$", re.I)),
]
# Generating-turn only. NEVER page-wide get_by_text(/thinking/i).
THINKING = [
    lambda p: active_root(p).get_by_role("button", name=re.compile(r"stop (thinking|streaming)", re.I)),
    lambda p: active_root(p).get_by_role("status", name=re.compile(r"thinking", re.I)),
    lambda p: RESPONSE_last(p).locator("[aria-busy='true']"),
    lambda p: active_root(p).locator(".result-streaming"),
    lambda p: RESPONSE_last(p).locator('[data-testid*="reasoning"]'),
    lambda p: RESPONSE_last(p).locator('[data-testid*="thinking"]'),
]
FLASH_BANNER = [
    lambda p: p.get_by_text(re.compile(r"switched to (flash|gpt-4o mini)", re.I)),
]
UNUSUAL = [
    lambda p: p.get_by_text(
        re.compile(r"just a moment|verify you are human|unusual traffic|are you a robot|not a robot", re.I)
    ),
]
RATE_LIMIT = [
    lambda p: p.get_by_text(re.compile(r"try again later|too many requests|something went wrong", re.I)),
]
QUOTA = [
    lambda p: p.get_by_text(
        re.compile(
            r"you.?ve (hit|reached) (the |your )?(free plan )?limit|"
            r"upgrade to chatgpt plus|come back later",
            re.I,
        )
    ),
]
SIGN_IN = [
    lambda p: p.get_by_role("button", name=re.compile(r"^(log in|sign in|sign up)$", re.I)),
    lambda p: p.get_by_role("link", name=re.compile(r"^(log in|sign in|sign up)$", re.I)),
    lambda p: p.locator('[data-testid="login-button"]'),
    lambda p: p.locator('[data-testid="signup-button"]'),
    lambda p: p.locator('a[href^="/auth/login"]'),
    lambda p: p.locator('a[href^="/auth/signup"]'),
]


def thinking_visible(page) -> bool:
    """THINKING locators only; never page-wide text matching /thinking/i."""
    if not _is_playwright(page):
        return bool(getattr(page, "thinking", False))
    for make in THINKING:
        try:
            loc = make(page)
            if loc.count() > 0 and loc.first.is_visible(timeout=200):
                return True
        except Exception:
            continue
    return False


def stop_visible(page) -> bool:
    """True while Stop streaming / Stop generating is showing."""
    if not _is_playwright(page):
        return bool(getattr(page, "stop", False))
    return _any_visible(page, STOP)


def composer_generating(page) -> bool:
    """True while the composer send slot is the Stop square.

    Empty composer shows Start Voice. After typing, Send appears. While
    ChatGPT is generating both are hidden (s8-q001 dump: Start Voice
    returns only when the canvas is finished). Do not idle-timeout in
    that window even if the Stop locator missed.
    """
    if not _is_playwright(page):
        return bool(getattr(page, "generating", False))
    if stop_visible(page):
        return True
    if _any_visible(page, START_VOICE) or _any_visible(page, SEND):
        return False
    return count_present(page, USER_BUBBLE) > 0


def _count_first(page, locators: Sequence[Callable]) -> int:
    loc = first_present(page, locators)
    if loc is None:
        return 0
    try:
        return loc.count()
    except Exception:
        return 0


def response_kind(page) -> str:
    """'canvas' if a writing-block is present, else 'bubble' if a chat turn is.

    ChatGPT uses both on this account. Canvas sits inside the assistant
    unit, so canvas wins when both exist (the document is the answer).
    """
    if not _is_playwright(page):
        return str(getattr(page, "kind", "") or "")
    if _count_first(page, WRITING_BLOCK) > 0:
        return "canvas"
    if _count_first(page, BUBBLE) > 0:
        return "bubble"
    return ""


def _last_visible_inner_text(page) -> str:
    loc = first_present(page, WRITING_BLOCK) or first_present(page, BUBBLE)
    if loc is None:
        return ""
    target = _last_visible(loc, timeout_ms=200)
    if target is None:
        try:
            target = loc.last
        except Exception:
            return ""
    try:
        return target.inner_text(timeout=800) or ""
    except Exception:
        return ""


def response_text(page) -> str:
    """Last-turn markdown when the canvas has it, else last visible inner_text.

    Default Playwright inner_text waits 30s and the writing-block viewport
    often omits `##` headings (s8-q001 extract=dom_text).
    """
    if not _is_playwright(page):
        if hasattr(page, "writing_markdown"):
            return str(getattr(page, "writing_markdown") or "")
        return str(getattr(page, "text", "") or "")
    md = last_turn_markdown(page)
    if (md or "").strip():
        return md
    return _last_visible_inner_text(page)


def copy_button_on_last_response(page) -> bool:
    if not _is_playwright(page):
        return bool(getattr(page, "copy", False))
    for make in COPY_DOCUMENT:
        try:
            loc = make(page)
            target = _last_visible(loc, timeout_ms=200)
            if target is not None:
                return True
        except Exception:
            continue
    for make in COPY_BUBBLE + COPY_TURN:
        try:
            loc = make(page)
            target = _last_visible(loc, timeout_ms=200)
            if target is not None:
                return True
        except Exception:
            continue
    return False


def click_copy_last_response(page) -> None:
    """Last writing-block header Copy, else last bubble-turn Copy."""
    if not _is_playwright(page):
        return
    kind = response_kind(page)
    document_first = COPY_DOCUMENT if kind in ("", "canvas") else []
    bubble_next = COPY_BUBBLE if kind in ("", "bubble", "canvas") else []
    for make in document_first:
        try:
            loc = make(page)
            if loc.count() == 0:
                continue
            target = _last_visible(loc, timeout_ms=2000)
            if target is not None:
                target.click()
                return
        except Exception:
            continue
    for make in bubble_next:
        try:
            loc = make(page)
            if loc.count() == 0:
                continue
            target = loc.last
            if target.is_visible(timeout=2000):
                target.click()
                return
        except Exception:
            continue
    for make in COPY_TURN:
        try:
            loc = make(page)
            if loc.count() == 0:
                continue
            target = loc.last
            if target.is_visible(timeout=2000):
                target.click()
                return
        except Exception:
            continue
    raise LocatorError("COPY", ["COPY"])


def writing_block_markdown(page) -> str:
    """ChatGPT canvas stores the Copy payload on data-markdown-copy-text."""
    return markdown_copy_text(page)


def markdown_copy_texts(page) -> list:
    """data-markdown-copy-text on each writing-block, including empty last canvas."""
    if not _is_playwright(page):
        if hasattr(page, "writing_markdowns"):
            return list(getattr(page, "writing_markdowns") or [])
        if hasattr(page, "writing_markdown"):
            return [str(getattr(page, "writing_markdown") or "")]
        return []
    try:
        texts = page.evaluate(
            """() => {
              const root = document.querySelector('[data-app-shell-active-page="true"]') || document;
              const blocks = [...root.querySelectorAll('[data-testid="chatgpt-writing-block"]')];
              const nodes = blocks.length
                ? blocks
                : [...root.querySelectorAll('[data-markdown-copy-text]')];
              return nodes.map(n => n.getAttribute('data-markdown-copy-text') || '');
            }"""
        )
        if isinstance(texts, list):
            return [str(t or "") for t in texts]
    except Exception:
        pass
    loc = first_present(page, WRITING_BLOCK)
    if loc is None:
        return []
    try:
        n = loc.count()
        out = []
        for i in range(n):
            out.append(loc.nth(i).get_attribute("data-markdown-copy-text") or "")
        return out
    except Exception:
        return []


def last_turn_markdown(page) -> str:
    """Last writing-block markdown attribute, even when still empty."""
    texts = markdown_copy_texts(page)
    if not texts:
        return ""
    return texts[-1]


def markdown_copy_text(page) -> str:
    """Last non-empty data-markdown-copy-text (canvas or bubble)."""
    if not _is_playwright(page):
        return str(getattr(page, "writing_markdown", "") or "")
    for text in reversed(markdown_copy_texts(page)):
        if (text or "").strip():
            return text
    loc = first_present(page, WRITING_BLOCK)
    if loc is None:
        return ""
    try:
        if loc.count() == 0:
            return ""
        return loc.last.get_attribute("data-markdown-copy-text") or ""
    except Exception:
        return ""


def wait_payload(page) -> str:
    """Text wait.py should watch for this turn.

    A new canvas starts with an empty data-markdown-copy-text. Returning the
    previous block's markdown would look like 'no growth' and idle-timeout
    (s8-q001 repair). Empty last attribute is a real signal.
    """
    if not _is_playwright(page):
        if hasattr(page, "writing_markdown"):
            return str(getattr(page, "writing_markdown") or "")
        return str(getattr(page, "text", "") or "")
    texts = markdown_copy_texts(page)
    if texts:
        return texts[-1]
    return _last_visible_inner_text(page)


def generation_complete(page) -> bool:
    """True when ChatGPT's sr-only 'Response complete' status is in the DOM.

    That node is visually hidden (`sr-only`), so do not require is_visible.
    """
    if not _is_playwright(page):
        return bool(getattr(page, "complete", False))
    for make in RESPONSE_COMPLETE:
        try:
            loc = make(page)
            if loc.count() > 0:
                return True
        except Exception:
            continue
    return False


def count_present(page, locators: Sequence[Callable]) -> int:
    if not _is_playwright(page):
        if locators is USER_BUBBLE:
            return int(getattr(page, "user_count", 0))
        if locators is RESPONSE:
            return int(getattr(page, "response_count", 0))
        return 0
    if locators is RESPONSE:
        # Canvas sits inside the assistant unit. max avoids double-count
        # while still seeing a bubble-only turn.
        return max(_count_first(page, WRITING_BLOCK), _count_first(page, BUBBLE))
    return _count_first(page, locators)


def unusual_traffic(page) -> bool:
    if not _is_playwright(page):
        return bool(getattr(page, "unusual", False))
    return first_visible(page, UNUSUAL, timeout_ms=200) is not None


def rate_limited(page) -> bool:
    if not _is_playwright(page):
        return bool(getattr(page, "rate_limit", False))
    return first_visible(page, RATE_LIMIT, timeout_ms=200) is not None


def quota_hit(page) -> bool:
    if not _is_playwright(page):
        return bool(getattr(page, "quota", False))
    return first_visible(page, QUOTA, timeout_ms=200) is not None


def flash_downgrade(page) -> bool:
    if not _is_playwright(page):
        return bool(getattr(page, "flash", False))
    return first_visible(page, FLASH_BANNER, timeout_ms=200) is not None


def sign_in_visible(page) -> bool:
    if not _is_playwright(page):
        return bool(getattr(page, "sign_in", False))
    return first_visible(page, SIGN_IN, timeout_ms=500) is not None


def composer_visible(page) -> bool:
    if not _is_playwright(page):
        return bool(getattr(page, "composer", True))
    return first_visible(page, PROMPT, timeout_ms=1000) is not None


def composer_text(page) -> str:
    if not _is_playwright(page):
        return str(getattr(page, "composer_text", "") or "")
    loc = first_visible(page, PROMPT, timeout_ms=1000)
    if loc is None:
        return ""
    try:
        text = loc.inner_text() or ""
    except Exception:
        text = ""
    if text.strip():
        return text
    try:
        return loc.input_value() or ""
    except Exception:
        return text
