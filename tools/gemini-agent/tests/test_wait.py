import pytest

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
        self.stop = False
        self.thinking = False
        self.copy = True
        self.unusual = False
        self.rate_limit = False
        self._text = "x" * 250
        self._grow = 0

    @property
    def text(self) -> str:
        return self._text

    @text.setter
    def text(self, value: str) -> None:
        self._text = value

    def advance(self) -> None:
        if self._grow:
            self._text += "y" * self._grow


def test_stop_never_appears_completes_after_8s():
    page = FakePage()
    clock = FakeClock(page)
    text = wait_until_complete(page, clock, timeout_s=20.0)
    assert text == page.text
    assert clock.t >= 8.0
    assert clock.t < 20.0


def test_stop_vanishes_then_stable_2_5s():
    page = FakePage()
    page.stop = True
    clock = FakeClock(page)

    def advance() -> None:
        if clock.t >= 1.0:
            page.stop = False

    page.advance = advance  # type: ignore[method-assign]
    text = wait_until_complete(page, clock, timeout_s=20.0)
    assert text
    # vanish at t=1.0, complete 2.5s later (saw_stop True, no 8s wait)
    assert clock.t >= 3.5
    assert clock.t < 8.0


def test_copy_visible_while_growing_does_not_complete():
    page = FakePage()
    page._grow = 10
    clock = FakeClock(page)
    with pytest.raises(GenerationTimeout):
        wait_until_complete(page, clock, timeout_s=5.0, hard_cap_s=6.0)


def test_copy_visible_while_thinking_does_not_complete():
    page = FakePage()
    page.thinking = True
    clock = FakeClock(page)
    with pytest.raises(GenerationTimeout):
        wait_until_complete(page, clock, timeout_s=9.0, hard_cap_s=10.0)


def test_stop_visible_extends_past_idle_timeout():
    """Q011: Stop response square still up at 180s. Keep waiting."""
    page = FakePage()
    page.stop = True
    clock = FakeClock(page)
    with pytest.raises(GenerationTimeout) as exc:
        wait_until_complete(page, clock, timeout_s=5.0, hard_cap_s=12.0)
    assert clock.t >= 12.0
    assert exc.value.waited_s >= 12.0


def test_long_generation_completes_after_stop_hides():
    page = FakePage()
    page.stop = True
    clock = FakeClock(page)

    def advance() -> None:
        if clock.t >= 8.0:
            page.stop = False

    page.advance = advance  # type: ignore[method-assign]
    text = wait_until_complete(page, clock, timeout_s=5.0, hard_cap_s=30.0)
    assert text
    # vanish at 8s, complete 2.5s later — well past the 5s idle timeout
    assert clock.t >= 10.5
    assert clock.t < 20.0


def test_body_contains_thinking_must_complete():
    page = FakePage()
    page.thinking = False
    page.stop = False
    page.copy = True
    page.text = ("The runtime is thinking about GC pauses. " * 10)
    assert "thinking" in page.text
    clock = FakeClock(page)
    text = wait_until_complete(page, clock, timeout_s=20.0)
    assert "thinking" in text


def test_stale_previous_response_does_not_complete():
    page = FakePage()
    page.text = "old answer from Q1. " * 20
    clock = FakeClock(page)
    with pytest.raises(GenerationTimeout):
        wait_until_complete(
            page, clock, timeout_s=12.0, baseline_text=page.text
        )


def test_completes_after_stop_on_new_text():
    page = FakePage()
    page.stop = True
    page.text = "old answer from Q1. " * 20
    clock = FakeClock(page)
    old = page.text

    def advance() -> None:
        if clock.t >= 1.0:
            page.text = "new answer for Q2. " * 20
        if clock.t >= 2.0:
            page.stop = False

    page.advance = advance  # type: ignore[method-assign]
    text = wait_until_complete(page, clock, timeout_s=20.0, baseline_text=old)
    assert "new answer for Q2" in text
    assert clock.t >= 4.5
    assert clock.t < 8.0


def test_response_complete_skips_8s_fallback():
    """s8-q001: Stop missed but sr-only Response complete is enough."""
    page = FakePage()
    page.stop = False
    page.copy = False
    page.complete = False
    clock = FakeClock(page)

    def advance() -> None:
        if clock.t >= 3.0:
            page.complete = True
            page.copy = True

    page.advance = advance  # type: ignore[method-assign]
    # FakePage has no generation_complete unless ui provides it; default
    # Gemini locators do not. Attach the flag through a tiny ui shim.
    class _UI:
        unusual_traffic = lambda p: False  # noqa: E731
        rate_limited = lambda p: False  # noqa: E731
        thinking_visible = lambda p: bool(getattr(p, "thinking", False))
        stop_visible = lambda p: bool(getattr(p, "stop", False))
        response_text = lambda p: str(getattr(p, "text", "") or "")
        copy_button_on_last_response = lambda p: bool(getattr(p, "copy", False))
        generation_complete = lambda p: bool(getattr(p, "complete", False))

    text = wait_until_complete(page, clock, timeout_s=20.0, ui=_UI)
    assert text
    assert clock.t >= 3.0
    assert clock.t < 8.0


def test_repair_does_not_inherit_saw_stop():
    page = FakePage()
    page.stop = True
    clock1 = FakeClock(page)

    def vanish() -> None:
        if clock1.t >= 0.5:
            page.stop = False

    page.advance = vanish  # type: ignore[method-assign]
    wait_until_complete(page, clock1, timeout_s=20.0)

    # second call (repair): Stop never appears this time. Must wait >= 8s
    # on this clock, not inherit saw_stop from the first call.
    page.stop = False
    page.advance = lambda: None  # type: ignore[method-assign]
    clock2 = FakeClock(page)
    wait_until_complete(page, clock2, timeout_s=20.0)
    assert clock2.t >= 8.0
