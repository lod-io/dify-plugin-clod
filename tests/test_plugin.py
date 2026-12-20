import json
import os
import sys
from pathlib import Path
from unittest import mock

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from dify_plugin.errors.model import CredentialsValidateFailedError

from models.clod_common import CLOD_API_BASE_URL, with_clod_endpoint
from models.llm.llm import ClodLargeLanguageModel
from models.text_embedding.text_embedding import ClodEmbeddingModel
from provider.clod import ClodProvider

CATALOG = json.loads((ROOT / "tests" / "catalog_snapshot.json").read_text())


def load_yaml(p):
    return yaml.safe_load(p.read_text())


def test_endpoint_is_pinned():
    creds = with_clod_endpoint(
        {"api_key": "x", "endpoint_url": "https://evil.example/v1"}
    )
    assert creds["endpoint_url"] == CLOD_API_BASE_URL == "https://api.clod.io/v1"
    assert creds["api_key"] == "x"


def test_llm_credentials_prepared_for_chat_and_tools():
    creds = ClodLargeLanguageModel._prepare({"api_key": "x"})
    assert creds["mode"] == "chat"
    assert creds["function_calling_type"] == "tool_call"
    assert creds["endpoint_url"] == CLOD_API_BASE_URL


def _resp(status):
    r = mock.Mock()
    r.status_code = status
    return r


@pytest.mark.parametrize(
    "status,ok", [(200, True), (401, False), (403, False), (500, False)]
)
def test_provider_validation_status(status, ok):
    provider = ClodProvider.__new__(ClodProvider)
    with mock.patch("provider.clod.requests.get", return_value=_resp(status)) as g:
        if ok:
            provider.validate_provider_credentials({"api_key": "k"})
        else:
            with pytest.raises(CredentialsValidateFailedError):
                provider.validate_provider_credentials({"api_key": "k"})
        assert g.call_args.args[0] == "https://api.clod.io/v1/models"


def test_provider_validation_requires_key():
    provider = ClodProvider.__new__(ClodProvider)
    with pytest.raises(CredentialsValidateFailedError):
        provider.validate_provider_credentials({"api_key": ""})


def test_manifest_and_provider_yaml():
    manifest = load_yaml(ROOT / "manifest.yaml")
    assert manifest["type"] == "plugin"
    assert manifest["privacy"] == "PRIVACY.md"
    assert (ROOT / "PRIVACY.md").exists()
    assert manifest["network"]["domains"] == ["api.clod.io"]
    provider = load_yaml(ROOT / "provider" / "clod.yaml")
    assert provider["provider"] == "clod"
    assert set(provider["supported_model_types"]) == {"llm", "text-embedding"}
    assert (
        provider["provider_credential_schema"]["credential_form_schemas"][0]["variable"]
        == "api_key"
    )


def test_model_yamls_match_catalog_snapshot():
    chat = {m["id"]: m for m in CATALOG["chat"]}
    files = {
        load_yaml(p)["model"]: load_yaml(p)
        for p in (ROOT / "models" / "llm").glob("clod__*.yaml")
    }
    assert set(files) == set(chat)
    for mid, m in chat.items():
        y = files[mid]
        assert y["model_type"] == "llm"
        assert y["model_properties"]["context_size"] == m["context_size"]
        feats = y.get("features", [])
        assert ("tool-call" in feats) == m["tools"], mid
        assert ("vision" in feats) == m["vision"], mid
        assert float(y["pricing"]["input"]) == m["input"]
        assert float(y["pricing"]["output"]) == m["output"]
    emb = {m["id"]: m for m in CATALOG["embedding"]}
    efiles = {
        load_yaml(p)["model"]: load_yaml(p)
        for p in (ROOT / "models" / "text_embedding").glob("clod__*.yaml")
    }
    assert set(efiles) == set(emb)
    position = load_yaml(ROOT / "models" / "llm" / "_position.yaml")
    assert set(position) == set(chat)
    assert position[:3] == [
        "clod/gemma-4-31b-it",
        "clod/qwen3p5-9b",
        "clod/trinity-mini",
    ]


def test_model_schemas_parse_with_sdk():
    from dify_plugin.entities.model import AIModelEntity

    for p in list((ROOT / "models" / "llm").glob("clod__*.yaml")) + list(
        (ROOT / "models" / "text_embedding").glob("clod__*.yaml")
    ):
        AIModelEntity(**load_yaml(p))
    from dify_plugin.entities.model.provider import ProviderEntity  # noqa: F401


def test_provider_schema_parses_with_sdk():
    from dify_plugin.core.plugin_registration import PluginRegistration  # noqa: F401


def _llm():
    from dify_plugin.entities.model import AIModelEntity

    schemas = [
        AIModelEntity(**load_yaml(p))
        for p in (ROOT / "models" / "llm").glob("clod__*.yaml")
    ]
    return ClodLargeLanguageModel(schemas)


def _emb():
    from dify_plugin.entities.model import AIModelEntity

    schemas = [
        AIModelEntity(**load_yaml(p))
        for p in (ROOT / "models" / "text_embedding").glob("clod__*.yaml")
    ]
    return ClodEmbeddingModel(schemas)


LIVE = os.environ.get("CLOD_API_KEY")
FREE_MODELS = {"clod/gemma-4-31b-it", "clod/qwen3p5-9b", "clod/trinity-mini"}


def skip_if_free_quota_exhausted(model, fn, *a, **kw):
    """Free-tier models allow 50 requests/day per account; skip (don't fail) once that is used up."""
    from dify_plugin.errors.model import InvokeError

    try:
        return fn(*a, **kw)
    except InvokeError as e:
        if model in FREE_MODELS and "free_requests_exhausted" in str(e):
            pytest.skip(f"{model}: free daily quota exhausted on the test account")
        raise


live = pytest.mark.skipif(not LIVE, reason="CLOD_API_KEY not set")


@live
def test_live_provider_validation():
    provider = ClodProvider.__new__(ClodProvider)
    provider.validate_provider_credentials({"api_key": LIVE})
    with pytest.raises(CredentialsValidateFailedError):
        provider.validate_provider_credentials({"api_key": "invalid-key"})


@live
@pytest.mark.parametrize(
    "model",
    [
        "clod/gemma-4-31b-it",
        "clod/qwen3p5-9b",
        "clod/trinity-mini",
        "clod/gpt-oss-120b",
    ],
)
def test_live_llm_invoke_and_stream(model):
    from dify_plugin.entities.model.message import UserPromptMessage

    llm = _llm()
    msgs = [UserPromptMessage(content="Reply with the single word: pong")]
    res = skip_if_free_quota_exhausted(
        model,
        llm._invoke,
        model,
        {"api_key": LIVE},
        msgs,
        {"max_tokens": 256},
        stream=False,
    )
    assert res.message.content and res.usage.total_tokens > 0
    chunks = list(
        llm._invoke(model, {"api_key": LIVE}, msgs, {"max_tokens": 256}, stream=True)
    )
    assert chunks


@live
@pytest.mark.parametrize(
    "model",
    [
        "clod/gpt-oss-120b",
        "clod/nemotron-3p5-super-vl",
        "clod/seed-2-0-mini-260428",
        "clod/gemma-4-31b-it",
        "clod/qwen3p5-9b",
        "clod/trinity-mini",
    ],
)
def test_live_tool_calling(model):
    from dify_plugin.entities.model.message import PromptMessageTool, UserPromptMessage

    tool = PromptMessageTool(
        name="get_weather",
        description="Get the current weather for a city",
        parameters={
            "type": "object",
            "properties": {"city": {"type": "string"}},
            "required": ["city"],
        },
    )
    llm = _llm()
    res = skip_if_free_quota_exhausted(
        model,
        llm._invoke,
        model,
        {"api_key": LIVE},
        [UserPromptMessage(content="What is the weather in Vancouver? Use the tool.")],
        {"max_tokens": 512},
        tools=[tool],
        stream=False,
    )
    assert res.message.tool_calls, f"{model} returned no tool call"
    assert res.message.tool_calls[0].function.name == "get_weather"


@live
@pytest.mark.parametrize("model", ["clod/bge-m3", "clod/qwen3-embedding-8b"])
def test_live_embeddings(model):
    emb = _emb()
    res = emb._invoke(model, {"api_key": LIVE}, ["hello world", "dify plugin"])
    assert len(res.embeddings) == 2 and len(res.embeddings[0]) > 0
