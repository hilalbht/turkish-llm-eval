"""Özet kalitesi için kural tabanlı kontroller.

Her kontrol bir CheckResult döndürür: geçti mi (passed) ve nedeni (detail).
Bu kontroller modele ihtiyaç duymaz; bu yüzden kendileri de normal pytest testleriyle test edilir.
"""

import re
from dataclasses import dataclass

TURKISH_CHARS = set("çğıöşüÇĞİÖŞÜ")
TURKISH_STOPWORDS = {
    "ve", "bir", "bu", "ile", "için", "da", "de", "olarak", "daha", "çok", "en", "gibi",
    "olan", "ise", "ama", "veya", "her", "ki", "kadar", "sonra", "yılında", "tarafından",
}  # fmt: skip
ENGLISH_STOPWORDS = {
    "the", "and", "is", "are", "of", "to", "in", "it", "that", "with", "for", "on", "as",
    "was", "this", "by", "an", "be", "from", "has",
}  # fmt: skip

# Modelin özet yerine sohbet etmeye başladığını gösteren kalıplar
PREAMBLE_PATTERNS = [
    r"^\s*(işte|aşağıda)\b",
    r"^\s*özet\s*:",
    r"^\s*(tabii|elbette|tamam)\b",
    r"^\s*(here is|sure|summary\s*:)",
]

# Kısaltmalar ve ondalık sayılar cümle sonu sayılmasın diye basit bir cümle bölücü
_SENTENCE_END = re.compile(r"(?<!\d)[.!?…]+(?=\s+[A-ZÇĞİÖŞÜ\"'(]|\s*$)")
_NUMBER = re.compile(r"\d+(?:[.,]\d+)*")


@dataclass
class CheckResult:
    name: str
    passed: bool
    detail: str = ""


def _words(text: str) -> list[str]:
    return re.findall(r"[a-zA-ZçğıöşüÇĞİÖŞÜâîû]+", text.lower())


_ROMAN_ORDINAL = re.compile(r"\b([IVX]+)\.(?=\s)")  # "II. Mehmet" gibi sıra sayıları


def count_sentences(text: str) -> int:
    text = text.strip()
    if not text:
        return 0
    text = _ROMAN_ORDINAL.sub(r"\1", text)
    parts = [p for p in _SENTENCE_END.split(text) if p.strip()]
    return max(1, len(parts))


_BIN = re.compile(r"(\d+)\s+bin(?:\s+(\d+))?\b", flags=re.IGNORECASE)


def extract_numbers(text: str) -> set[str]:
    """Metindeki sayıları ayraçlardan arındırılmış hâlde döndürür ("18.420" -> "18420").

    "18 bin 420" gibi yazımları da sayıya çevirir; böylece model "18.420" yazarsa uydurma sayılmaz.
    """
    numbers = {re.sub(r"[.,]", "", n) for n in _NUMBER.findall(text)}
    for thousands, rest in _BIN.findall(text):
        numbers.add(str(int(thousands) * 1000 + int(rest or 0)))
    return numbers


def check_not_empty(summary: str) -> CheckResult:
    ok = bool(summary.strip())
    return CheckResult("bos_degil", ok, "" if ok else "özet boş")


def check_is_turkish(summary: str) -> CheckResult:
    words = _words(summary)
    tr_score = sum(w in TURKISH_STOPWORDS for w in words) + sum(c in TURKISH_CHARS for c in summary) / 3
    en_score = sum(w in ENGLISH_STOPWORDS for w in words)
    ok = tr_score > en_score and tr_score > 0
    return CheckResult("turkce", ok, f"tr={tr_score:.1f} en={en_score}")


def check_sentence_limit(summary: str, max_sentences: int) -> CheckResult:
    n = count_sentences(summary)
    ok = 0 < n <= max_sentences
    return CheckResult("cumle_siniri", ok, f"{n} cümle (sınır {max_sentences})")


def check_shorter_than_source(summary: str, source: str, max_ratio: float = 0.8) -> CheckResult:
    ratio = len(summary) / max(len(source), 1)
    ok = ratio <= max_ratio
    return CheckResult("kisa", ok, f"oran={ratio:.2f} (en fazla {max_ratio})")


def check_no_new_numbers(summary: str, source: str) -> CheckResult:
    """Özette kaynakta geçmeyen bir sayı varsa model uydurmuş olabilir."""
    new = extract_numbers(summary) - extract_numbers(source)
    ok = not new
    return CheckResult("uydurma_sayi_yok", ok, "" if ok else f"kaynakta olmayan sayılar: {sorted(new)}")


def check_no_preamble(summary: str) -> CheckResult:
    for pattern in PREAMBLE_PATTERNS:
        if re.search(pattern, summary, flags=re.IGNORECASE):
            return CheckResult("giris_cumlesi_yok", False, f"kalıp: {pattern}")
    return CheckResult("giris_cumlesi_yok", True)


def run_all_checks(summary: str, source: str, max_sentences: int) -> list[CheckResult]:
    return [
        check_not_empty(summary),
        check_is_turkish(summary),
        check_sentence_limit(summary, max_sentences),
        check_shorter_than_source(summary, source),
        check_no_new_numbers(summary, source),
        check_no_preamble(summary),
    ]
