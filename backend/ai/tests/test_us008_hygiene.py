"""
Tests for US-008: Foundation code hygiene and D-29/D-35 settings alignment.

Covers:
- TC-008-01: get_provider("assistant_reply").complete_text(...) uses assistant_reply.json
- TC-008-02: FrontierProvider.embed() reads and sends settings.LLM_FRONTIER_EMBED_MODEL
- TC-008-03: get_provider() honors Django settings only with zero os.environ reads
- TC-008-04: Zero legacy pen-answer occurrences and frontend/src/hooks/ removed
"""

import ast
import json
from pathlib import Path

import respx
from django.conf import settings as django_settings
from django.test import override_settings

import ai.providers as providers_module
from ai.providers import FakeProvider, FrontierProvider, LocalProvider, get_provider

BACKEND_DIR = Path(__file__).resolve().parent.parent.parent
REPO_DIR = BACKEND_DIR.parent
FRONTEND_DIR = REPO_DIR / "frontend"
FIXTURES_DIR = Path(__file__).resolve().parent.parent / "fixtures"


def test_tc_008_01_assistant_reply_fake_fixture():
    """
    TC-008-01: get_provider("assistant_reply").complete_text(...) with fake provider
    returns "Fake assistant reply." from assistant_reply.json, and
    AI_FEATURE_ASSISTANT_REPLY_PROVIDER routes the feature.
    """
    assert hasattr(django_settings, "AI_FEATURE_ASSISTANT_REPLY_PROVIDER")
    fixture_path = FIXTURES_DIR / "assistant_reply.json"
    assert fixture_path.is_file()
    fixture_data = json.loads(fixture_path.read_text(encoding="utf-8"))
    assert fixture_data == {"text": "Fake assistant reply.", "confidence": "High"}

    with override_settings(LLM_PROVIDER="fake", AI_FEATURE_ASSISTANT_REPLY_PROVIDER=None):
        provider = get_provider("assistant_reply")
        assert isinstance(provider, FakeProvider)
        result = provider.complete_text(
            system="You are an engineering assistant.",
            prompt="What tolerance applies here?",
            feature="assistant_reply",
        )
        assert result.text == "Fake assistant reply."
        assert result.data is None
        assert result.model == "fake"

    with override_settings(LLM_PROVIDER="fake", AI_FEATURE_ASSISTANT_REPLY_PROVIDER="local"):
        assert isinstance(get_provider("assistant_reply"), LocalProvider)


@respx.mock
def test_tc_008_02_frontier_embed_uses_embed_model_setting():
    """
    TC-008-02: FrontierProvider.embed() reads and sends settings.LLM_FRONTIER_EMBED_MODEL,
    defaulting to "text-embedding-3-large" and honoring overrides.
    """
    assert django_settings.LLM_FRONTIER_EMBED_MODEL == "text-embedding-3-large"

    route = respx.post("https://api.openai.com/v1/embeddings").respond(
        200,
        json={"data": [{"embedding": [0.1, 0.2, 0.3], "index": 0}]},
    )

    with override_settings(
        LLM_PROVIDER="frontier",
        LLM_FRONTIER_BASE_URL="https://api.openai.com/v1",
        LLM_FRONTIER_API_KEY="test-sk",
        LLM_FRONTIER_API_STYLE="openai",
        LLM_FRONTIER_MODEL="gpt-4o",
    ):
        provider = FrontierProvider()
        vectors = provider.embed(texts=["default embedding"], feature="reference_embed")
        assert vectors == [[0.1, 0.2, 0.3]]
        payload = json.loads(route.calls[-1].request.content.decode("utf-8"))
        assert payload["model"] == "text-embedding-3-large"

    with override_settings(
        LLM_PROVIDER="frontier",
        LLM_FRONTIER_BASE_URL="https://api.openai.com/v1",
        LLM_FRONTIER_API_KEY="test-sk",
        LLM_FRONTIER_API_STYLE="openai",
        LLM_FRONTIER_MODEL="gpt-4o",
        LLM_FRONTIER_EMBED_MODEL="text-embedding-3-small",
    ):
        provider = FrontierProvider()
        vectors = provider.embed(texts=["custom embedding"], feature="reference_embed")
        assert vectors == [[0.1, 0.2, 0.3]]
        payload = json.loads(route.calls[-1].request.content.decode("utf-8"))
        assert payload["model"] == "text-embedding-3-small"


def test_tc_008_03_get_provider_honors_django_settings_only(monkeypatch):
    """
    TC-008-03: get_provider() honors Django settings only under override_settings
    even when os.environ differs, with zero os.environ reads in ai/providers/__init__.py.
    """
    monkeypatch.setenv("LLM_PROVIDER", "local")
    monkeypatch.setenv("AI_FEATURE_ASSISTANT_REPLY_PROVIDER", "frontier")

    with override_settings(LLM_PROVIDER="fake", AI_FEATURE_ASSISTANT_REPLY_PROVIDER=None):
        assert isinstance(get_provider("assistant_reply"), FakeProvider)

    with override_settings(LLM_PROVIDER="fake", AI_FEATURE_ASSISTANT_REPLY_PROVIDER="local"):
        assert isinstance(get_provider("assistant_reply"), LocalProvider)

    with override_settings(LLM_PROVIDER=None, AI_FEATURE_ASSISTANT_REPLY_PROVIDER=None):
        assert isinstance(get_provider("assistant_reply"), FakeProvider)

    init_source = Path(providers_module.__file__).read_text(encoding="utf-8")
    tree = ast.parse(init_source)
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            assert all(alias.name != "os" for alias in node.names)
        if isinstance(node, ast.ImportFrom):
            assert node.module != "os"
        if isinstance(node, ast.Attribute) and node.attr == "environ":
            raise AssertionError("os.environ must not be accessed in ai/providers/__init__.py")


def test_tc_008_04_hygiene_no_legacy_names_and_no_unused_hooks():
    """
    TC-008-04: Zero occurrences of the legacy pen answer identifier remain in backend/ or
    frontend/, the legacy fixture is removed, and frontend/src/hooks/ is removed.
    """
    legacy_lower = "pen" + "_answer"
    legacy_upper = "PEN" + "_ANSWER"
    skip_dirs = {".venv", "node_modules", "__pycache__", "dist", ".pytest_cache", ".ruff_cache"}

    matches: list[str] = []
    for root_dir in (BACKEND_DIR, FRONTEND_DIR):
        for path in root_dir.rglob("*"):
            if not path.is_file():
                continue
            if any(part in skip_dirs for part in path.parts):
                continue
            try:
                content = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            if legacy_lower in content or legacy_upper in content:
                matches.append(str(path.relative_to(REPO_DIR)))

    assert matches == []
    assert not (FIXTURES_DIR / f"{legacy_lower}.json").exists()
    assert not (FRONTEND_DIR / "src" / "hooks").exists()
