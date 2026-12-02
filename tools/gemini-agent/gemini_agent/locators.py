"""Versioned locator cascade. CSS tags are unverified until a headed PR0 probe comments them."""

from __future__ import annotations

import re
import time
from collections.abc import Callable, Sequence

from gemini_agent.identity import DEFAULT_GEM_NAME, DEFAULT_SKILL_SLUG, skill_slug

GEM_NAME = DEFAULT_GEM_NAME
SKILL_SLUG = DEFAULT_SKILL_SLUG


class LocatorError(Exception):
    def __init__(self, where: str, tried: list[str]) -> None:
        self.where = where
        self.tried = tried
        super().__init__(f"locator miss at {where}: tried {tried}")


def _is_playwright(page: object) -> bool:
    return hasattr(page, "get_by_role")


def RESPONSE_last(page):
    """first_present(RESPONSE).last, or an empty locator."""
    if not _is_playwright(page):
        return getattr(page, "response_last", page)
    loc = first_present(page, RESPONSE)
    if loc is None:
        return page.locator("gemini-agent-no-response")
    return loc.last


# --- cascades (ARIA/role first, CSS last) ---

SIDEBAR_OPEN = [
    lambda p: p.get_by_role("button", name=re.compile(r"open sidebar", re.I)),
    lambda p: p.get_by_label(re.compile(r"open sidebar|main menu|^menu$", re.I)),
]
MORE = [
    # PR0: flyout opens on hover of this sidebar item. Click can close it.
    lambda p: p.locator('[data-test-id="overflow-side-nav-entry-button"] button'),
    lambda p: p.locator('[data-test-id="overflow-side-nav-entry-button"]'),
    lambda p: p.get_by_title("More"),
    lambda p: p.get_by_role("button", name=re.compile(r"^more$", re.I)),
    lambda p: p.get_by_label(re.compile(r"^more$", re.I)),
]
GEMS_ENTRY = [
    # PR0 2026-11-23: More flyout is Videos + Gems. Prefer visible text once hovered.
    lambda p: p.get_by_text("Gems", exact=True),
    lambda p: p.get_by_role("menuitem", name=re.compile(r"^gems$", re.I)),
    lambda p: p.get_by_role("menu").get_by_text("Gems", exact=True),
    lambda p: p.locator('[role="menu"]').get_by_text("Gems", exact=True),
    lambda p: p.get_by_role("button", name=re.compile(r"^gems$", re.I)),
    lambda p: p.get_by_role("link", name=re.compile(r"^gems$", re.I)),
]
NAMED = [
    lambda p: p.get_by_role("link", name=GEM_NAME),
    lambda p: p.get_by_role("button", name=GEM_NAME),
    lambda p: p.get_by_role("heading", name=GEM_NAME),
    lambda p: p.get_by_text(GEM_NAME, exact=True),
    lambda p: p.get_by_text(re.compile(r"Principal Software Architect.{0,8}Interview Mentor", re.I)),
]
PROMPT = [
    # PR0 2026-11-23: role=textbox aria-label="Enter a prompt for Gemini"
    # data-placeholder="Ask Gemini"; empty editor often contains literal <p>/@</p>
    lambda p: p.get_by_role("textbox", name=re.compile(r"enter a prompt|ask gemini", re.I)),
    lambda p: p.get_by_label(re.compile(r"enter a prompt|ask gemini", re.I)),
    lambda p: p.get_by_placeholder(re.compile(r"ask gemini", re.I)),
    lambda p: p.locator("div.ql-editor[contenteditable='true']"),
    lambda p: p.locator("rich-textarea"),
    # 24 Nov 2026 dump s2-q011-ui: centered landing is a native textarea.
    lambda p: p.locator("textarea[placeholder='Ask Gemini']"),
    lambda p: p.locator(".initial-input-area textarea"),
]
SEND = [
    lambda p: p.get_by_role("button", name=re.compile(r"^send( message)?$", re.I)),
    lambda p: p.get_by_label(re.compile(r"^send( message)?$", re.I)),
    lambda p: p.get_by_role("button", name=re.compile(r"^submit$", re.I)),
    # PR0 2026-11-23
    lambda p: p.locator('[data-test-id="send-button-container"] button'),
    lambda p: p.locator('[data-test-id="send-button-container"]'),
    # 24 Nov 2026 landing: mat-icon.send-icon (arrow_upward), shown after text.
    lambda p: p.locator(".initial-input-area .send-icon"),
    lambda p: p.locator("mat-icon.send-icon"),
]
STOP = [
    # 24 Nov 2026 dump s2-q011-ui: send slot becomes a square Stop.
    # aria-label="Stop response"; gem-icon-button.send-button.stop;
    # mat-icon data-mat-icon-name="stop".
    lambda p: p.get_by_role("button", name=re.compile(r"^stop( generating| response)?$", re.I)),
    lambda p: p.get_by_label(re.compile(r"^stop( generating| response)?$", re.I)),
    lambda p: p.locator('button[aria-label="Stop response"]'),
    lambda p: p.locator('button[aria-label="Stop"]'),
    lambda p: p.locator(".send-button.stop"),
    lambda p: p.locator("gem-icon-button.stop"),
    lambda p: p.locator('[data-test-id="stop-button"]'),
    lambda p: p.locator('.send-button mat-icon[data-mat-icon-name="stop"]'),
]
# Unverified until PR0. Empty-transcript assert and wait.response_text use these.
RESPONSE = [
    lambda p: p.locator("model-response"),
    lambda p: p.locator("message-content"),
    lambda p: p.locator("[data-message-author='model']"),
]
USER_BUBBLE = [
    lambda p: p.locator("user-query"),
    lambda p: p.locator("[data-message-author='user']"),
    lambda p: p.get_by_role("article", name=re.compile(r"you said|your query", re.I)),
]
# Scope Copy to the last *turn*, not an in-snippet Copy on a ```csharp block.
COPY = [
    lambda p: RESPONSE_last(p).get_by_role("button", name=re.compile(r"^copy$", re.I)),
    lambda p: RESPONSE_last(p).locator('button[aria-label="Copy"]'),
]
NEW_CHAT = [
    lambda p: p.get_by_role("button", name=re.compile(r"new chat", re.I)),
    lambda p: p.get_by_role("link", name=re.compile(r"new chat", re.I)),
    lambda p: p.get_by_label(re.compile(r"^new chat$", re.I)),
    lambda p: p.get_by_title(re.compile(r"new chat", re.I)),
    # PR0 2026-11-23: <a aria-label="New chat"> and gem-nav-list-item
    lambda p: p.locator('[aria-label="New chat"]'),
    lambda p: p.locator('[data-test-id="new-chat-button"]'),
    lambda p: p.locator('[data-test-id="side-nav-sparkle-button"]'),
]


def _skill_chip_makers():
    """Live 24 Nov 2026: after @ pick, composer is <p><strong>@slug</strong></p>,
    not a button / .inline-chip-label with the display name.
    """
    return [
        lambda p: p.locator("div.ql-editor").get_by_text("@" + SKILL_SLUG, exact=True),
        lambda p: p.locator("rich-textarea").get_by_text("@" + SKILL_SLUG, exact=True),
        lambda p: p.locator("div.ql-editor strong").filter(has_text=SKILL_SLUG),
        lambda p: p.get_by_text("@" + SKILL_SLUG, exact=True),
        lambda p: p.locator("div.ql-editor").get_by_text(SKILL_SLUG),
        lambda p: p.locator("rich-textarea").get_by_text(SKILL_SLUG),
        lambda p: p.locator(".inline-chip-label").filter(has_text=SKILL_SLUG),
        lambda p: p.locator(".inline-chip-label").filter(has_text=GEM_NAME),
        lambda p: p.get_by_role("button", name=GEM_NAME),
        lambda p: p.get_by_role("button", name=SKILL_SLUG),
        lambda p: p.locator("rich-textarea").get_by_text(GEM_NAME, exact=True),
        lambda p: p.get_by_text(GEM_NAME, exact=True),
        lambda p: p.get_by_text(SKILL_SLUG, exact=True),
    ]


SKILL_CHIP = _skill_chip_makers()
# / or @ autocomplete. Live picker is at-mentions-menu-v2 (not listbox).
# NAMED (link/button/heading) is the Gems *card*, not the picker.
# Match display name and slug: the Skills editor Name is the slug.
SKILL_OPTION = [
    lambda p: p.get_by_role("option", name=GEM_NAME, exact=True),
    lambda p: p.get_by_role("listbox").get_by_role("option", name=GEM_NAME, exact=True),
    lambda p: p.get_by_role("menuitem", name=GEM_NAME, exact=True),
    lambda p: p.locator("at-mentions-menu-v2").get_by_text(GEM_NAME, exact=True),
    lambda p: p.get_by_role("menu").get_by_text(GEM_NAME, exact=True),
    lambda p: p.get_by_role("option", name=SKILL_SLUG, exact=True),
    lambda p: p.get_by_role("listbox").get_by_role("option", name=SKILL_SLUG, exact=True),
    lambda p: p.get_by_role("menuitem", name=SKILL_SLUG, exact=True),
    lambda p: p.locator("at-mentions-menu-v2").get_by_text(SKILL_SLUG, exact=True),
    lambda p: p.get_by_role("menu").get_by_text(SKILL_SLUG, exact=True),
    lambda p: p.locator("at-mentions-menu-v2").get_by_text(
        re.compile(re.escape(GEM_NAME), re.I)
    ),
    lambda p: p.locator("at-mentions-menu-v2").get_by_text(
        re.compile(re.escape(SKILL_SLUG), re.I)
    ),
    lambda p: p.get_by_role("option", name=re.compile(re.escape(GEM_NAME), re.I)),
    lambda p: p.get_by_role("option", name=re.compile(re.escape(SKILL_SLUG), re.I)),
]
PLUS_MENU = [
    # PR0 2026-11-23: composer + button
    lambda p: p.get_by_label(re.compile(r"upload and tools", re.I)),
    lambda p: p.get_by_role("button", name=re.compile(r"upload and tools", re.I)),
    # 24 Nov 2026 landing: mat-icon.upload-icon with text "plus"
    lambda p: p.locator(".initial-input-area .upload-icon"),
    lambda p: p.locator("mat-icon.upload-icon"),
]
# Plus-menu submenu after Gems → Skills. Clicking Customise → Skills opens
# the editor (/gems/edit), which is not a chat — do not use that as invoke.
SKILLS_SUBMENU = [
    lambda p: p.get_by_role("menuitem", name=re.compile(r"^skills?$", re.I)),
    lambda p: p.get_by_role("button", name=re.compile(r"^skills?$", re.I)),
]
# Generating-turn only. NEVER page-wide get_by_text(/thinking/i) — answer bodies use that word.
THINKING = [
    lambda p: p.get_by_role("button", name=re.compile(r"stop thinking", re.I)),
    lambda p: p.get_by_role("status", name=re.compile(r"thinking", re.I)),
    lambda p: RESPONSE_last(p).locator("[aria-busy='true']"),
    # Unverified thought/tool panel; PR0 keeps or deletes. Still scoped, not page text.
    lambda p: RESPONSE_last(p).locator("[data-thought], [data-thought-panel]"),
    # 24 Nov 2026 dump s2-q011-ui: three dots while Stop is up, no model-response yet.
    lambda p: p.locator("thinking-dots-animation"),
    lambda p: p.locator("pending-response"),
    lambda p: p.locator("pending-request"),
]

FLASH_BANNER = [
    lambda p: p.get_by_text(re.compile(r"switched to flash", re.I)),
]
UNUSUAL = [
    lambda p: p.get_by_text(re.compile(r"unusual traffic|are you a robot|not a robot", re.I)),
]
RATE_LIMIT = [
    lambda p: p.get_by_text(re.compile(r"try again later|too many requests", re.I)),
]
QUOTA = [
    lambda p: p.get_by_text(re.compile(r"you.?ve reached your (limit|quota)|come back later", re.I)),
]
SIGN_IN = [
    lambda p: p.get_by_role("button", name=re.compile(r"sign in", re.I)),
    lambda p: p.get_by_role("link", name=re.compile(r"sign in", re.I)),
]


def first_present(page, locators: Sequence[Callable]):
    for make in locators:
        try:
            loc = make(page)
            if loc.count() > 0:
                return loc
        except Exception:
            continue
    return None


def first_visible(page, locators: Sequence[Callable], timeout_ms: int = 5000):
    if not _is_playwright(page):
        if locators is STOP:
            return page if getattr(page, "stop", False) else None
        return None
    for make in locators:
        try:
            loc = make(page)
            if loc.first.is_visible(timeout=timeout_ms):
                return loc.first
        except Exception:
            continue
    return None


def click_first_visible(page, locators: Sequence[Callable], where: str, timeout_ms: int = 5000):
    loc = first_visible(page, locators, timeout_ms=timeout_ms)
    if loc is None:
        raise LocatorError(where, [where])
    loc.click()
    return loc


def wait_first_visible(page, locators: Sequence[Callable], timeout_s: float = 20.0):
    """Poll with short slices so SPA navigation throws do not fail the whole wait.

    Gemini's /gems/view paints the migration banner immediately; named cards
    arrive later. A single Playwright is_visible(timeout=8s) aborts on that
    navigation, which is why Q001 failed in ~2s on an empty gallery.
    """
    if not _is_playwright(page):
        return first_visible(page, locators, timeout_ms=0)
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        loc = first_visible(page, locators, timeout_ms=400)
        if loc is not None:
            return loc
        time.sleep(0.3)
    return None


def click_when_visible(page, locators: Sequence[Callable], where: str, timeout_s: float = 20.0):
    loc = wait_first_visible(page, locators, timeout_s=timeout_s)
    if loc is None:
        raise LocatorError(where, [where])
    loc.click()
    return loc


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
    """True while the Stop square / Stop response button is showing."""
    if not _is_playwright(page):
        return bool(getattr(page, "stop", False))
    for make in STOP:
        try:
            loc = make(page)
            if loc.count() > 0 and loc.first.is_visible(timeout=200):
                return True
        except Exception:
            continue
    return False


def response_text(page) -> str:
    if not _is_playwright(page):
        return str(getattr(page, "text", "") or "")
    loc = RESPONSE_last(page)
    try:
        if loc.count() == 0:
            return ""
        return loc.inner_text() or ""
    except Exception:
        return ""


def copy_button_on_last_response(page) -> bool:
    if not _is_playwright(page):
        return bool(getattr(page, "copy", False))
    for make in COPY:
        try:
            loc = make(page)
            if loc.count() > 0 and loc.first.is_visible(timeout=200):
                return True
        except Exception:
            continue
    return False


def click_copy_last_response(page) -> None:
    """Turn Copy is the last Copy in the last model turn; earlier ones are in-snippet."""
    if not _is_playwright(page):
        return
    for make in COPY:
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


def count_present(page, locators: Sequence[Callable]) -> int:
    if not _is_playwright(page):
        if locators is USER_BUBBLE:
            return int(getattr(page, "user_count", 0))
        if locators is RESPONSE:
            return int(getattr(page, "response_count", 0))
        return 0
    loc = first_present(page, locators)
    if loc is None:
        return 0
    try:
        return loc.count()
    except Exception:
        return 0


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
        return loc.inner_text() or ""
    except Exception:
        return ""


def skill_mention_in_text(text: str) -> bool:
    """True when the composer holds the @slug mention (new Skills UI) or the display name."""
    t = (text or "").lower()
    if not t.strip():
        return False
    slug = (SKILL_SLUG or "").lower()
    name = (GEM_NAME or "").lower()
    if slug and ("@" + slug in t or slug in t):
        return True
    if name and name in t:
        return True
    return False


def mention_separated_from_prompt(text: str, *, number: int | None = None) -> bool:
    """True when @slug and the envelope are not on the same line.

    Gluing the prompt to the mention makes Gemini ignore the skill.
    """
    t = (text or "").replace("\r\n", "\n")
    if not t.strip():
        return True
    slug = (SKILL_SLUG or "").lower()
    low = t.lower()
    mention = f"@{slug}" if slug else ""
    idx = low.find(mention) if mention else -1
    mention_len = len(mention)
    if idx < 0 and slug:
        idx = low.find(slug)
        mention_len = len(slug)
    if idx < 0:
        return True
    rest = t[idx + mention_len :].lstrip(" \t")
    if not rest:
        return True
    return rest.startswith("\n")


def set_gem_name(name: str) -> None:
    """--gem-name override. Mutates cascade closures' captured GEM_NAME / SKILL_SLUG."""
    global GEM_NAME, SKILL_SLUG
    GEM_NAME = name
    SKILL_SLUG = skill_slug(name)
    NAMED.clear()
    NAMED.extend(
        [
            lambda p: p.get_by_role("link", name=GEM_NAME),
            lambda p: p.get_by_role("button", name=GEM_NAME),
            lambda p: p.get_by_role("heading", name=GEM_NAME),
            lambda p: p.get_by_text(GEM_NAME, exact=True),
            lambda p: p.get_by_text(re.compile(re.escape(GEM_NAME), re.I)),
        ]
    )
    SKILL_CHIP.clear()
    SKILL_CHIP.extend(_skill_chip_makers())
    SKILL_OPTION.clear()
    SKILL_OPTION.extend(
        [
            lambda p: p.get_by_role("option", name=GEM_NAME, exact=True),
            lambda p: p.get_by_role("listbox").get_by_role("option", name=GEM_NAME, exact=True),
            lambda p: p.get_by_role("menuitem", name=GEM_NAME, exact=True),
            lambda p: p.locator("at-mentions-menu-v2").get_by_text(GEM_NAME, exact=True),
            lambda p: p.get_by_role("menu").get_by_text(GEM_NAME, exact=True),
            lambda p: p.get_by_role("option", name=SKILL_SLUG, exact=True),
            lambda p: p.get_by_role("listbox").get_by_role("option", name=SKILL_SLUG, exact=True),
            lambda p: p.get_by_role("menuitem", name=SKILL_SLUG, exact=True),
            lambda p: p.locator("at-mentions-menu-v2").get_by_text(SKILL_SLUG, exact=True),
            lambda p: p.get_by_role("menu").get_by_text(SKILL_SLUG, exact=True),
            lambda p: p.locator("at-mentions-menu-v2").get_by_text(
                re.compile(re.escape(GEM_NAME), re.I)
            ),
            lambda p: p.locator("at-mentions-menu-v2").get_by_text(
                re.compile(re.escape(SKILL_SLUG), re.I)
            ),
            lambda p: p.get_by_role("option", name=re.compile(re.escape(GEM_NAME), re.I)),
            lambda p: p.get_by_role("option", name=re.compile(re.escape(SKILL_SLUG), re.I)),
        ]
    )
