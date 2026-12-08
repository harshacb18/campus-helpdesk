import sys
from types import SimpleNamespace

from integrations import llm


class FakeLLM:
    def __init__(self, **kwargs):
        self.kwargs = kwargs


def test_langchain_factory_uses_configured_groq_model_and_key(monkeypatch):
    api_key = object()
    monkeypatch.setattr(llm, "GROQ_MODEL", "openai/gpt-oss-120b")
    monkeypatch.setattr(llm, "require_groq_api_key", lambda: api_key)
    monkeypatch.setitem(
        sys.modules,
        "langchain_groq",
        SimpleNamespace(ChatGroq=FakeLLM),
    )

    client = llm.create_langchain_groq_llm(temperature=0)

    assert client.kwargs == {
        "model": "openai/gpt-oss-120b",
        "api_key": api_key,
        "temperature": 0,
    }


def test_crewai_factory_uses_groq_provider_and_configured_model(monkeypatch):
    api_key = object()
    monkeypatch.setattr(llm, "GROQ_MODEL", "openai/gpt-oss-120b")
    monkeypatch.setattr(llm, "require_groq_api_key", lambda: api_key)
    monkeypatch.setitem(sys.modules, "crewai", SimpleNamespace(LLM=FakeLLM))

    client = llm.create_crewai_groq_llm()

    assert client.kwargs == {
        "model": "groq/openai/gpt-oss-120b",
        "api_key": api_key,
    }
