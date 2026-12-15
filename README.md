# Turkish LLM Eval

Yerel bir dil modeliyle (Ollama) Türkçe metin özetleyen küçük bir FastAPI servisi ve bu servis için kurulan test/değerlendirme altyapısı.

**Amaç:** Bir LLM uygulamasının hem klasik yazılım testleriyle (API, hata durumları, CI) hem de LLM'e özgü değerlendirmelerle (dil, uzunluk, kaynağa sadakat, regresyon) nasıl test edileceğini göstermek.

> 🚧 Geliştirme aşamasında. İlerleme için [ROADMAP.md](ROADMAP.md) dosyasına bakın.

## Teknolojiler
Python · FastAPI · pytest · Ollama · GitHub Actions

## Kurulum

```bash
git clone https://github.com/hilalbht/turkish-llm-eval.git
cd turkish-llm-eval
python -m venv .venv
# Windows: .venv\Scripts\activate   |   macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

## Testleri çalıştırma

```bash
pytest -v
```

Bu testler gerçek modeli çağırmaz, sahte bir model kullanır. Bu yüzden GPU gerekmez.

## Servisi gerçek modelle çalıştırma

```bash
ollama pull qwen2.5:7b
uvicorn app.main:app --reload
```

Tarayıcıda `http://127.0.0.1:8000/docs` adresini açıp `/summarize` uç noktasını deneyin.

Farklı bir model için: `MODEL_NAME=llama3.1:8b uvicorn app.main:app`

## Proje yapısı

```
app/
  main.py      # FastAPI uç noktaları
  llm.py       # Ollama istemcisi
  prompts.py   # Sürümlü prompt şablonları
tests/
  conftest.py  # Sahte model (FakeLLM) ve ortak ayarlar
  test_api.py  # API davranış testleri
```
