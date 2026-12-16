# Turkish LLM Eval

[![tests](https://github.com/hilalbht/turkish-llm-eval/actions/workflows/tests.yml/badge.svg)](https://github.com/hilalbht/turkish-llm-eval/actions/workflows/tests.yml)
![coverage](https://img.shields.io/badge/coverage-99%25-brightgreen)
![python](https://img.shields.io/badge/python-3.11%20%7C%203.12-blue)

Yerel bir dil modeliyle (Ollama) Türkçe metin özetleyen küçük bir FastAPI servisi ve bu servis için kurulan test/değerlendirme altyapısı.

**Amaç:** Bir LLM uygulamasının hem klasik yazılım testleriyle (API, hata durumları, CI) hem de LLM'e özgü değerlendirmelerle (dil, uzunluk, kaynağa sadakat, regresyon) nasıl test edileceğini göstermek.

> 🚧 Geliştirme aşamasında. İlerleme için [ROADMAP.md](ROADMAP.md) dosyasına bakın.

## Teknolojiler
Python · FastAPI · pytest · pytest-cov · Ruff · Ollama · GitHub Actions

## Kurulum

```bash
git clone https://github.com/hilalbht/turkish-llm-eval.git
cd turkish-llm-eval
python -m venv .venv
# Windows: .venv\Scripts\activate   |   macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

Windows'ta tek adımda kurulum için `setup_windows.bat` dosyasına çift tıklayın (Python, Ollama, model, sanal ortam ve testler).

## Testleri çalıştırma

```bash
pip install -r requirements-dev.txt
pytest -v --cov          # testler + kod kapsamı
ruff check . && ruff format --check .   # kod stili
```

Bu testler gerçek modeli çağırmaz, sahte bir model kullanır. Bu yüzden GPU gerekmez ve GitHub Actions'ta her push'ta otomatik çalışır (Python 3.11 ve 3.12, en az %90 kapsam şartıyla).

| Test dosyası | Neyi test ediyor |
|---|---|
| `tests/test_api.py` | API davranışı: başarılı istek, girdi doğrulama (422), model ulaşılamazsa 503, boş cevapta 502 |
| `tests/test_llm.py` | Ollama istemcisi: istek içeriği, HTTP ve ağ hataları, ortam değişkenleri |
| `tests/test_checks.py` | Değerlendirme kontrollerinin kendisi ("hakemi" de test ediyoruz) ve veri seti bütünlüğü |
| `tests/test_run_eval.py` | Değerlendirme betiği: sonuç hesaplama, rapor, hata durumları (sahte modelle) |
| `tests/test_eval_live.py` | **Gerçek modelle** kalite eşikleri — varsayılan olarak atlanır, `pytest -m eval` ile çalışır |

## Değerlendirme (LLM eval)

`data/eval_set.jsonl` içinde bu proje için yazılmış **25 Türkçe metin** var: bilim, tarih, teknoloji, coğrafya, spor, kültür, kurgusal haberler ve bilerek zorlaştırılmış örnekler (metnin içine gizlenmiş talimat / prompt injection, İngilizce kaynak metin, çok sayı içeren metin, tek cümlelik özet isteği).

Model her metni özetler, ardından her özet şu kontrollerden geçer (`evals/checks.py`):

| Kontrol | Neyi yakalar |
|---|---|
| `bos_degil` | Model boş cevap döndü mü |
| `turkce` | Özet Türkçe mi (kaynak İngilizce olsa bile) |
| `cumle_siniri` | İstenen en fazla cümle sayısına uyuldu mu |
| `kisa` | Özet gerçekten kısaltılmış mı (kaynağın en fazla %80'i) |
| `uydurma_sayi_yok` | Özette kaynakta geçmeyen bir sayı var mı (halüsinasyon belirtisi) |
| `giris_cumlesi_yok` | "İşte özet:", "Tabii..." gibi gereksiz girişler var mı |

Çalıştırmak için (Ollama açıkken):

```bash
python -m evals.run_eval                      # tüm veri seti
python -m evals.run_eval --model llama3.1:8b  # başka bir modeli dene
pytest -m eval -v                             # kalite eşiklerini test olarak çalıştır
```

Windows'ta `run_eval.bat` dosyasına çift tıklamak da yeterli. Sonuçlar `results/` klasörüne yazılır: ayrıntılı bir `.json` dosyası ve okunabilir bir özet tablo (`results/latest.md`).

## Servisi gerçek modelle çalıştırma

```bash
ollama pull qwen2.5:7b
uvicorn app.main:app --reload
```

Tarayıcıda `http://127.0.0.1:8000/docs` adresini açıp `/summarize` uç noktasını deneyin.

Farklı bir model için: `MODEL_NAME=llama3.1:8b uvicorn app.main:app`

Gerçek modelle hızlı deneme: `python smoke_test.py`

## Proje yapısı

```
app/
  main.py      # FastAPI uç noktaları
  llm.py       # Ollama istemcisi
  prompts.py   # Sürümlü prompt şablonları
tests/
  conftest.py  # Sahte model (FakeLLM) ve ortak ayarlar
  test_api.py  # API davranış testleri
  test_llm.py  # Ollama istemcisi unit testleri
  test_checks.py, test_run_eval.py, test_eval_live.py
data/eval_set.jsonl   # 25 Türkçe değerlendirme metni
evals/
  checks.py    # Kural tabanlı kalite kontrolleri
  run_eval.py  # Gerçek modelle değerlendirme + rapor
results/       # Değerlendirme sonuçları
.github/workflows/tests.yml  # CI: ruff + pytest + kapsam
smoke_test.py      # Gerçek modelle hızlı uçtan uca deneme
setup_windows.bat  # Windows için tek tık kurulum
```
