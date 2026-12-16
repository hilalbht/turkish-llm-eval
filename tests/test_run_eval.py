"""Değerlendirme betiğinin mantığını sahte modelle test ediyoruz (gerçek model CI'da yok)."""

import json

import pytest

from app.main import app, get_llm
from evals.run_eval import DEFAULT_DATASET, evaluate, load_dataset, summarize_results, to_markdown

ROWS = [
    {"id": "a", "category": "test", "max_sentences": 2, "text": "Van Gölü Türkiye'nin en büyük gölüdür. " * 3},
    {"id": "b", "category": "test", "max_sentences": 1, "text": "Şirket 45 kişiyi işe aldı ve büyüdü. " * 3},
]


@pytest.fixture
def use_fake(fake_llm):
    app.dependency_overrides[get_llm] = lambda: fake_llm
    yield fake_llm
    app.dependency_overrides.clear()


def test_dataset_loads():
    assert len(load_dataset(DEFAULT_DATASET)) >= 20


def test_good_summaries_pass(use_fake):
    use_fake.response = "Kısa ve doğru bir özettir."
    run = evaluate(ROWS)
    stats = summarize_results(run)
    assert stats["total"] == 2
    assert stats["fully_passed"] == 2
    assert stats["http_errors"] == 0
    assert stats["per_check"]["turkce"] == {"passed": 2, "total": 2}


def test_bad_summaries_are_reported(use_fake):
    # İngilizce ve uydurma sayı içeren bir "özet"
    use_fake.response = "Here is the summary: the company hired 99 people."
    run = evaluate(ROWS)
    stats = summarize_results(run)
    assert stats["fully_passed"] == 0
    md = to_markdown(run, stats)
    assert "Kalan örnekler" in md
    assert "99" in md


def test_http_errors_are_counted(use_fake):
    use_fake.fail = True
    run = evaluate(ROWS)
    stats = summarize_results(run)
    assert stats["http_errors"] == 2
    assert "HTTP 503" in to_markdown(run, stats)


def test_main_writes_result_files(use_fake, tmp_path, monkeypatch):
    from evals import run_eval

    dataset = tmp_path / "set.jsonl"
    dataset.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in ROWS), encoding="utf-8")
    monkeypatch.setattr(run_eval, "RESULTS_DIR", tmp_path / "results")
    monkeypatch.setattr("sys.argv", ["run_eval", "--dataset", str(dataset), "--limit", "1", "--model", "x:1b"])

    run_eval.main()

    files = sorted(p.name for p in (tmp_path / "results").iterdir())
    assert "latest.md" in files
    assert any(f.endswith("_fake-model_v1.json") for f in files)
