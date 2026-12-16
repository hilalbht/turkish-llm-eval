"""OllamaClient unit testleri.

Gerçek Ollama sunucusuna istek atılmaz: httpx.post fonksiyonunu sahtesiyle değiştiriyoruz (monkeypatch).
"""

import httpx
import pytest

from app import llm
from app.llm import LLMError, OllamaClient

FAKE_REQUEST = httpx.Request("POST", "http://test/api/generate")


def make_response(status_code=200, json_body=None):
    return httpx.Response(status_code, json=json_body or {}, request=FAKE_REQUEST)


@pytest.fixture
def captured(monkeypatch):
    """httpx.post'u taklit eder, gönderilen isteği kaydeder."""
    calls = {}

    def fake_post(url, json, timeout):
        calls["url"] = url
        calls["json"] = json
        calls["timeout"] = timeout
        return calls.get("response", make_response(json_body={"response": "  Özet.  "}))

    monkeypatch.setattr(llm.httpx, "post", fake_post)
    return calls


def test_generate_returns_stripped_text(captured):
    client = OllamaClient(base_url="http://test", model="m")
    assert client.generate("merhaba") == "Özet."


def test_request_payload_is_correct(captured):
    client = OllamaClient(base_url="http://test/", model="qwen-test", timeout=5)
    client.generate("bir prompt")

    assert captured["url"] == "http://test/api/generate"  # sondaki / temizlenmiş olmalı
    assert captured["json"]["model"] == "qwen-test"
    assert captured["json"]["prompt"] == "bir prompt"
    assert captured["json"]["stream"] is False
    assert captured["json"]["options"]["temperature"] == 0
    assert captured["timeout"] == 5


def test_missing_response_field_returns_empty_string(captured):
    captured["response"] = make_response(json_body={"done": True})
    assert OllamaClient(base_url="http://test").generate("x") == ""


@pytest.mark.parametrize("status", [404, 500, 503])
def test_http_error_raises_llm_error(captured, status):
    captured["response"] = make_response(status_code=status, json_body={"error": "hata"})
    with pytest.raises(LLMError):
        OllamaClient(base_url="http://test").generate("x")


@pytest.mark.parametrize(
    "exc",
    [httpx.ConnectError("bağlanamadı"), httpx.ReadTimeout("zaman aşımı")],
)
def test_network_errors_raise_llm_error(monkeypatch, exc):
    def failing_post(*args, **kwargs):
        raise exc

    monkeypatch.setattr(llm.httpx, "post", failing_post)
    with pytest.raises(LLMError):
        OllamaClient(base_url="http://test").generate("x")


def test_defaults_without_env(monkeypatch):
    monkeypatch.delenv("OLLAMA_URL", raising=False)
    monkeypatch.delenv("MODEL_NAME", raising=False)
    client = OllamaClient()
    assert client.base_url == llm.DEFAULT_URL
    assert client.model == llm.DEFAULT_MODEL


def test_env_variables_override_defaults(monkeypatch):
    monkeypatch.setenv("OLLAMA_URL", "http://env-host:1234/")
    monkeypatch.setenv("MODEL_NAME", "env-model")
    client = OllamaClient()
    assert client.base_url == "http://env-host:1234"
    assert client.model == "env-model"


def test_explicit_args_win_over_env(monkeypatch):
    monkeypatch.setenv("MODEL_NAME", "env-model")
    assert OllamaClient(model="explicit").model == "explicit"
