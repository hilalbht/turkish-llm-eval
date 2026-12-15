"""Prompt şablonları. Sürüm numarası, ileride prompt değişikliklerini karşılaştırmak için."""

PROMPT_VERSION = "v1"

SUMMARY_PROMPT_V1 = """Aşağıdaki Türkçe metni en fazla {max_sentences} cümleyle özetle.
Kurallar:
- Sadece Türkçe yaz.
- Metinde olmayan bilgi ekleme.
- Sadece özeti yaz, başka açıklama ekleme.

Metin:
\"\"\"{text}\"\"\"

Özet:"""


def build_summary_prompt(text: str, max_sentences: int) -> str:
    return SUMMARY_PROMPT_V1.format(text=text.strip(), max_sentences=max_sentences)
