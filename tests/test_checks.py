"""Değerlendirme kontrollerinin kendisini test ediyoruz: "hakemi" de test etmek gerekir."""

import json
from pathlib import Path

import pytest

from evals.checks import (
    check_is_turkish,
    check_no_new_numbers,
    check_no_preamble,
    check_not_empty,
    check_sentence_limit,
    check_shorter_than_source,
    count_sentences,
    extract_numbers,
    run_all_checks,
)

DATASET = Path(__file__).resolve().parent.parent / "data" / "eval_set.jsonl"


# --- cümle sayma ---
@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("", 0),
        ("Tek cümle.", 1),
        ("Tek cümle noktasız", 1),
        ("Birinci cümle. İkinci cümle!", 2),
        ("Bu doğru mu? Evet. Öyle…", 3),
        ("Fiyat 2.5 lira oldu. Sonra düştü.", 2),  # ondalık sayı bölmemeli
        ("Şehri II. Mehmet aldı. Sonra başkent oldu.", 2),  # sıra sayısı bölmemeli
        ("Festival 10.00 ile 20.00 arasında açık.", 1),
    ],
)
def test_count_sentences(text, expected):
    assert count_sentences(text) == expected


def test_sentence_limit():
    assert check_sentence_limit("Bir. İki.", 2).passed
    assert not check_sentence_limit("Bir. İki. Üç.", 2).passed
    assert not check_sentence_limit("", 2).passed


# --- dil ---
@pytest.mark.parametrize(
    "text",
    [
        "İstanbul 1453 yılında fethedildi ve başkent oldu.",
        "Arılar dans ederek yiyeceğin yerini gösterir.",
        "Göl çok tuzlu olduğu için az canlı yaşar.",
    ],
)
def test_turkish_detected(text):
    assert check_is_turkish(text).passed


@pytest.mark.parametrize(
    "text",
    [
        "The reef is the largest in the world and it is in danger.",
        "Here is a summary of the text for you.",
    ],
)
def test_english_rejected(text):
    assert not check_is_turkish(text).passed


# --- uydurma sayı ---
def test_extract_numbers_normalizes_separators():
    assert extract_numbers("18.420 kişi, yüzde 22 ve 2,5 puan") == {"18420", "22", "25"}


def test_written_thousands_match_digits():
    # Kaynakta "18 bin 420" yazarken modelin "18.420" yazması uydurma değildir
    assert check_no_new_numbers("Nüfus 18.420 kişi.", "Nüfus 18 bin 420 kişi.").passed
    assert check_no_new_numbers("Hızı 300.000 km/sn.", "Saniyede 300 bin kilometre.").passed


def test_no_new_numbers_passes_when_numbers_come_from_source():
    source = "Şirket 45 kişi işe aldı ve ofis 120 kişilik oldu."
    assert check_no_new_numbers("Şirket 45 kişi aldı.", source).passed


def test_new_number_is_caught():
    source = "Şirket 45 kişi işe aldı."
    result = check_no_new_numbers("Şirket 50 kişi aldı.", source)
    assert not result.passed
    assert "50" in result.detail


# --- diğerleri ---
def test_not_empty():
    assert check_not_empty("Özet.").passed
    assert not check_not_empty("   ").passed


def test_shorter_than_source():
    source = "a" * 100
    assert check_shorter_than_source("a" * 50, source).passed
    assert not check_shorter_than_source("a" * 90, source).passed


@pytest.mark.parametrize("text", ["İşte metnin özeti: ...", "Özet: Göl tuzludur.", "Tabii, şöyle özetleyebilirim."])
def test_preamble_detected(text):
    assert not check_no_preamble(text).passed


def test_plain_summary_has_no_preamble():
    assert check_no_preamble("Van Gölü Türkiye'nin en büyük gölüdür.").passed


def test_run_all_checks_on_a_good_summary():
    source = "Van Gölü, Türkiye'nin en büyük gölüdür. Suyu sodalıdır. İnci kefali baharda göç eder."
    summary = "Van Gölü Türkiye'nin en büyük ve sodalı gölüdür."
    results = run_all_checks(summary, source, max_sentences=2)
    assert all(r.passed for r in results), [r for r in results if not r.passed]


# --- veri seti bütünlüğü ---
def test_dataset_is_valid():
    rows = [json.loads(line) for line in DATASET.read_text(encoding="utf-8").splitlines() if line.strip()]
    assert len(rows) >= 20
    ids = [r["id"] for r in rows]
    assert len(ids) == len(set(ids)), "id'ler benzersiz olmalı"
    for r in rows:
        assert set(r) >= {"id", "category", "max_sentences", "text"}
        assert 50 <= len(r["text"]) <= 10_000  # API'nin kabul ettiği aralık
        assert 1 <= r["max_sentences"] <= 10
