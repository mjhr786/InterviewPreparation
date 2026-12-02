"""Account branch, New chat, skill/Gem invoke, paste, send, wait, extract."""

from __future__ import annotations

import re
import sys
import time
from pathlib import Path

from gemini_agent import extract, identity, locators, paths, wait
from gemini_agent.browser import (
    DEFAULT_CDP_URL,
    GEMINI_APP,
    GEMINI_ORIGIN,
    GEMS_VIEW,
    NotSignedIn,
    assert_signed_in,
    connect_existing,
    disconnect,
    dump,
    login_flow,
)
from gemini_agent.identity import (
    DEFAULT_GEM_NAME,
    DEFAULT_INVOKE_CHAR,
    DEFAULT_KIND,
    sanitize_gem_url,
    skill_slug,
)
from gemini_agent.locators import LocatorError
from gemini_agent.wait import GenerationTimeout, RateLimitError, UnusualTraffic


class QuotaError(Exception):
    pass


class SkillChipError(Exception):
    pass


class ModelDowngrade(Exception):
    pass


def is_gem_landing_url(url: str) -> bool:
    """True for /gem/<id> (Ask Gemini). False for gallery or Skills editor."""
    u = url or ""
    return "/gem/" in u and "/gems/" not in u


def is_gems_gallery_url(url: str) -> bool:
    """True for /gems/view only. /gems/edit is the Skills editor, not a gallery."""
    return "/gems/view" in (url or "")


def is_gems_edit_url(url: str) -> bool:
    """True for /gems/edit/<id> — the Skills editor (Name/Description/Instructions).

    24 Nov 2026: clicking a gallery card on a personal account opens this page.
    It is not a chat. Do not paste questions here.
    """
    return "/gems/edit" in (url or "")


def gem_id_from_url(url: str) -> str | None:
    """Definition id from /gem/<id> or /u/N/gem/<id>. Not /gems/view."""
    u = url or ""
    if "/gems/" in u:
        return None
    m = re.search(r"/gem/([A-Za-z0-9]+)", u)
    return m.group(1) if m else None


class GeminiSession:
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
        self.identity_data: dict = {}
        self._unusual_count = 0
        self._gem_ready = False
        self._gem_id: str | None = gem_id_from_url(gem_url or "")
        self._last_extracted = ""
        self._baseline_text = ""
        locators.set_gem_name(gem_name)

    def _emit(self, event: str, **fields) -> None:
        if self.log:
            self.log.write(event, **fields)

    def start(self) -> None:
        saved = identity.load_identity(paths.identity_path())
        kind, invoke, override = self._resolve_surface(saved)
        self.kind = kind
        self.invoke_char = invoke
        if override:
            self._emit("IDENTITY_OVERRIDE", kind=kind, account=self.account, surface=self.surface)
        self.pw, self.browser, self.context, self.page = connect_existing(
            self.cdp_url,
            restart_chrome=self.restart_chrome,
        )
        page = self.page
        if self.kind == "gem" and self.gem_url:
            sanitized = sanitize_gem_url(self.gem_url)
            if sanitized is None:
                self._emit("URL_IS_CONVERSATION", url_kind="rejected")
                page.goto(GEMINI_APP, wait_until="domcontentloaded")
            else:
                page.goto(sanitized, wait_until="domcontentloaded")
        elif self.kind in ("skill", "prompt") and self.gem_url:
            self._emit(
                "GEM_URL_IGNORED_FOR_SKILL" if self.kind == "skill" else "GEM_URL_IGNORED_FOR_PROMPT"
            )
            page.goto(GEMINI_APP, wait_until="domcontentloaded")
        else:
            page.goto(GEMINI_APP, wait_until="domcontentloaded")
        self._leave_skill_editor()
        assert_signed_in(page)
        self.identity_data = {
            "provider": "gemini",
            "account": "workspace" if self.account == "workspace" else "personal",
            "kind": self.kind,
            "name": self.gem_name,
            "invoke": self.invoke_char,
            "model": (saved or {}).get("model", ""),
            "thinking": (saved or {}).get("thinking", "skill-default"),
            "copy_yields": (saved or {}).get("copy_yields", "unknown"),
        }
        saved_kind = (saved or {}).get("kind")
        if saved_kind in ("skill", "gem") and self.kind == "prompt":
            self._emit("STALE_SKILL_IDENTITY", saved_kind=saved_kind, using="prompt")
        if self.kind == "gem":
            # Workspace / --surface gems only. Do not start Q1 on /gems/edit.
            self._invoke_gem(allow_skill_fallback=self.surface != "gems")
            self.identity_data["kind"] = self.kind
            time.sleep(0.8)
        else:
            locators.wait_first_visible(page, locators.PROMPT, timeout_s=15.0)
        if self.probe or saved is None or (saved or {}).get("kind") != self.kind:
            identity.save_identity(paths.identity_path(), self.identity_data)

    def close(self) -> None:
        disconnect(self.pw, self.page)
        self.page = None
        self.pw = None
        self.browser = None
        self.context = None

    def _resolve_surface(self, saved: dict | None) -> tuple[str, str, bool]:
        """Return (kind, invoke_char, cli_override).

        24 Nov 2026: @-invoke of the named skill is flaky (picker, chip glue,
        silent no-response). Default = vanilla Ask Gemini with Docs/MENTOR-SKILL.md
        inlined in the envelope (kind=prompt). Saved kind=skill|gem is stale on
        auto/personal. --surface skills still walks @. Workspace / --surface gems
        still uses the Gem walk.
        """
        invoke = (saved or {}).get("invoke") or DEFAULT_INVOKE_CHAR
        if self.surface == "skills":
            return "skill", self._skill_invoke_char(invoke), True
        if self.surface == "prompt":
            return "prompt", "", True
        if self.surface == "gems" or self.account == "workspace":
            return "gem", "/", True
        # auto / personal: inline mentor. Saved skill|gem is stale.
        return "prompt", "", self.account == "personal"

    @staticmethod
    def _skill_invoke_char(saved: str | None) -> str:
        """Skills load with @ (operator 24 Nov 2026). Saved '/' is the old default."""
        if saved == "@":
            return "@"
        return DEFAULT_INVOKE_CHAR

    def login_only(self) -> None:
        self.pw, self.browser, self.context, self.page = connect_existing(
            self.cdp_url,
            restart_chrome=self.restart_chrome,
            offer_restart=not self.restart_chrome,
        )
        login_flow(self.page, provider="gemini")
        identity.save_identity(
            paths.identity_path(),
            {
                "provider": "gemini",
                "account": "personal",
                "kind": DEFAULT_KIND,
                "name": self.gem_name,
                "invoke": "",
                "model": "",
                "thinking": "skill-default",
                "copy_yields": "unknown",
            },
        )

    def new_chat_and_invoke(self) -> None:
        if self.kind == "gem":
            self._new_chat_inside_gem()
            return
        self._leave_skill_editor()
        self._ensure_fresh_chat()
        if self.kind == "skill":
            self._invoke_skill(allow_gem_fallback=False)
            return
        self._emit("PROMPT_READY")

    def _transcript_empty(self) -> bool:
        user_n = locators.count_present(self.page, locators.USER_BUBBLE)
        resp_n = locators.count_present(self.page, locators.RESPONSE)
        return user_n == 0 and resp_n == 0

    def _open_sidebar(self) -> None:
        try:
            locators.click_first_visible(
                self.page, locators.SIDEBAR_OPEN, "SIDEBAR", timeout_ms=1500
            )
        except LocatorError:
            pass

    def _ensure_fresh_chat(self) -> None:
        """Start a blank Ask Gemini thread.

        24 Nov 2026 dump s2-q011-ui: /app is a centered landing
        (textarea placeholder Ask Gemini) with no sidebar and no New chat
        button. That landing already is a new chat — do not fail on NEW_CHAT.
        After a finished turn, prefer New chat; if the button is still
        missing, reload /app for a fresh landing.
        """
        page = self.page
        if self._transcript_empty() and locators.composer_visible(page):
            self._emit("NEW_CHAT_SKIPPED", reason="empty-landing")
            return
        self._open_sidebar()
        new_chat = locators.wait_first_visible(page, locators.NEW_CHAT, timeout_s=8.0)
        if new_chat is not None:
            new_chat.click()
            page.wait_for_timeout(800)
            self._leave_skill_editor()
            self._assert_empty_transcript()
            return
        if self._transcript_empty() and locators.composer_visible(page):
            self._emit("NEW_CHAT_SKIPPED", reason="no-button-empty-transcript")
            return
        self._emit("NEW_CHAT_FALLBACK_APP")
        page.goto(GEMINI_APP, wait_until="domcontentloaded")
        locators.wait_first_visible(page, locators.PROMPT, timeout_s=15.0)
        self._leave_skill_editor()
        self._assert_empty_transcript()

    def _leave_skill_editor(self) -> None:
        """ /gems/edit is the Skills editor, not a chat. Return to Ask Gemini."""
        if not (is_gems_edit_url(self._page_url()) or is_gems_gallery_url(self._page_url())):
            return
        self._emit("LEFT_SKILL_EDITOR", url=self._page_url())
        self.page.goto(GEMINI_APP, wait_until="domcontentloaded")

    def _on_named_gem(self) -> bool:
        if is_gems_edit_url(self._page_url()) or is_gems_gallery_url(self._page_url()):
            return False
        if not locators.composer_visible(self.page):
            return False
        return is_gem_landing_url(self._page_url())

    def _new_chat_inside_gem(self) -> None:
        """New chat on the Gem landing. Do not click the gallery card — that resumes the last chat."""
        page = self.page
        self._remember_gem_id()
        if not self._on_named_gem():
            self._open_gem_definition()
        try:
            locators.click_when_visible(page, locators.NEW_CHAT, "NEW_CHAT", timeout_s=8.0)
        except LocatorError:
            pass
        prompt = locators.wait_first_visible(page, locators.PROMPT, timeout_s=15.0)
        if prompt is not None:
            try:
                prompt.scroll_into_view_if_needed()
            except Exception:
                pass
        if not self._on_named_gem():
            self._open_gem_definition()
        try:
            self._assert_empty_transcript(timeout_s=8.0)
        except LocatorError:
            try:
                locators.click_when_visible(page, locators.NEW_CHAT, "NEW_CHAT", timeout_s=5.0)
            except LocatorError:
                pass
            if not self._on_named_gem():
                self._open_gem_definition()
            self._assert_empty_transcript(timeout_s=8.0)

    def _assert_empty_transcript(self, timeout_s: float = 8.0) -> None:
        page = self.page
        deadline = time.monotonic() + timeout_s
        while time.monotonic() < deadline:
            user_n = locators.count_present(page, locators.USER_BUBBLE)
            resp_n = locators.count_present(page, locators.RESPONSE)
            if user_n == 0 and resp_n == 0:
                return
            time.sleep(0.3)
        user_n = locators.count_present(page, locators.USER_BUBBLE)
        resp_n = locators.count_present(page, locators.RESPONSE)
        if user_n or resp_n:
            dump(page, "transcript-not-empty")
            raise LocatorError("empty-transcript", [f"user={user_n}", f"response={resp_n}"])

    def _remember_gem_id(self) -> None:
        gid = gem_id_from_url(self._page_url())
        if gid:
            self._gem_id = gid

    def _open_gem_definition(self) -> None:
        """Open /gem/<id> (new composer). Gallery card click resumes the last thread."""
        page = self.page
        self._remember_gem_id()
        gid = self._gem_id
        if gid:
            page.goto(f"{GEMINI_ORIGIN}/gem/{gid}", wait_until="domcontentloaded")
            if self._wait_gem_ready(timeout_s=20.0):
                self._mark_gem_ready()
                return
        self._invoke_gem(allow_skill_fallback=False)

    def _focus_composer(self) -> None:
        locators.click_when_visible(self.page, locators.PROMPT, "PROMPT", timeout_s=8.0)

    def _clear_composer_stub(self) -> None:
        """PR0: empty ql-editor often contains literal '/@' hint text."""
        page = self.page
        self._focus_composer()
        page.keyboard.press("Control+A")
        page.keyboard.press("Backspace")
        page.wait_for_timeout(150)

    def _wait_skill_option(self, timeout_s: float = 5.0):
        return locators.wait_first_visible(self.page, locators.SKILL_OPTION, timeout_s=timeout_s)

    def _skill_invoke_chars(self) -> list[str]:
        """Operator: Skills are loaded with @. Keep / as fallback."""
        chars: list[str] = ["@"]
        if self.invoke_char in ("/", "@") and self.invoke_char not in chars:
            chars.append(self.invoke_char)
        for extra in ("/",):
            if extra not in chars:
                chars.append(extra)
        return chars

    def _invoke_via_plus_menu(self):
        page = self.page
        try:
            locators.click_first_visible(page, locators.PLUS_MENU, "PLUS_MENU", timeout_ms=3000)
        except LocatorError:
            return None
        page.wait_for_timeout(600)
        option = self._wait_skill_option(timeout_s=2.5)
        if option is not None:
            return option
        submenu = locators.first_visible(page, locators.SKILLS_SUBMENU, timeout_ms=1500)
        if submenu is not None:
            try:
                submenu.click()
            except Exception:
                return None
            option = self._wait_skill_option(timeout_s=3.0)
        return option

    def _chip_visible(self) -> bool:
        # Dump skill-chip-missing: mention is <strong>@slug</strong> in the
        # composer, not a named button chip. Read the prompt first.
        if locators.skill_mention_in_text(locators.composer_text(self.page)):
            return True
        return locators.first_visible(self.page, locators.SKILL_CHIP, timeout_ms=400) is not None

    def _wait_skill_chip(self) -> bool:
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline:
            if self._chip_visible():
                return True
            time.sleep(0.3)
        return False

    def _named_gem_heading_visible(self) -> bool:
        page = self.page
        try:
            loc = page.get_by_role("heading", name=locators.GEM_NAME)
            return loc.count() > 0 and loc.first.is_visible(timeout=800)
        except Exception:
            return False

    def _page_url(self) -> str:
        try:
            return getattr(self.page, "url", "") or ""
        except Exception:
            return ""

    def _wait_url(self, pred, timeout_s: float) -> bool:
        deadline = time.monotonic() + timeout_s
        while time.monotonic() < deadline:
            try:
                if pred(self._page_url()):
                    return True
            except Exception:
                pass
            time.sleep(0.3)
        return False

    def _mark_gem_ready(self) -> None:
        self.kind = "gem"
        self._gem_ready = True
        self.identity_data["kind"] = "gem"
        self._remember_gem_id()
        self._emit("GEM_READY", url=self._page_url())

    def _wait_gem_ready(self, timeout_s: float) -> bool:
        """Named Gem landing: /gem/<id> plus Ask Gemini. /gems/edit is the editor."""
        page = self.page
        deadline = time.monotonic() + timeout_s
        while time.monotonic() < deadline:
            if is_gems_edit_url(self._page_url()) or is_gems_gallery_url(self._page_url()):
                time.sleep(0.3)
                continue
            prompt = locators.first_visible(page, locators.PROMPT, timeout_ms=400)
            if prompt is not None and is_gem_landing_url(self._page_url()):
                try:
                    prompt.scroll_into_view_if_needed()
                except Exception:
                    pass
                time.sleep(0.5)
                if locators.composer_visible(page):
                    return True
            time.sleep(0.3)
        return False

    def _open_gems_gallery(self) -> None:
        """More flyout is hover-opened. Clicking More often closes it. Fall back to /gems/view.

        The gallery shell (migration banner) paints immediately; named cards load
        later. Poll 400ms slices and reload once if the list is still empty.
        """
        page = self.page
        try:
            locators.click_first_visible(page, locators.SIDEBAR_OPEN, "SIDEBAR", timeout_ms=1500)
        except LocatorError:
            pass
        more = locators.first_visible(page, locators.MORE, timeout_ms=4000)
        gems = None
        if more is not None:
            try:
                more.hover(timeout=2000)
            except Exception:
                pass
            gems = locators.first_visible(page, locators.GEMS_ENTRY, timeout_ms=2000)
            if gems is None:
                try:
                    more.click()
                except Exception:
                    pass
                gems = locators.first_visible(page, locators.GEMS_ENTRY, timeout_ms=2000)
        if gems is not None:
            gems.click()
        if not self._wait_url(is_gems_gallery_url, 5.0):
            page.goto(GEMS_VIEW, wait_until="domcontentloaded")
        self._emit("GALLERY_OPEN", url=self._page_url())
        named = locators.wait_first_visible(page, locators.NAMED, timeout_s=15.0)
        if named is None:
            page.goto(GEMS_VIEW, wait_until="domcontentloaded")
            named = locators.wait_first_visible(page, locators.NAMED, timeout_s=25.0)
        if named is None:
            dump(page, "named-gem-missing")
            raise LocatorError("NAMED_GEM", ["gallery still loading after 40s"])

    def _invoke_gem(self, *, allow_skill_fallback: bool = True) -> None:
        page = self.page
        if is_gems_edit_url(self._page_url()):
            self._emit("GEMS_EDIT_NOT_CHAT", url=self._page_url())
            if allow_skill_fallback:
                self._leave_skill_editor()
                self.kind = "prompt"
                self._emit("PROMPT_READY")
                return
            dump(page, "gem-no-prompt")
            raise LocatorError("PROMPT", ["gems-edit-is-not-chat"])
        if self._on_named_gem():
            self._mark_gem_ready()
            return
        self._open_gems_gallery()
        locators.click_when_visible(page, locators.NAMED, "NAMED_GEM", timeout_s=10.0)
        if not self._wait_gem_ready(timeout_s=20.0):
            locators.click_when_visible(page, locators.NAMED, "NAMED_GEM", timeout_s=8.0)
            if not self._wait_gem_ready(timeout_s=15.0):
                if allow_skill_fallback:
                    self.kind = "prompt"
                    self._emit("PROMPT_READY")
                    return
                dump(page, "gem-no-prompt")
                raise LocatorError("PROMPT", ["gem-card-no-prompt"])
        self._mark_gem_ready()

    def _invoke_skill(self, *, allow_gem_fallback: bool = False) -> None:
        """New chat → @ (then /) → named skill chip. Do not open /gems/edit."""
        page = self.page
        self._leave_skill_editor()
        chars = self._skill_invoke_chars()

        slug = skill_slug(self.gem_name)
        filters: list[str] = []
        for part in ("", slug, self.gem_name, "Interview Mentor"):
            if part not in filters:
                filters.append(part)

        option = None
        used = None
        for invoke in chars:
            for filt in filters:
                self._clear_composer_stub()
                page.keyboard.type(invoke, delay=50)
                if filt:
                    page.keyboard.type(filt, delay=30)
                option = self._wait_skill_option(timeout_s=5.0)
                if option is not None:
                    used = invoke
                    break
                page.keyboard.press("Escape")
                page.wait_for_timeout(200)
            if option is not None:
                break

        if option is None:
            option = self._invoke_via_plus_menu()

        if option is None and allow_gem_fallback:
            dump(page, "skill-option-missing")
            self._emit("SKILL_FALLBACK_GEM")
            try:
                self._invoke_gem(allow_skill_fallback=False)
                return
            except LocatorError:
                pass

        if option is None:
            dump(page, "skill-option-missing")
            raise SkillChipError(
                "skill picker had no exact option. In the agent Chrome: "
                "Customise → Skills, activate "
                f'"{self.gem_name}" (slug {slug}). Do not open the skill editor '
                "as a chat — invoke it with @ in Ask Gemini."
            )
        option.click()
        if used:
            self.invoke_char = used
        if not self._wait_skill_chip():
            dump(page, "skill-chip-missing")
            raise SkillChipError("skill chip never appeared")
        self.kind = "skill"
        self.identity_data["invoke"] = self.invoke_char
        self.identity_data["kind"] = "skill"
        self._emit("SKILL_READY", invoke=self.invoke_char)

    def send_prompt(self, text: str, *, number: int | None = None, title: str | None = None) -> None:
        page = self.page
        self._baseline_text = locators.response_text(page)
        locators.click_when_visible(page, locators.PROMPT, "PROMPT", timeout_s=10.0)
        if self.kind == "skill" and not self._chip_visible():
            # First turn only: empty transcript means the chip was lost after invoke.
            if locators.count_present(page, locators.USER_BUBBLE) == 0:
                self._invoke_skill(allow_gem_fallback=False)
                locators.click_when_visible(page, locators.PROMPT, "PROMPT", timeout_s=8.0)
        keep_chip = self.kind == "skill"
        if keep_chip:
            # Control+A would delete the skill mention and send vanilla Gemini.
            # Enter alone sends (enterkeyhint=send). Put the envelope on the
            # next line — gluing it to @slug makes the model ignore the skill.
            page.keyboard.press("End")
            page.wait_for_timeout(50)
            page.keyboard.press("Shift+Enter")
            page.wait_for_timeout(80)
            page.keyboard.insert_text("\n" + text.lstrip("\n"))
        else:
            page.keyboard.press("Control+A")
            page.keyboard.press("Backspace")
            page.wait_for_timeout(150)
            page.keyboard.insert_text(text)
        typed = locators.composer_text(page)
        if keep_chip and not locators.mention_separated_from_prompt(typed, number=number):
            self._split_glued_skill_prompt(number)
            typed = locators.composer_text(page)
            if not locators.mention_separated_from_prompt(typed, number=number):
                dump(page, "prompt-glued-to-skill")
                raise LocatorError("PROMPT", ["skill mention and envelope on same line"])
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
        if self.kind == "skill" and locators.count_present(page, locators.USER_BUBBLE) == 0:
            if not self._chip_visible():
                dump(page, "skill-chip-missing")
                raise SkillChipError("skill chip lost before send")
        locators.click_when_visible(page, locators.SEND, "SEND", timeout_s=8.0)
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            if locators.count_present(page, locators.USER_BUBBLE) > 0:
                return
            page.wait_for_timeout(200)
        locators.click_when_visible(page, locators.SEND, "SEND-RETRY", timeout_s=5.0)

    def _split_glued_skill_prompt(self, number: int | None) -> None:
        """If @slug and the envelope share one <p>, split after the mention."""
        page = self.page
        slug = skill_slug(self.gem_name)
        marker = f"Question {number}:" if number is not None else ""
        try:
            page.evaluate(
                """({slug, marker}) => {
                  const ed = document.querySelector('div.ql-editor[contenteditable="true"]');
                  if (!ed) return false;
                  const slugLc = String(slug || '').toLowerCase();
                  const needle = '@' + slugLc;
                  for (const p of ed.querySelectorAll('p')) {
                    const t = p.textContent || '';
                    const low = t.toLowerCase();
                    if (!low.includes(needle) && !low.includes(slugLc)) continue;
                    if (marker && !t.includes(marker)) continue;
                    const strong = [...p.querySelectorAll('strong')].find((s) =>
                      (s.textContent || '').toLowerCase().includes(slugLc)
                    );
                    if (!strong) continue;
                    const rest = [];
                    let node = strong.nextSibling;
                    while (node) {
                      const n = node;
                      node = node.nextSibling;
                      rest.push(n);
                    }
                    if (!rest.length) continue;
                    rest.forEach((n) => n.remove());
                    const np = document.createElement('p');
                    rest.forEach((n) => np.appendChild(n));
                    p.after(np);
                    return true;
                  }
                  return false;
                }""",
                {"slug": slug, "marker": marker},
            )
        except Exception:
            return
        page.wait_for_timeout(50)

    def wait_response(self) -> str:
        page = self.page
        try:
            return wait.wait_until_complete(
                page,
                wait.RealClock(),
                timeout_s=self.timeout_s,
                baseline_text=self._baseline_text,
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
                if not locators.unusual_traffic(page):
                    return wait.wait_until_complete(
                        page,
                        wait.RealClock(),
                        timeout_s=self.timeout_s,
                        baseline_text=self._baseline_text,
                    )
                time.sleep(2)
            raise
        except RateLimitError:
            dump(page, "rate-limit")
            raise

    def extract_markdown(self) -> tuple[str, str]:
        """Return (raw_text, extract_method). Reject a leftover previous answer."""
        page = self.page
        previous = self._last_extracted
        raw = ""
        method = "clipboard"
        try:
            raw = extract.from_clipboard(page, previous=previous)
        except Exception:
            raw = ""
        if (
            extract.looks_like_markdown(raw)
            and "```" in raw
            and raw.strip() != (previous or "").strip()
        ):
            self._last_extracted = raw
            return raw, method
        method = "html"
        try:
            html = locators.RESPONSE_last(page).inner_html()
            raw = extract.from_html(html)
        except Exception:
            html = ""
            raw = raw or ""
        if (
            extract.looks_like_markdown(raw)
            and "```" in raw
            and raw.strip() != (previous or "").strip()
        ):
            self._last_extracted = raw
            return raw, method
        method = "dom_text"
        try:
            raw = locators.response_text(page)
        except Exception:
            pass
        self._last_extracted = raw
        return raw, method

    def check_post_send_failures(self) -> None:
        page = self.page
        if locators.quota_hit(page):
            raise QuotaError("daily cap")
        if locators.flash_downgrade(page):
            dump(page, "model-downgrade")
            raise ModelDowngrade("switched to Flash")
