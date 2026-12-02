"""Build the chat session for --provider chatgpt|gemini."""

from __future__ import annotations

from gemini_agent.identity import DEFAULT_PROVIDER


def make_session(args, log=None):
    """ChatGPT is the default fill path. Gemini is --provider gemini."""
    provider = getattr(args, "provider", DEFAULT_PROVIDER) or DEFAULT_PROVIDER
    kwargs = dict(
        browser=getattr(args, "browser", "chrome"),
        headless=bool(getattr(args, "headless", False)),
        account=getattr(args, "account", "auto"),
        surface=getattr(args, "surface", "auto"),
        gem_name=getattr(args, "gem_name", None),
        gem_url=getattr(args, "gem_url", None),
        timeout_s=getattr(args, "timeout", 180.0),
        wrap_whole_doc=bool(getattr(args, "wrap_whole_doc", False)),
        probe=bool(getattr(args, "probe", False)),
        cdp_url=getattr(args, "cdp_url", "http://127.0.0.1:9222"),
        restart_chrome=bool(getattr(args, "restart_chrome", False)),
        log=log,
    )
    if kwargs["gem_name"] is None:
        from gemini_agent.identity import DEFAULT_GEM_NAME

        kwargs["gem_name"] = DEFAULT_GEM_NAME
    if provider == "gemini":
        from gemini_agent.gemini_session import GeminiSession

        return GeminiSession(**kwargs)
    from gemini_agent.chatgpt_session import ChatGPTSession

    return ChatGPTSession(**kwargs)
