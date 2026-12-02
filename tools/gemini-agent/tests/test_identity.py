import json
from pathlib import Path

from gemini_agent.identity import (
    DEFAULT_GEM_NAME,
    DEFAULT_INVOKE_CHAR,
    DEFAULT_KIND,
    DEFAULT_PROVIDER,
    DEFAULT_SKILL_SLUG,
    load_identity,
    save_identity,
    sanitize_chatgpt_url,
    sanitize_gem_url,
    skill_labels,
    skill_slug,
)


def test_default_invoke_is_at_sign():
    assert DEFAULT_INVOKE_CHAR == "@"
    assert DEFAULT_KIND == "prompt"
    assert DEFAULT_PROVIDER == "chatgpt"


def test_skill_slug_matches_editor_name_field():
    assert skill_slug(DEFAULT_GEM_NAME) == "principal-software-architect-interview-mentor"
    assert DEFAULT_SKILL_SLUG == "principal-software-architect-interview-mentor"
    assert skill_labels(DEFAULT_GEM_NAME) == [
        DEFAULT_GEM_NAME,
        "principal-software-architect-interview-mentor",
    ]


def test_sanitize_accepts_definition_urls():
    assert sanitize_gem_url("https://gemini.google.com/gems/view") == (
        "https://gemini.google.com/gems/view"
    )
    assert sanitize_gem_url("https://gemini.google.com/gem/abc123") == (
        "https://gemini.google.com/gem/abc123"
    )
    assert sanitize_gem_url("https://www.gemini.google.com/gem/abc123") == (
        "https://gemini.google.com/gem/abc123"
    )


def test_sanitize_rejects_conversation_urls():
    assert sanitize_gem_url("https://gemini.google.com/app/xyzConversation") is None
    assert sanitize_gem_url("https://gemini.google.com/gem/abc123/conv456") is None
    assert sanitize_gem_url("https://gemini.google.com/app") is None
    assert sanitize_gem_url("https://example.com/gems/view") is None
    assert sanitize_gem_url("") is None


def test_sanitize_chatgpt_keeps_landing_rejects_conversations():
    assert sanitize_chatgpt_url("https://chatgpt.com/") == "https://chatgpt.com/"
    assert sanitize_chatgpt_url("https://chatgpt.com") == "https://chatgpt.com/"
    assert sanitize_chatgpt_url("https://www.chatgpt.com/") == "https://chatgpt.com/"
    assert sanitize_chatgpt_url("https://chat.openai.com/") == "https://chatgpt.com/"
    assert sanitize_chatgpt_url("https://chatgpt.com/c/abc-uuid") is None
    assert sanitize_chatgpt_url("https://chatgpt.com/g/g-xyz") is None
    assert sanitize_chatgpt_url("https://chatgpt.com/gpts") is None
    assert sanitize_chatgpt_url("https://gemini.google.com/app") is None


def test_save_identity_strips_urls(tmp_path: Path):
    path = tmp_path / ".gem-identity"
    save_identity(
        path,
        {
            "kind": "skill",
            "invoke": "/",
            "url": "https://gemini.google.com/app/secret",
            "conversation_url": "https://gemini.google.com/gem/x/y",
        },
    )
    data = json.loads(path.read_text(encoding="utf-8"))
    assert "url" not in data
    assert "conversation_url" not in data
    assert load_identity(path)["kind"] == "skill"
    assert load_identity(tmp_path / "missing") is None
