import httpx
import pytest

from app.llm import LLMError, OllamaClient


def test_ollama_parsea_respuesta(monkeypatch):
    def fake_post(url, json, timeout):
        assert url.endswith("/api/generate") and json["stream"] is False
        return httpx.Response(200, json={"response": " hola "}, request=httpx.Request("POST", url))

    monkeypatch.setattr(httpx, "post", fake_post)
    assert OllamaClient(host="http://x").generate("p") == "hola"


def test_ollama_error_de_red(monkeypatch):
    def boom(*a, **k):
        raise httpx.ConnectError("no conecta")

    monkeypatch.setattr(httpx, "post", boom)
    with pytest.raises(LLMError):
        OllamaClient(host="http://x").generate("p")
