"""Start or attach to the agent Chrome via CDP and open a new tab."""

from __future__ import annotations

import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

from gemini_agent import locators, paths

GEMINI_ORIGIN = "https://gemini.google.com"
GEMINI_APP = "https://gemini.google.com/app"
GEMS_VIEW = "https://gemini.google.com/gems/view"
CHATGPT_ORIGIN = "https://chatgpt.com"
CHATGPT_APP = "https://chatgpt.com/"
CLIPBOARD_ORIGINS = (
    GEMINI_ORIGIN,
    CHATGPT_ORIGIN,
    "https://chat.openai.com",
)
DEFAULT_CDP_URL = "http://127.0.0.1:9222"
DEFAULT_CDP_PORT = 9222

LOGIN_INSTRUCTIONS = """
ChatGPT login (agent Chrome window)

Chrome 136+ silently ignores --remote-debugging-port on your everyday
profile. This agent opens a separate Chrome window using
tools/gemini-agent/.user-data. Your everyday Chrome stays open.

1. A ChatGPT tab opened in the agent's Chrome window (chatgpt.com).
2. Sign in to OpenAI / ChatGPT in THIS window the first time (cookies stay
   here). Dismiss, in whatever order they appear: login, 2FA / passkeys,
   cookie consent, Cloudflare "just a moment". This CLI does not click those.
3. Stay on vanilla ChatGPT. Do not open a Custom GPT. The mentor role is
   inlined from Docs/MENTOR-SKILL.md in every prompt.
4. If a model picker is visible, pin a capable model (GPT-5 / GPT-5.1 or
   the Plus default). Leave thinking/reasoning as the UI default.
5. When YOU can type in the ChatGPT composer in the agent window, return
   here and press Enter.
""".strip()

GEMINI_LOGIN_INSTRUCTIONS = """
Gemini login (agent Chrome window) — --provider gemini only

Chrome 136+ silently ignores --remote-debugging-port on your everyday
profile. This agent opens a separate Chrome window using
tools/gemini-agent/.user-data. Your everyday Chrome stays open.

1. A Gemini tab opened in the agent's Chrome window.
2. Sign in to Google in THIS window the first time (cookies stay here).
   Dismiss, in whatever order they appear: account picker, 2FA /
   passkeys, Gemini I agree / country / Workspace banners, cookie consent.
   This CLI does not click those.
3. Skills: Customise → Skills, deactivate every auto-apply skill. The fill
   agent inlines Docs/MENTOR-SKILL.md. Do NOT open the skill editor as a chat.
4. If a model picker is visible, pin the same model used for Section 1.
5. When YOU can type in Ask Gemini in the agent window, return here
   and press Enter.
""".strip()


class NotSignedIn(Exception):
    pass


class ChromeNotAvailable(Exception):
    pass


def find_chrome_exe() -> str:
    roots = [
        os.environ.get("PROGRAMFILES", r"C:\Program Files"),
        os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)"),
        os.environ.get("LOCALAPPDATA", ""),
    ]
    for root in roots:
        if not root:
            continue
        candidate = Path(root) / "Google" / "Chrome" / "Application" / "chrome.exe"
        if candidate.is_file():
            return str(candidate)
    return r"C:\Program Files\Google\Chrome\Application\chrome.exe"


def cdp_port(cdp_url: str = DEFAULT_CDP_URL) -> int:
    if "://" in cdp_url:
        hostport = cdp_url.rsplit("://", 1)[-1]
        if ":" in hostport:
            try:
                return int(hostport.rsplit(":", 1)[-1].split("/")[0])
            except ValueError:
                return DEFAULT_CDP_PORT
    return DEFAULT_CDP_PORT


def chrome_start_args(port: int = DEFAULT_CDP_PORT, user_data: Path | None = None) -> list[str]:
    ud = user_data or paths.user_data_dir()
    ud.mkdir(parents=True, exist_ok=True)
    return [
        f"--remote-debugging-port={port}",
        "--remote-allow-origins=*",
        f"--user-data-dir={ud}",
        "--no-first-run",
        "--no-default-browser-check",
    ]


def chrome_start_command(port: int = DEFAULT_CDP_PORT, user_data: Path | None = None) -> str:
    quoted = []
    for arg in chrome_start_args(port, user_data):
        if arg.startswith("--user-data-dir="):
            quoted.append(f'--user-data-dir="{arg.split("=", 1)[1]}"')
        else:
            quoted.append(arg)
    return f'"{find_chrome_exe()}" {" ".join(quoted)}'


def not_available_message(cdp_url: str = DEFAULT_CDP_URL) -> str:
    port = cdp_port(cdp_url)
    return (
        f"No Chrome DevTools at {cdp_url}.\n"
        "Chrome 136+ ignores --remote-debugging-port on your everyday profile.\n"
        "The agent uses a separate window (tools/gemini-agent/.user-data). "
        "Your everyday Chrome can stay open. Start the agent window with:\n"
        f"  {chrome_start_command(port)}\n"
        "or: powershell -File tools\\gemini-agent\\start-chrome.ps1\n"
        "Sign in to ChatGPT (or Google if --provider gemini) once in that "
        "window, then re-run. --restart-chrome relaunches only the agent window."
    )


def cdp_is_up(cdp_url: str = DEFAULT_CDP_URL, timeout_s: float = 1.0) -> bool:
    url = cdp_url.rstrip("/") + "/json/version"
    try:
        with urllib.request.urlopen(url, timeout=timeout_s) as resp:
            return 200 <= getattr(resp, "status", 200) < 300
    except (urllib.error.URLError, OSError, TimeoutError, ValueError):
        return False


def _chrome_process_rows() -> list[tuple[int, str]]:
    try:
        result = subprocess.run(
            [
                "powershell",
                "-NoProfile",
                "-Command",
                "Get-CimInstance Win32_Process -Filter \"Name='chrome.exe'\" | "
                "ForEach-Object { '{0}`t{1}' -f $_.ProcessId, $_.CommandLine }",
            ],
            capture_output=True,
            text=True,
            timeout=30,
        )
    except (OSError, subprocess.TimeoutExpired):
        return []
    rows: list[tuple[int, str]] = []
    for line in (result.stdout or "").splitlines():
        if "\t" not in line:
            continue
        pid_s, cmd = line.split("\t", 1)
        try:
            rows.append((int(pid_s.strip()), cmd))
        except ValueError:
            continue
    return rows


def agent_chrome_root_pids(user_data: Path | None = None) -> list[int]:
    marker = str(user_data or paths.user_data_dir()).replace("/", "\\").lower()
    pids: list[int] = []
    for pid, cmd in _chrome_process_rows():
        low = cmd.lower().replace("/", "\\")
        if marker not in low:
            continue
        if "--type=" in low:
            continue
        pids.append(pid)
    return pids


def quit_agent_chrome() -> None:
    """Quit only the agent profile Chrome. Never taskkill the everyday Chrome."""
    for pid in agent_chrome_root_pids():
        subprocess.run(
            ["taskkill", "/PID", str(pid), "/T", "/F"],
            capture_output=True,
            timeout=30,
        )
    deadline = time.monotonic() + 10
    while time.monotonic() < deadline:
        if not agent_chrome_root_pids():
            break
        time.sleep(0.25)
    time.sleep(0.5)


def start_chrome(port: int = DEFAULT_CDP_PORT) -> None:
    subprocess.Popen(
        [find_chrome_exe(), *chrome_start_args(port)],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def wait_for_cdp(cdp_url: str = DEFAULT_CDP_URL, timeout_s: float = 25.0) -> bool:
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        if cdp_is_up(cdp_url):
            return True
        time.sleep(0.4)
    return False


def ensure_agent_chrome(cdp_url: str = DEFAULT_CDP_URL, *, restart: bool = False) -> None:
    """Start (or restart) the dedicated agent Chrome. Everyday Chrome is left alone."""
    port = cdp_port(cdp_url)
    if restart:
        print(
            "Restarting the agent Chrome window (your everyday Chrome stays open)...",
            file=sys.stderr,
        )
        quit_agent_chrome()
    elif cdp_is_up(cdp_url):
        return
    else:
        print(
            "Opening the agent Chrome window (your everyday Chrome stays open)...",
            file=sys.stderr,
        )
    start_chrome(port)
    if wait_for_cdp(cdp_url):
        print(
            "Agent Chrome is ready. Sign in to ChatGPT in that window if asked.",
            file=sys.stderr,
        )
        return
    raise ChromeNotAvailable(not_available_message(cdp_url))


def connect_existing(
    cdp_url: str = DEFAULT_CDP_URL,
    *,
    restart_chrome: bool = False,
    offer_restart: bool = False,
):
    """Attach to the agent Chrome and open one new tab. Everyday Chrome is not touched."""
    del offer_restart  # kept so older callers do not break
    ensure_agent_chrome(cdp_url, restart=restart_chrome)

    from playwright.sync_api import sync_playwright

    pw = sync_playwright().start()
    try:
        browser = pw.chromium.connect_over_cdp(cdp_url)
    except Exception as exc:
        pw.stop()
        raise ChromeNotAvailable(not_available_message(cdp_url)) from exc
    context = browser.contexts[0] if browser.contexts else browser.new_context()
    for origin in CLIPBOARD_ORIGINS:
        try:
            context.grant_permissions(
                ["clipboard-read", "clipboard-write"],
                origin=origin,
            )
        except Exception:
            pass
    page = context.new_page()
    return pw, browser, context, page


def disconnect(pw, page) -> None:
    """Close only the agent's tab. Do not quit the operator's Chrome."""
    try:
        if page is not None and not page.is_closed():
            page.close()
    except Exception:
        pass
    if pw is not None:
        pw.stop()


def dump(page, stem: str) -> Path:
    debug = paths.debug_dir()
    debug.mkdir(parents=True, exist_ok=True)
    png = debug / f"{stem}.png"
    html = debug / f"{stem}.html"
    try:
        page.screenshot(path=str(png), full_page=True)
    except Exception:
        pass
    try:
        html.write_text(page.content(), encoding="utf-8")
    except Exception:
        pass
    return png


def wait_for_composer(page, *, timeout_s: float = 600.0, clock=None, ui=None) -> None:
    import time as _time

    loc = ui or locators
    now = (clock.now if clock else _time.monotonic)
    sleep = (clock.sleep if clock else _time.sleep)
    t0 = now()
    while now() - t0 < timeout_s:
        if loc.composer_visible(page):
            return
        sleep(2.0)
    raise NotSignedIn("composer never appeared")


def login_flow(page, *, clock=None, provider: str = "chatgpt") -> None:
    if provider == "gemini":
        print(GEMINI_LOGIN_INSTRUCTIONS, file=sys.stderr)
        page.goto(GEMINI_APP, wait_until="domcontentloaded")
        ready = "When you can type in Ask Gemini, return here and press Enter."
        from gemini_agent import locators as ui
    else:
        print(LOGIN_INSTRUCTIONS, file=sys.stderr)
        page.goto(CHATGPT_APP, wait_until="domcontentloaded")
        ready = "When you can type in ChatGPT, return here and press Enter."
        from gemini_agent import chatgpt_locators as ui
    print(ready, file=sys.stderr)
    try:
        input()
    except EOFError:
        pass
    wait_for_composer(page, timeout_s=600.0, clock=clock, ui=ui)
    if ui.sign_in_visible(page) and not ui.composer_visible(page):
        raise NotSignedIn("Still on Sign in — re-run --login")


def assert_signed_in(page, *, ui=None) -> None:
    loc = ui or locators
    if loc.sign_in_visible(page) and not loc.composer_visible(page):
        dump(page, "not-signed-in")
        raise NotSignedIn("NOT_SIGNED_IN: re-run python -m gemini_agent --login")
