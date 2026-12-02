import inspect

import pytest

from gemini_agent import locators
from gemini_agent.locators import LocatorError, thinking_visible


class _FailThenVisible:
    def __init__(self, fails: int) -> None:
        self.fails = fails
        self.calls = 0
        self.first = self
        self.clicked = False

    def is_visible(self, timeout=0):
        self.calls += 1
        if self.calls <= self.fails:
            raise RuntimeError("Execution context was destroyed")
        return True

    def click(self):
        self.clicked = True

    def count(self):
        return 1


class _PlaywrightPage:
    """first_visible treats get_by_role as a live Playwright page."""

    def __init__(self, loc) -> None:
        self._loc = loc

    def get_by_role(self, *args, **kwargs):
        return self._loc


def test_stop_locators_include_stop_response_square():
    src = "".join(inspect.getsource(make) for make in locators.STOP)
    assert "Stop response" in src
    assert "send-button.stop" in src


def test_thinking_includes_pending_dots():
    src = "".join(inspect.getsource(make) for make in locators.THINKING)
    assert "thinking-dots-animation" in src
    assert "pending-response" in src


def test_thinking_cascade_is_not_page_wide_text():
    """Page-wide get_by_text(/thinking/i) is forbidden — answer bodies use that word."""
    for make in locators.THINKING:
        src = inspect.getsource(make)
        assert "get_by_text" not in src


def test_thinking_visible_uses_fake_flag_not_body_text():
    class Page:
        thinking = False
        text = "The runtime is thinking about GC pauses." * 5

    assert thinking_visible(Page()) is False
    Page.thinking = True
    assert thinking_visible(Page()) is True


def test_copy_scoped_to_response_last():
    for make in locators.COPY:
        src = inspect.getsource(make)
        assert "RESPONSE_last" in src


def test_prompt_cascade_matches_pr0_accessible_name():
    src = "".join(inspect.getsource(make) for make in locators.PROMPT)
    assert "enter a prompt" in src
    assert "ql-editor" in src
    assert "Ask Gemini" in src
    assert "initial-input-area" in src


def test_send_includes_landing_send_icon():
    src = "".join(inspect.getsource(make) for make in locators.SEND)
    assert "send-icon" in src


def test_plus_menu_includes_landing_upload_icon():
    src = "".join(inspect.getsource(make) for make in locators.PLUS_MENU)
    assert "upload-icon" in src


def test_skill_option_includes_mentions_menu():
    src = "".join(inspect.getsource(make) for make in locators.SKILL_OPTION)
    assert "at-mentions-menu-v2" in src
    assert "menuitem" in src
    assert "SKILL_SLUG" in src


def test_skill_chip_includes_slug():
    src = "".join(inspect.getsource(make) for make in locators.SKILL_CHIP)
    assert "SKILL_SLUG" in src
    assert locators.SKILL_SLUG == "principal-software-architect-interview-mentor"
    makers = inspect.getsource(locators._skill_chip_makers)
    assert '"@" + SKILL_SLUG' in makers
    assert "ql-editor" in makers


def test_skill_mention_in_text_accepts_at_slug():
    slug = locators.SKILL_SLUG
    assert locators.skill_mention_in_text(f"@{slug}") is True
    assert locators.skill_mention_in_text(f"@{slug} \n") is True
    assert locators.skill_mention_in_text(slug) is True
    assert locators.skill_mention_in_text(locators.GEM_NAME) is True
    assert locators.skill_mention_in_text("") is False
    assert locators.skill_mention_in_text("Ask Gemini") is False


def test_mention_must_be_on_own_line_before_question():
    slug = locators.SKILL_SLUG
    glued = f"@{slug} Write the interview-answer Markdown\nQuestion 11: Middleware"
    split = f"@{slug}\nWrite the interview-answer Markdown\nQuestion 11: Middleware"
    assert locators.mention_separated_from_prompt(glued, number=11) is False
    assert locators.mention_separated_from_prompt(split, number=11) is True
    assert locators.mention_separated_from_prompt(f"@{slug}\n\nhello") is True


def test_new_chat_includes_data_test_id():
    src = "".join(inspect.getsource(make) for make in locators.NEW_CHAT)
    assert "new-chat-button" in src


def test_gems_entry_includes_more_flyout():
    src = "".join(inspect.getsource(make) for make in locators.GEMS_ENTRY)
    assert "menuitem" in src
    assert "Gems" in src


def test_more_targets_overflow_button():
    src = "".join(inspect.getsource(make) for make in locators.MORE)
    assert "overflow-side-nav-entry-button" in src


def test_wait_first_visible_retries_after_spa_abort():
    loc = _FailThenVisible(fails=3)
    page = _PlaywrightPage(loc)
    found = locators.wait_first_visible(page, [lambda p: loc], timeout_s=5.0)
    assert found is loc
    assert loc.calls > 3


def test_wait_first_visible_times_out():
    loc = _FailThenVisible(fails=10_000)
    page = _PlaywrightPage(loc)
    found = locators.wait_first_visible(page, [lambda p: loc], timeout_s=0.5)
    assert found is None


def test_click_when_visible_clicks_after_wait():
    loc = _FailThenVisible(fails=1)
    page = _PlaywrightPage(loc)
    locators.click_when_visible(page, [lambda p: loc], "NAMED_GEM", timeout_s=5.0)
    assert loc.clicked is True


def test_click_when_visible_raises_locator_error():
    loc = _FailThenVisible(fails=10_000)
    page = _PlaywrightPage(loc)
    with pytest.raises(LocatorError) as exc:
        locators.click_when_visible(page, [lambda p: loc], "NAMED_GEM", timeout_s=0.4)
    assert exc.value.where == "NAMED_GEM"
