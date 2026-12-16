# Turkish LLM Eval

[![tests](https://github.com/hilalbht/turkish-llm-eval/actions/workflows/tests.yml/badge.svg)](https://github.com/hilalbht/turkish-llm-eval/actions/workflows/tests.yml)
![coverage](https://img.shields.io/badge/coverage-100%25-brightgreen)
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
.github/workflows/tests.yml  # CI: ruff + pytest + kapsam
smoke_test.py      # Gerçek modelle hızlı uçtan uca deneme
setup_windows.bat  # Windows için tek tık kurulum
```
