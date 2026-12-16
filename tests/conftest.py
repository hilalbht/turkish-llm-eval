"""Ortak test ayarları.

Testlerde gerçek modeli çağırmıyoruz: FakeLLM ile modeli taklit ediyoruz (mock).
Böylece testler GPU olmadan, saniyeler içinde ve her seferinde aynı sonuçla çalışır.
"""

import pytest
from fastapi.testclient import TestClient

from app.llm import LLMError
from app.main import app, get_llm


class FakeLLM:
    def __init__(self, response: str = "Bu sahte bir özettir.", fail: bool = False):
        self.model = "fake-model"
        self.response = response
        self.fail = fail
        self.last_prompt = None

    def generate(self, prompt: str) -> str:
        self.last_prompt = prompt
        if self.fail:
            raise LLMError("bağlantı hatası")
        return self.response


@pytest.fixture
def fake_llm():
    return FakeLLM()


@pytest.fixture
def client(fake_llm):
    app.dependency_overrides[get_llm] = lambda: fake_llm
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def sample_text():
    return (
        "İstanbul Boğazı, Karadeniz ile Marmara Denizi'ni birbirine bağlayan doğal bir su yoludur. "
        "Yaklaşık otuz kilometre uzunluğundaki boğaz, Avrupa ile Asya kıtalarını birbirinden ayırır. "
        "Tarih boyunca ticaret ve askeri açıdan büyük önem taşımıştır."
    )
