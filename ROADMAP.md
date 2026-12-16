# Yol Haritası

Haftada ~4-5 saat çalışmaya göre planlandı. Her haftanın sonunda GitHub'a çalışan bir sürüm gönderilir.

## Hafta 1 — Kurulum ve çalışan ilk servis
- [x] Python 3.11+, Git ve VS Code kurulu olsun
- [x] Ollama'yı kur, 7-8B boyutunda bir model indir (ör. `ollama pull qwen2.5:7b`)
- [x] Repoyu GitHub'da oluştur, bu dosyaları gönder
- [x] Sanal ortam kur, `pip install -r requirements.txt`
- [x] `pytest` ile 9 testin geçtiğini gör
- [ ] Servisi çalıştırıp `/docs` sayfasından gerçek modelle bir özet al

## Hafta 2 — API testleri ve CI
- [x] GitHub Actions: her push'ta testler otomatik koşsun (CI'da GPU yok, sahte model kullanılır)
- [x] Kod kapsamı (pytest-cov, en az %90 şartı) ve README'ye rozet
- [x] Ollama istemcisi için ayrı unit testler (zaman aşımı, bozuk JSON vb.)
- [x] Kod stili kontrolü (ruff)

## Hafta 3 — Değerlendirme veri seti ve kural tabanlı kontroller
- [x] 25 Türkçe metinden oluşan veri seti (bilim, tarih, teknoloji, kurgusal haber, zor durumlar)
- [x] Gerçek modelle çalışan "eval" testleri (`pytest -m eval`):
  - Özet Türkçe mi? (dil tespiti)
  - Cümle sayısı sınırına uyuyor mu?
  - Özet metinden kısa mı?
  - Metinde olmayan sayılar/isimler uyduruluyor mu?
- [x] Sonuçları JSON + Markdown rapor olarak kaydet
- [ ] Değerlendirmeyi gerçek modelle çalıştır, ilk sonuçları `results/` içine ekle

## Hafta 4 — LLM-as-judge ve regresyon
- [ ] Yerel bir modelle "hakem" kurulumu: özet kaynağa sadık mı, önemli bilgiyi kapsıyor mu? (1-5 puan)
- [ ] promptfoo veya DeepEval ile aynı testleri tanımla
- [ ] Prompt v1 ile v2'yi (ya da iki modeli) karşılaştır, sonuç tablosu çıkar
- [ ] Puan belirli bir eşiğin altına düşerse test başarısız olsun (regresyon)

## Hafta 5 — Cilalama
- [ ] README: mimari şema, sonuç tablosu, nasıl çalıştırılır, öğrendiklerim
- [ ] İngilizce README
- [ ] Kısa demo GIF'i
- [ ] CV ve LinkedIn için 2-3 satırlık proje açıklaması
