import inspect

from gemini_agent.chatgpt_session import (
    ChatGPTSession,
    is_chatgpt_conversation_url,
    is_chatgpt_landing_url,
    is_gizmo_url,
)
from gemini_agent.factory import make_session
from gemini_agent.gemini_session import GeminiSession
from gemini_agent.identity import DEFAULT_KIND, DEFAULT_PROVIDER


class _Args:
    def __init__(self, **kwargs) -> None:
        self.browser = "chrome"
        self.headless = False
        self.account = "auto"
        self.surface = "auto"
        self.gem_name = "Principal Software Architect & Interview Mentor"
        self.gem_url = None
        self.timeout = 180.0
        self.wrap_whole_doc = False
        self.probe = False
        self.cdp_url = "http://127.0.0.1:9222"
        self.restart_chrome = False
        self.provider = DEFAULT_PROVIDER
        for key, value in kwargs.items():
            setattr(self, key, value)


def test_factory_defaults_to_chatgpt():
    session = make_session(_Args())
    assert isinstance(session, ChatGPTSession)
    assert session.kind == DEFAULT_KIND
    assert session.provider == "chatgpt"


def test_factory_gemini_override():
    session = make_session(_Args(provider="gemini"))
    assert isinstance(session, GeminiSession)


def test_chatgpt_landing_and_conversation_urls():
    assert is_chatgpt_landing_url("https://chatgpt.com/")
    assert is_chatgpt_landing_url("https://chatgpt.com")
    assert is_chatgpt_landing_url("https://chatgpt.com/?model=gpt-5")
    assert not is_chatgpt_landing_url("https://chatgpt.com/c/abc-123")
    assert not is_chatgpt_landing_url("https://chatgpt.com/g/g-xyz")
    assert is_chatgpt_conversation_url("https://chatgpt.com/c/abc-123")
    assert not is_chatgpt_conversation_url("https://chatgpt.com/")
    assert is_gizmo_url("https://chatgpt.com/g/g-xyz")
    assert is_gizmo_url("https://chatgpt.com/gpts")
    assert not is_gizmo_url("https://chatgpt.com/")


def test_start_opens_chatgpt_and_ignores_skill_surface():
    src = inspect.getsource(ChatGPTSession.start)
    assert "CHATGPT_APP" in src
    assert "STALE_GEMINI_IDENTITY" in src
    assert "SURFACE_IGNORED" in src
    assert 'provider": "chatgpt"' in src
    assert "goto" in src
    assert "_require_composer" in src


def test_require_composer_dumps_on_miss():
    src = inspect.getsource(ChatGPTSession._require_composer)
    assert "composer-missing" in src
    assert 'LocatorError("PROMPT"' in src


def test_login_only_saves_chatgpt_provider():
    src = inspect.getsource(ChatGPTSession.login_only)
    assert 'provider="chatgpt"' in src
    assert '"provider": "chatgpt"' in src


def test_new_chat_skips_empty_landing_and_never_saves_conversation():
    src = inspect.getsource(ChatGPTSession._ensure_fresh_chat)
    assert "NEW_CHAT_SKIPPED" in src
    assert "empty-landing" in src
    assert "NEW_CHAT_FALLBACK_APP" in src
    assert "NEW_CHAT_STALE_TRANSCRIPT" in src
    assert "CHATGPT_APP" in src
    save_src = inspect.getsource(ChatGPTSession.start)
    assert "page.url" not in save_src
    assert "conversation" not in save_src.lower() or "STALE" in save_src
    empty_src = inspect.getsource(ChatGPTSession._transcript_empty)
    assert "on_home_landing" in empty_src


def test_send_prompt_clears_composer_and_checks_question_number():
    src = inspect.getsource(ChatGPTSession.send_prompt)
    assert "Control+A" in src
    assert "insert_text" in src
    assert "Question" in src
    assert "keep_chip" not in src
    assert "Shift+Enter" not in src
    assert "SEND_ENTER_FALLBACK" in src


def test_wait_and_extract_use_chatgpt_locators():
    wait_src = inspect.getsource(ChatGPTSession.wait_response)
    assert "ui=ui" in wait_src
    send_src = inspect.getsource(ChatGPTSession.send_prompt)
    assert "wait_payload" in send_src
    ext_src = inspect.getsource(ChatGPTSession.extract_markdown)
    usable_src = inspect.getsource(ChatGPTSession._usable_extract)
    assert "click_copy=ui.click_copy_last_response" in ext_src
    assert "markdown_copy_text" in ext_src
    assert "RESPONSE_KIND" in ext_src
    assert "looks_like_envelope" in usable_src
    assert "RESPONSE_last" in ext_src


def test_leave_gizmo_before_chat():
    src = inspect.getsource(ChatGPTSession.new_chat_and_invoke)
    assert "_leave_gizmo" in src
    assert "_ensure_fresh_chat" in src
    assert "PROMPT_READY" in src
