"""ChatGPT web UI session: New chat, paste envelope, wait, extract.

Default fill path (24 Nov 2026). Mentor voice travels in the envelope
(Docs/MENTOR-SKILL.md). No Custom GPT, no @-mention. Gemini remains
--provider gemini.
"""

from __future__ import annotations

import re
import sys
import time

from gemini_agent import chatgpt_locators as ui
from gemini_agent import extract, identity, paths, wait
from gemini_agent.browser import (
    CHATGPT_APP,
    DEFAULT_CDP_URL,
    NotSignedIn,
    assert_signed_in,
    connect_existing,
    disconnect,
    dump,
    login_flow,
)
from gemini_agent.gemini_session import ModelDowngrade, QuotaError
from gemini_agent.identity import DEFAULT_GEM_NAME, DEFAULT_KIND, DEFAULT_PROVIDER
from gemini_agent.locators import LocatorError
from gemini_agent.wait import RateLimitError, UnusualTraffic


def is_chatgpt_landing_url(url: str) -> bool:
    """True for chatgpt.com / with no conversation or GPT path."""
    u = (url or "").split("?", 1)[0].rstrip("/")
    if "chatgpt.com" not in u and "chat.openai.com" not in u:
        return False
    if "/c/" in u or "/g/" in u or "/gpts" in u or "/auth/" in u:
        return False
    return True


def is_chatgpt_conversation_url(url: str) -> bool:
    """True for /c/<id>. Never persist these."""
    return "/c/" in (url or "")


def is_gizmo_url(url: str) -> bool:
    """Custom GPT / GPTs store. Not a vanilla chat."""
    u = url or ""
    return "/g/" in u or "/gpts" in u


class ChatGPTSession:
    def __init__(
        self,
        *,
        browser: str = "chrome",
        headless: bool = False,
        account: str = "auto",
        surface: str = "auto",
        gem_name: str = DEFAULT_GEM_NAME,
        gem_url: str | None = None,
        timeout_s: float = 180.0,
        wrap_whole_doc: bool = False,
        probe: bool = False,
        cdp_url: str = DEFAULT_CDP_URL,
        restart_chrome: bool = False,
        log=None,
    ) -> None:
        self.browser_name = browser
        self.headless = headless
        self.account = account
        self.surface = surface
        self.gem_name = gem_name
        self.gem_url = gem_url
        self.timeout_s = timeout_s
        self.wrap_whole_doc = wrap_whole_doc
        self.probe = probe
        self.cdp_url = cdp_url
        self.restart_chrome = restart_chrome
        self.log = log
        self.pw = None
        self.browser = None
        self.context = None
        self.page = None
        self.kind = DEFAULT_KIND
        self.invoke_char = ""
        self.provider = DEFAULT_PROVIDER
        self.identity_data: dict = {}
        self._unusual_count = 0
        self._last_extracted = ""
        self._baseline_text = ""

    def _emit(self, event: str, **fields) -> None:
        if self.log:
            self.log.write(event, **fields)

    def start(self) -> None:
        saved = identity.load_identity(paths.identity_path())
        if self.surface in ("skills", "gems"):
            self._emit(
                "SURFACE_IGNORED",
                surface=self.surface,
                provider="chatgpt",
            )
        if self.gem_url:
            self._emit("GEM_URL_IGNORED_FOR_CHATGPT")
        self.kind = DEFAULT_KIND
        self.invoke_char = ""
        self.provider = DEFAULT_PROVIDER
        self.pw, self.browser, self.context, self.page = connect_existing(
            self.cdp_url,
            restart_chrome=self.restart_chrome,
        )
        page = self.page
        page.goto(CHATGPT_APP, wait_until="domcontentloaded")
        self._leave_gizmo()
        assert_signed_in(page, ui=ui)
        self.identity_data = {
            "provider": "chatgpt",
            "account": "personal",
            "kind": self.kind,
            "name": self.gem_name,
            "invoke": "",
            "model": (saved or {}).get("model", "") if (saved or {}).get("provider") == "chatgpt" else "",
            "thinking": (saved or {}).get("thinking", ""),
            "copy_yields": (saved or {}).get("copy_yields", "unknown"),
        }
        saved_provider = (saved or {}).get("provider")
        saved_kind = (saved or {}).get("kind")
        if saved_provider in (None, "gemini") or saved_kind in ("skill", "gem"):
            self._emit(
                "STALE_GEMINI_IDENTITY",
                saved_provider=saved_provider or "missing",
                saved_kind=saved_kind or "missing",
                using="chatgpt",
            )
        self._require_composer(timeout_s=15.0)
        self._emit("PROMPT_READY", provider="chatgpt")
        if self.probe or saved is None or saved_provider != "chatgpt":
            identity.save_identity(paths.identity_path(), self.identity_data)

    def close(self) -> None:
        disconnect(self.pw, self.page)
        self.page = None
        self.pw = None
        self.browser = None
        self.context = None

    def login_only(self) -> None:
        self.pw, self.browser, self.context, self.page = connect_existing(
            self.cdp_url,
            restart_chrome=self.restart_chrome,
            offer_restart=not self.restart_chrome,
        )
        login_flow(self.page, provider="chatgpt")
        identity.save_identity(
            paths.identity_path(),
            {
                "provider": "chatgpt",
                "account": "personal",
                "kind": DEFAULT_KIND,
                "name": self.gem_name,
                "invoke": "",
                "model": "",
                "thinking": "",
                "copy_yields": "unknown",
            },
        )

    def new_chat_and_invoke(self) -> None:
        self._leave_gizmo()
        self._ensure_fresh_chat()
        self._emit("PROMPT_READY", provider="chatgpt")

    def _page_url(self) -> str:
        try:
            return getattr(self.page, "url", "") or ""
        except Exception:
            return ""

    def _leave_gizmo(self) -> None:
        """Custom GPT / GPTs pages are not vanilla chat. Return to chatgpt.com."""
        if not is_gizmo_url(self._page_url()):
            return
        self._emit("LEFT_GIZMO", url_kind="gizmo")
        self.page.goto(CHATGPT_APP, wait_until="domcontentloaded")

    def _transcript_empty(self) -> bool:
        # Empty New-chat home still has the previous thread in a hidden
        # app-shell page (dump transcript-not-empty 24 Nov 2026).
        if ui.on_home_landing(self.page):
            return True
        user_n = ui.count_present(self.page, ui.USER_BUBBLE)
        resp_n = ui.count_present(self.page, ui.RESPONSE)
        return user_n == 0 and resp_n == 0

    def _open_sidebar(self) -> None:
        try:
            ui.click_first_visible(
                self.page, ui.SIDEBAR_OPEN, "SIDEBAR", timeout_ms=1500
            )
        except LocatorError:
            pass

    def _ensure_fresh_chat(self) -> None:
        """Start a blank ChatGPT thread.

        chatgpt.com/ with an empty composer is already a new chat.
        After a finished turn the URL is /c/<id> — click New chat, or
        fall back to chatgpt.com/ (never persist the conversation id).
        New chat can leave the previous thread in a hidden app-shell
        page; locators are scoped to the active page, and a stale
        transcript after the click falls back to chatgpt.com/.
        """
        page = self.page
        if self._transcript_empty() and ui.composer_visible(page):
            self._emit("NEW_CHAT_SKIPPED", reason="empty-landing")
            return
        self._open_sidebar()
        new_chat = ui.wait_first_visible(page, ui.NEW_CHAT, timeout_s=8.0)
        if new_chat is not None:
            new_chat.click()
            page.wait_for_timeout(800)
            self._leave_gizmo()
            self._require_composer(timeout_s=15.0)
            deadline = time.monotonic() + 5.0
            while time.monotonic() < deadline:
                if self._transcript_empty():
                    return
                time.sleep(0.3)
            self._emit("NEW_CHAT_STALE_TRANSCRIPT")
        elif self._transcript_empty() and ui.composer_visible(page):
            self._emit("NEW_CHAT_SKIPPED", reason="no-button-empty-transcript")
            return
        self._emit("NEW_CHAT_FALLBACK_APP")
        page.goto(CHATGPT_APP, wait_until="domcontentloaded")
        self._leave_gizmo()
        self._require_composer(timeout_s=15.0)
        self._assert_empty_transcript()

    def _require_composer(self, timeout_s: float = 15.0):
        loc = ui.wait_first_visible(self.page, ui.PROMPT, timeout_s=timeout_s)
        if loc is None:
            dump(self.page, "composer-missing")
            raise LocatorError("PROMPT", ["PROMPT"])
        return loc

    def _assert_empty_transcript(self, timeout_s: float = 8.0) -> None:
        page = self.page
        deadline = time.monotonic() + timeout_s
        while time.monotonic() < deadline:
            if self._transcript_empty():
                return
            time.sleep(0.3)
        user_n = ui.count_present(page, ui.USER_BUBBLE)
        resp_n = ui.count_present(page, ui.RESPONSE)
        if user_n or resp_n:
            dump(page, "transcript-not-empty")
            raise LocatorError("empty-transcript", [f"user={user_n}", f"response={resp_n}"])

    def send_prompt(self, text: str, *, number: int | None = None, title: str | None = None) -> None:
        page = self.page
        payload_fn = getattr(ui, "wait_payload", None)
        if callable(payload_fn):
            try:
                self._baseline_text = payload_fn(page) or ""
            except Exception:
                self._baseline_text = ui.response_text(page)
        else:
            self._baseline_text = ui.response_text(page)
        ui.click_when_visible(page, ui.PROMPT, "PROMPT", timeout_s=10.0)
        page.keyboard.press("Control+A")
        page.keyboard.press("Backspace")
        page.wait_for_timeout(150)
        page.keyboard.insert_text(text)
        typed = ui.composer_text(page)
        if typed.strip() and number is not None:
            marker = f"Question {number}:"
            others = {
                int(n) for n in re.findall(r"Question\s+(\d+):", typed) if int(n) != number
            }
            if marker not in typed or others:
                dump(page, "wrong-question-in-composer")
                raise LocatorError(
                    "PROMPT",
                    [f"wanted {marker}", f"other={sorted(others)}"],
                )
            if title and title not in typed:
                dump(page, "wrong-question-in-composer")
                raise LocatorError("PROMPT", [f"composer missing title {title!r}"])
        # Empty composer shows Voice, not Send. Prefer Send; Enter also submits.
        try:
            ui.click_when_visible(page, ui.SEND, "SEND", timeout_s=5.0)
        except LocatorError:
            page.keyboard.press("Enter")
            self._emit("SEND_ENTER_FALLBACK")
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            if ui.count_present(page, ui.USER_BUBBLE) > 0:
                return
            page.wait_for_timeout(200)
        try:
            ui.click_when_visible(page, ui.SEND, "SEND-RETRY", timeout_s=3.0)
        except LocatorError:
            page.keyboard.press("Enter")
            self._emit("SEND_ENTER_FALLBACK", retry=True)

    def wait_response(self) -> str:
        page = self.page
        try:
            return wait.wait_until_complete(
                page,
                wait.RealClock(),
                timeout_s=self.timeout_s,
                baseline_text=self._baseline_text,
                ui=ui,
            )
        except UnusualTraffic:
            self._unusual_count += 1
            if self.headless or self._unusual_count >= 2:
                dump(page, "unusual-traffic")
                raise
            print("NEED_OPERATOR: unusual traffic. Complete it in the browser.", file=sys.stderr)
            self._emit("NEED_OPERATOR", kind="unusual-traffic")
            t0 = time.monotonic()
            while time.monotonic() - t0 < 600:
                if not ui.unusual_traffic(page):
                    return wait.wait_until_complete(
                        page,
                        wait.RealClock(),
                        timeout_s=self.timeout_s,
                        baseline_text=self._baseline_text,
                        ui=ui,
                    )
                time.sleep(2)
            raise
        except RateLimitError:
            dump(page, "rate-limit")
            raise

    def _usable_extract(self, raw: str, previous: str) -> bool:
        if extract.looks_like_envelope(raw):
            return False
        if raw.strip() == (previous or "").strip():
            return False
        return extract.looks_like_markdown(raw) and (
            "```" in raw or "### Q:" in raw
        )

    def extract_markdown(self) -> tuple[str, str]:
        """Return (raw_text, extract_method). Reject a leftover previous answer."""
        page = self.page
        previous = self._last_extracted
        kind = ui.response_kind(page)
        self._emit("RESPONSE_KIND", kind=kind or "unknown")
        raw = ""
        method = "clipboard"
        try:
            raw = extract.from_clipboard(
                page,
                previous=previous,
                click_copy=ui.click_copy_last_response,
            )
        except Exception:
            raw = ""
        if self._usable_extract(raw, previous):
            self._last_extracted = raw
            return raw, method
        method = "writing_block"
        try:
            raw = ui.markdown_copy_text(page)
        except Exception:
            raw = raw or ""
        if self._usable_extract(raw, previous):
            self._last_extracted = raw
            return raw, method
        method = "html"
        try:
            html = ui.RESPONSE_last(page).inner_html()
            raw = extract.from_html(html)
        except Exception:
            html = ""
            raw = raw or ""
        if self._usable_extract(raw, previous):
            self._last_extracted = raw
            return raw, method
        method = "dom_text"
        try:
            raw = ui.response_text(page)
        except Exception:
            pass
        self._last_extracted = raw
        return raw, method

    def check_post_send_failures(self) -> None:
        page = self.page
        if ui.quota_hit(page):
            raise QuotaError("daily cap")
        if ui.flash_downgrade(page):
            dump(page, "model-downgrade")
            raise ModelDowngrade("switched model")
