import inspect

import pytest

from gemini_agent import chatgpt_locators as ui
from gemini_agent.wait import GenerationTimeout, wait_until_complete


class FakeClock:
    def __init__(self, page=None) -> None:
        self.t = 0.0
        self.page = page

    def now(self) -> float:
        return self.t

    def sleep(self, seconds: float) -> None:
        self.t += seconds
        if self.page is not None:
            self.page.advance()


class FakePage:
    def __init__(self) -> None:
        self.stop = True
        self.thinking = False
        self.copy = False
        self.unusual = False
        self.rate_limit = False
        self._text = "x" * 250
        self._grow = 0
        self._ticks = 0

    @property
    def text(self) -> str:
        return self._text

    @text.setter
    def text(self, value: str) -> None:
        self._text = value

    def advance(self) -> None:
        self._ticks += 1
        if self._ticks >= 3:
            self.stop = False
            self.copy = True


def test_stop_locators_include_stop_streaming():
    src = "".join(inspect.getsource(make) for make in ui.STOP)
    assert "Stop streaming" in src
    assert "stop-button" in src
    assert "Stop generating" in src
    assert 'aria-label="Stop"' in src
    assert "data-chatgpt-composer" in src
    voice_src = "".join(inspect.getsource(make) for make in ui.START_VOICE)
    assert "Start Voice" in voice_src


def test_prompt_cascade_includes_prompt_textarea():
    src = "".join(inspect.getsource(make) for make in ui.PROMPT)
    assert "prompt-textarea" in src
    assert "ask chatgpt" in src
    assert "ProseMirror" in src
    assert "data-chatgpt-composer" in src
    assert "Ask anything" in src or "ask anything" in src


def test_send_includes_composer_submit():
    src = "".join(inspect.getsource(make) for make in ui.SEND)
    assert "send-button" in src
    assert "composer-submit-button" in src
    assert "data-chatgpt-composer" in src


def test_copy_adapts_to_canvas_and_bubble():
    doc_src = "".join(inspect.getsource(make) for make in ui.COPY_DOCUMENT)
    assert "chatgpt-writing-block" in doc_src
    assert 'aria-label="Copy"' in doc_src or "aria-label='Copy'" in doc_src
    bubble_src = "".join(inspect.getsource(make) for make in ui.COPY_BUBBLE)
    assert "turn-action-controls" in bubble_src
    assert "copy-turn-action-button" in bubble_src
    turn_src = "".join(inspect.getsource(make) for make in ui.COPY_TURN)
    assert "RESPONSE_last" in turn_src
    click_src = inspect.getsource(ui.click_copy_last_response)
    assert "COPY_DOCUMENT" in click_src
    assert "COPY_BUBBLE" in click_src
    assert "response_kind" in click_src
    assert "_last_visible" in click_src
    copy_src = inspect.getsource(ui.copy_button_on_last_response)
    assert "_last_visible" in copy_src


def test_response_includes_canvas_and_bubble():
    src = "".join(inspect.getsource(make) for make in ui.RESPONSE)
    assert "chatgpt-writing-block" in src
    assert "data-oai-writing-block-surface" in src
    assert ':assistant' in src
    assert "data-response-body" in src
    user_src = "".join(inspect.getsource(make) for make in ui.USER_BUBBLE)
    assert "data-user-message-bubble" in user_src
    assert ':user' in user_src
    kind_src = inspect.getsource(ui.response_kind)
    assert "canvas" in kind_src
    assert "bubble" in kind_src


def test_response_kind_fake_page():
    page = FakePage()
    page.kind = "canvas"
    assert ui.response_kind(page) == "canvas"
    page.kind = "bubble"
    assert ui.response_kind(page) == "bubble"
    page.kind = ""
    assert ui.response_kind(page) == ""


def test_prompt_stays_on_composer_not_writing_editor():
    src = "".join(inspect.getsource(make) for make in ui.PROMPT)
    assert "data-chatgpt-composer" in src
    assert "Start writing" not in src
    # Unscoped ProseMirror would match the canvas editor.
    assert "div.ProseMirror[contenteditable=\"true\"][role=\"textbox\"]" not in src


def test_thinking_cascade_is_not_page_wide_text():
    for make in ui.THINKING:
        src = inspect.getsource(make)
        assert "get_by_text" not in src


def test_new_chat_includes_create_new_chat_button():
    src = "".join(inspect.getsource(make) for make in ui.NEW_CHAT)
    assert "create-new-chat-button" in src
    assert 'aria-label="New chat"' in src


def test_wait_uses_chatgpt_ui_module():
    page = FakePage()
    clock = FakeClock(page)
    text = wait_until_complete(page, clock, timeout_s=30.0, ui=ui)
    assert len(text) > 200
    assert page.stop is False
    assert page.copy is True


def test_conversation_locators_scope_to_active_page():
    for cascade in (
        ui.PROMPT,
        ui.SEND,
        ui.STOP,
        ui.WRITING_BLOCK,
        ui.BUBBLE,
        ui.USER_BUBBLE,
        ui.COPY_DOCUMENT,
        ui.COPY_BUBBLE,
        ui.RESPONSE_COMPLETE,
        ui.START_VOICE,
    ):
        src = "".join(inspect.getsource(make) for make in cascade)
        assert "active_root" in src
    new_src = "".join(inspect.getsource(make) for make in ui.NEW_CHAT)
    assert "active_root" not in new_src
    md_src = inspect.getsource(ui.markdown_copy_texts)
    assert "data-app-shell-active-page" in md_src
    assert "chatgpt-writing-block" in md_src


class _Loc:
    def __init__(self, n=0, first=None):
        self._n = n
        self.first = first if first is not None else self

    def count(self):
        return self._n


class _ShellPage:
    def __init__(self, active_n=1, home_n=1):
        self.active_n = active_n
        self.home_n = home_n

    def get_by_role(self, *a, **k):
        return _Loc(0)

    def locator(self, sel):
        if sel == ui.ACTIVE_PAGE:
            return _Loc(self.active_n, first="ACTIVE")
        if sel == ui.HOME_SURFACE:
            return _Loc(self.home_n)
        return _Loc(0)


def test_active_root_uses_app_shell_page():
    assert ui.active_root(_ShellPage(active_n=1)) == "ACTIVE"
    page = _ShellPage(active_n=0)
    assert ui.active_root(page) is page


def test_on_home_landing_reads_rail_home_surface():
    assert ui.on_home_landing(_ShellPage(home_n=1)) is True
    assert ui.on_home_landing(_ShellPage(home_n=0)) is False
    page = FakePage()
    assert ui.on_home_landing(page) is False
    page.home = True
    assert ui.on_home_landing(page) is True


def test_wait_completes_on_response_complete_without_copy_button():
    """Q011 dump: writing-block finished, sr-only 'Response complete'."""
    page = FakePage()
    page.stop = True
    page.copy = False
    page.complete = False
    clock = FakeClock(page)

    def advance() -> None:
        page._ticks += 1
        if page._ticks >= 3:
            page.stop = False
            page.complete = True

    page.advance = advance  # type: ignore[method-assign]
    text = wait_until_complete(page, clock, timeout_s=30.0, ui=ui)
    assert len(text) > 200
    assert page.complete is True
    assert page.copy is False


def test_wait_does_not_complete_while_composer_generating():
    """s8-q001: Copy visible on a canvas that is still generating."""
    page = FakePage()
    page.stop = False
    page.copy = True
    page.complete = False
    page.generating = True
    page.text = "x" * 250
    clock = FakeClock(page)
    with pytest.raises(GenerationTimeout):
        wait_until_complete(page, clock, timeout_s=5.0, hard_cap_s=6.0, ui=ui)


def test_wait_watches_markdown_not_stable_inner_text():
    """s8-q001: inner_text froze on Example while data-markdown-copy-text grew."""
    page = FakePage()
    page.stop = False
    page.copy = True
    page.complete = False
    page.generating = True
    page.text = "Writing\nExample\n" + ("y" * 240)
    page.writing_markdown = ""
    clock = FakeClock(page)

    def advance() -> None:
        page._ticks += 1
        if page._ticks <= 12:
            page.writing_markdown += "## Short answer\nmore "
        if page._ticks == 14:
            page.generating = False
            page.complete = True

    page.advance = advance  # type: ignore[method-assign]
    text = wait_until_complete(page, clock, timeout_s=5.0, hard_cap_s=40.0, ui=ui)
    assert "## Short answer" in text
    assert clock.t >= 8.0


def test_wait_new_empty_canvas_is_not_previous_markdown():
    """Repair turn: last writing-block starts empty; do not copy Q1's canvas."""
    page = FakePage()
    page.stop = False
    page.copy = True
    page.complete = False
    page.generating = True
    old = "## Short answer\n" + ("old " * 80)
    page.writing_markdown = ""
    page.text = old
    clock = FakeClock(page)

    def advance() -> None:
        page._ticks += 1
        if page._ticks == 6:
            page.writing_markdown = "## Short answer\n" + ("new " * 80)
        if page._ticks == 8:
            page.generating = False
            page.complete = True

    page.advance = advance  # type: ignore[method-assign]
    text = wait_until_complete(
        page, clock, timeout_s=5.0, hard_cap_s=40.0, ui=ui, baseline_text=old
    )
    assert "new " in text
    assert "old " not in text


def test_response_complete_locator_is_also_page_wide():
    src = "".join(inspect.getsource(make) for make in ui.RESPONSE_COMPLETE)
    assert "active_root" in src
    assert "get_by_role" in src
    complete_src = inspect.getsource(ui.generation_complete)
    assert "RESPONSE_COMPLETE" in complete_src


def test_response_complete_wins_over_stuck_composer_generating():
    """Start Voice locator miss after the canvas is done must not hard-cap."""
    page = FakePage()
    page.stop = False
    page.copy = True
    page.complete = False
    page.generating = True
    page.text = "x" * 250
    clock = FakeClock(page)

    def advance() -> None:
        page._ticks += 1
        if page._ticks >= 8:
            page.complete = True

    page.advance = advance  # type: ignore[method-assign]
    text = wait_until_complete(page, clock, timeout_s=5.0, hard_cap_s=30.0, ui=ui)
    assert len(text) > 200
    assert clock.t < 20.0


def test_wait_payload_prefers_last_canvas_markdown():
    page = FakePage()
    page.writing_markdown = "## Short answer\n" + ("z" * 210)
    page.text = "Writing\nExample"
    assert ui.wait_payload(page).startswith("## Short answer")
    assert ui.response_text(page).startswith("## Short answer")
