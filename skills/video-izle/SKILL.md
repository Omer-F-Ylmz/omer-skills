---
name: video-izle
description: "Videoyu tümüyle okumadan izle: önce Rust vgoz (paralel kare + sahne/yazı değişimi + altyazı/ASR + OCR + yorumlar + ızgara, ajan yok), gerekirse eski video CLI kademeleri."
---

Videoyu bağlama dökmeden izle: önce `vgoz`; Jev süzgeci/soru gerekirse `video`. Önbellek: `C:\Projeler\.video-cache\<id>\`.

```text
vgoz izle <url|id|yerel-dosya> [--soru "..."]   # → <önbellek>\vgoz\MANIFEST.md
vgoz kare <id> --t 04:39,10:30 [--genislik 1280]  # net kare → net\
video izle <url|id> "<soru>" [-k 3]   # tek soru: ozet+sor+gerekirse kare
video ozet <url|id|playlist>
video sor <id> "<soru>" [-k 5]        # 2 Jev isteği
video suz <id> [--istek-tavan N]      # genel tarama
video kare <id> --t 12:30,14:05 [--pencere 8]   # ± sn, 0 = tek kare
video kare <id> --suzgecten --en-fazla 3        # suz'dan sonra
```

- Okuma: MANIFEST.md → ilgili `izgara_*.jpg` (Read) → gerekirse `vgoz kare`.
- `vgoz izle`: `--yeniden` · `--asr zorla|yok` · `--ocr yok` · `--yorum 0` · `--gpu yok` · `--net` · `--sakla` · `--cerez chrome` (yalnız CC).
- Tarif/keşif öncesi: `jev ilgili "<konu>" C:/Projeler/omer-skills/bilgi`.
- Desktop: `komut(arac="vgoz", args=["izle","<url>"], cwd="C:/Projeler/omer-skills")`; `video` da böyle. 140 sn'yi aşabilecek iş: `python C:/Projeler/omer-skills/tools/vgoz-arac/arka.py <log> vgoz izle <url>`.

## Tuzaklar

- Tam altyazıyı, tüm segmentleri ya da tam kareleri topluca okuma.
- `video kare` için anı önce `sor`/`suz` ile seç.
- `suz` segment başına ücretli istektir (varsayılan tavan segment+10); uzun videoda tavanı kontrol et. `sor`/`suz` TYPESAFE_API_KEY ister.
- Akış URL'sini ya da `akis.url`'yi okuyup yazdırma.
- `video` çıkışı: 1 hata, 2 whisper kurulu değil, 3 altyazı yok → `video --whisper <id>` (yalnız CC, köprüde kapalı).

## Ayrıntı: `references/tam-metin.md`

- vgoz bayrak anlamı, çıktı dosyaları, köprüde görünmezse: `## 0. Önce vgoz (Rust, ajan yok — 9 Ara 2026)`
- `video` kademeleri: `## Kademeler (sırayla, gerektiği kadar)`
- Köprü izinleri, köprü yoksa: `## Desktop'ta cc-kopru koprusu ile`
- Kare seçimi, veri boyu: `## kare nasıl çalışır`
