"""Gerçek modelle kalite testi. Varsayılan olarak ÇALIŞMAZ (CI'da model yok).

Çalıştırmak için (Ollama açıkken):  pytest -m eval -v
"""

import os

import httpx
import pytest

from evals.run_eval import DEFAULT_DATASET, evaluate, load_dataset, summarize_results

# Her kontrol için kabul edilen en düşük başarı oranı. Kalite bunun altına düşerse test kırmızı olur.
MIN_PASS_RATE = {
    "bos_degil": 1.0,
    "turkce": 0.9,
    "cumle_siniri": 0.8,
    "kisa": 0.9,
    "uydurma_sayi_yok": 0.9,
    "giris_cumlesi_yok": 0.9,
}


def _ollama_is_up() -> bool:
    try:
        httpx.get(os.getenv("OLLAMA_URL", "http://localhost:11434"), timeout=2)
        return True
    except httpx.HTTPError:
        return False


@pytest.mark.eval
def test_summary_quality_meets_thresholds():
    if not _ollama_is_up():
        pytest.skip("Ollama çalışmıyor")

    stats = summarize_results(evaluate(load_dataset(DEFAULT_DATASET)))
    assert stats["http_errors"] == 0

    failures = []
    for name, minimum in MIN_PASS_RATE.items():
        s = stats["per_check"][name]
        rate = s["passed"] / s["total"]
        if rate < minimum:
            failures.append(f"{name}: {rate:.0%} (en az {minimum:.0%})")
    assert not failures, "Kalite eşiğin altında: " + "; ".join(failures)
