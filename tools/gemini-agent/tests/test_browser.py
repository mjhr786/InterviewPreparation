import inspect

from gemini_agent.browser import (
    CHATGPT_APP,
    CHATGPT_ORIGIN,
    CLIPBOARD_ORIGINS,
    cdp_port,
    chrome_start_command,
    connect_existing,
    login_flow,
    not_available_message,
)


def test_not_available_message_includes_start_command():
    msg = not_available_message("http://127.0.0.1:9222")
    assert "http://127.0.0.1:9222" in msg
    assert "--remote-debugging-port=9222" in msg
    assert "chrome.exe" in msg.lower() or "Chrome" in msg
    assert "Chrome 136" in msg
    assert ".user-data" in msg
    assert "--restart-chrome" in msg


def test_chrome_start_command_uses_port():
    cmd = chrome_start_command(9222)
    assert "--remote-debugging-port=9222" in cmd
    assert "--remote-allow-origins=*" in cmd
    assert "--user-data-dir=" in cmd


def test_cdp_port_parses_url():
    assert cdp_port("http://127.0.0.1:9222") == 9222
    assert cdp_port("http://127.0.0.1:9333") == 9333


def test_clipboard_grant_includes_chatgpt():
    assert CHATGPT_ORIGIN == "https://chatgpt.com"
    assert CHATGPT_APP.startswith("https://chatgpt.com")
    assert CHATGPT_ORIGIN in CLIPBOARD_ORIGINS
    src = inspect.getsource(connect_existing)
    assert "CLIPBOARD_ORIGINS" in src


def test_login_flow_defaults_to_chatgpt():
    src = inspect.getsource(login_flow)
    assert 'provider: str = "chatgpt"' in src
    assert "CHATGPT_APP" in src
    assert "GEMINI_APP" in src
