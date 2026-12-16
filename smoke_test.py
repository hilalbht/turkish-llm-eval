"""Gerçek modelle hızlı bir deneme: servisi uçtan uca çalıştırır ve bir özet yazdırır.

Kullanım: python smoke_test.py   (Ollama açık ve model indirilmiş olmalı)
"""

import time

from fastapi.testclient import TestClient

from app.main import app

METIN = (
    "İstanbul Boğazı, Karadeniz ile Marmara Denizi'ni birbirine bağlayan doğal bir su yoludur. "
    "Yaklaşık otuz kilometre uzunluğundaki boğaz, Avrupa ile Asya kıtalarını birbirinden ayırır. "
    "Tarih boyunca ticaret ve askeri açıdan büyük önem taşımıştır. Bugün her yıl on binlerce gemi "
    "boğazdan geçmektedir ve kıyılarındaki yalılar şehrin simgeleri arasında yer alır."
)

if __name__ == "__main__":
    client = TestClient(app)
    start = time.time()
    r = client.post("/summarize", json={"text": METIN, "max_sentences": 2})
    print(f"\nDurum kodu: {r.status_code}  ({time.time() - start:.1f} sn)")
    print(r.json())
