import inspect

from gemini_agent.gemini_session import (
    GeminiSession,
    gem_id_from_url,
    is_gem_landing_url,
    is_gems_edit_url,
    is_gems_gallery_url,
)


def test_auto_and_probe_default_to_prompt():
    session = GeminiSession(probe=True)
    kind, invoke, override = session._resolve_surface(None)
    assert kind == "prompt"
    assert invoke == ""
    assert override is False


def test_surface_skills_overrides_to_skill():
    session = GeminiSession(surface="skills")
    kind, _invoke, override = session._resolve_surface(None)
    assert kind == "skill"
    assert override is True


def test_saved_gem_identity_is_stale_on_personal_auto():
    session = GeminiSession()
    kind, invoke, override = session._resolve_surface({"kind": "gem", "invoke": "/"})
    assert kind == "prompt"
    assert invoke == ""
    assert override is False


def test_saved_skill_identity_is_stale_on_auto():
    session = GeminiSession()
    kind, invoke, override = session._resolve_surface({"kind": "skill", "invoke": "@"})
    assert kind == "prompt"
    assert invoke == ""
    assert override is False


def test_saved_slash_invoke_is_stale_for_skill():
    session = GeminiSession(surface="skills")
    kind, invoke, _override = session._resolve_surface({"kind": "skill", "invoke": "/"})
    assert kind == "skill"
    assert invoke == "@"


def test_skill_invoke_chars_at_then_slash():
    session = GeminiSession()
    session.invoke_char = "/"
    assert session._skill_invoke_chars() == ["@", "/"]
    session.invoke_char = "@"
    assert session._skill_invoke_chars() == ["@", "/"]


def test_surface_gems_and_workspace_still_use_gem():
    gems = GeminiSession(surface="gems")
    kind, _invoke, override = gems._resolve_surface({"kind": "skill"})
    assert kind == "gem"
    assert override is True
    ws = GeminiSession(account="workspace")
    kind, _invoke, override = ws._resolve_surface(None)
    assert kind == "gem"
    assert override is True


def test_personal_account_forces_prompt():
    session = GeminiSession(account="personal")
    kind, invoke, override = session._resolve_surface({"kind": "gem"})
    assert kind == "prompt"
    assert invoke == ""
    assert override is True


def test_surface_prompt_overrides_saved_skill():
    session = GeminiSession(surface="prompt")
    kind, invoke, override = session._resolve_surface({"kind": "skill", "invoke": "@"})
    assert kind == "prompt"
    assert invoke == ""
    assert override is True


def test_start_assigns_identity_before_opening_gem():
    src = inspect.getsource(GeminiSession.start)
    ident = src.find("self.identity_data =")
    gem = src.find("self._invoke_gem")
    assert ident != -1
    assert gem != -1
    assert ident < gem


def test_invoke_skill_does_not_fallback_to_gem_by_default():
    src = inspect.getsource(GeminiSession._invoke_skill)
    assert "allow_gem_fallback: bool = False" in src


def test_invoke_gem_treats_edit_url_as_not_chat():
    src = inspect.getsource(GeminiSession._invoke_gem)
    assert "GEMS_EDIT_NOT_CHAT" in src
    assert "gems-edit-is-not-chat" in src
    assert 'self.kind = "prompt"' in src


def test_send_prompt_keeps_skill_chip():
    src = inspect.getsource(GeminiSession.send_prompt)
    assert 'keep_chip = self.kind == "skill"' in src
    assert "Control+A" in src
    assert "skill chip lost before send" in src
    assert "Shift+Enter" in src
    assert "mention_separated_from_prompt" in src


def test_chip_visible_uses_composer_mention():
    src = inspect.getsource(GeminiSession._chip_visible)
    assert "skill_mention_in_text" in src
    assert "composer_text" in src


def test_new_chat_leaves_skill_editor():
    src = inspect.getsource(GeminiSession.new_chat_and_invoke)
    assert "_leave_skill_editor" in src
    assert "allow_gem_fallback=False" in src
    assert "_ensure_fresh_chat" in src
    assert "PROMPT_READY" in src
    assert 'self.kind == "skill"' in src


def test_fresh_chat_skips_new_chat_on_empty_landing():
    src = inspect.getsource(GeminiSession._ensure_fresh_chat)
    assert "NEW_CHAT_SKIPPED" in src
    assert "empty-landing" in src
    assert "NEW_CHAT_FALLBACK_APP" in src
    assert "GEMINI_APP" in src


def test_gem_landing_url_is_not_gallery():
    assert is_gem_landing_url("https://gemini.google.com/u/1/gem/947e134cfd01")
    assert is_gem_landing_url("https://gemini.google.com/gem/abc123")
    assert not is_gem_landing_url("https://gemini.google.com/gems/view")
    assert not is_gem_landing_url("https://gemini.google.com/app")
    assert not is_gem_landing_url("")
    assert is_gems_gallery_url("https://gemini.google.com/gems/view")
    assert not is_gems_gallery_url("https://gemini.google.com/u/1/gem/947e134cfd01")
    assert not is_gems_gallery_url("https://gemini.google.com/gems/edit/947e134cfd01")
    assert is_gems_edit_url("https://gemini.google.com/gems/edit/947e134cfd01")
    assert is_gems_edit_url("https://gemini.google.com/u/1/gems/edit/947e134cfd01")
    assert not is_gem_landing_url("https://gemini.google.com/gems/edit/947e134cfd01")


def test_gem_id_from_landing_not_gallery():
    assert gem_id_from_url("https://gemini.google.com/gem/947e134cfd01") == "947e134cfd01"
    assert gem_id_from_url("https://gemini.google.com/u/1/gem/947e134cfd01") == "947e134cfd01"
    assert gem_id_from_url("https://gemini.google.com/gems/view") is None
    assert gem_id_from_url("https://gemini.google.com/gems/edit/947e134cfd01") is None
    assert gem_id_from_url("https://gemini.google.com/app") is None
