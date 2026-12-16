"""API davranış testleri (model taklit ediliyor)."""


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_summarize_success(client, sample_text):
    r = client.post("/summarize", json={"text": sample_text})
    assert r.status_code == 200
    body = r.json()
    assert body["summary"] == "Bu sahte bir özettir."
    assert body["model"] == "fake-model"
    assert body["prompt_version"] == "v1"


def test_prompt_contains_text_and_sentence_limit(client, fake_llm, sample_text):
    client.post("/summarize", json={"text": sample_text, "max_sentences": 2})
    assert sample_text in fake_llm.last_prompt
    assert "en fazla 2 cümle" in fake_llm.last_prompt


def test_too_short_text_rejected(client):
    r = client.post("/summarize", json={"text": "Kısa metin."})
    assert r.status_code == 422


def test_whitespace_only_text_rejected(client):
    r = client.post("/summarize", json={"text": " " * 60})
    assert r.status_code == 422


def test_missing_text_rejected(client):
    r = client.post("/summarize", json={})
    assert r.status_code == 422


def test_max_sentences_out_of_range(client, sample_text):
    for value in (0, 11):
        r = client.post("/summarize", json={"text": sample_text, "max_sentences": value})
        assert r.status_code == 422, f"max_sentences={value} reddedilmeliydi"


def test_llm_unreachable_returns_503(client, fake_llm, sample_text):
    fake_llm.fail = True
    r = client.post("/summarize", json={"text": sample_text})
    assert r.status_code == 503


def test_empty_llm_response_returns_502(client, fake_llm, sample_text):
    fake_llm.response = ""
    r = client.post("/summarize", json={"text": sample_text})
    assert r.status_code == 502


def test_default_dependency_is_ollama_client():
    from app.llm import OllamaClient
    from app.main import get_llm

    assert isinstance(get_llm(), OllamaClient)
