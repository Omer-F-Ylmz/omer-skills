---
name: animasyon-atolyesi
description: Hazır, ölçülmüş animasyon tarifleri — web giriş/scroll, sayfa geçişi, Three.js parçacık, Blender patlatılmış görünüm + GLB, ffmpeg intro videosu, hazır aday ↔ bizimki yan yana çekim+ölçü; sıfırdan yazmak yerine kopyala-uyarla, headless ölç.
---

# Animasyon atölyesi

Hazır tarifi tek komutla uyarla + ölç. Tarif dosyasını okuma, elle düzenleme; ayarlar burada. `<S>` = bu skill'in klasörü.

## Üret + ölç (tek Bash çağrısı)

**HTML:** `python <S>/uyarla.py <tarif.html> <hedef.html> '<ayar json>'` (yalnız değişen anahtarlar; sözlük birleşir, liste yerine geçer)
- `giris-scroll.html` (hero, scroll, ilerleme çubuğu): `renk{zemin,murekkep,soluk,yuzey,vurgu}`, `sure`, `gecikme`, `egri`, `metin{baslik,alt,cta,bolumler:[{baslik,metin}]}`. Varsayılan 900ms/120ms sınırı aşar; `"sure":"600ms","gecikme":"80ms"` ver.
- `sayfa-gecisi.html` (liste ↔ detay morfu): aynı `renk`, `sure`, `gecikme`, `egri`; `metin{baslik,alt,geri}`, `kartlar:[{ad,ozet,renk:[a,b],metin}]`
- `parcacik-three.html` (WebGL, three CDN): `sayi`, `renkA`, `renkB`, `arka`, `hiz`, `cekim`, `boyut`, `metin{baslik,alt,cta}`

**Patlatılmış görünüm + GLB:** `"<blender.exe>" -b --factory-startup --python <S>/tarifler/blender_patlat.py -- --cikti <k> [--blend <dosya>] [--kare 72 --bosluk 0.06 --fps 24 --render 4 --cozunurluk 384] && python <S>/olc.py <k>/telve_anim.glb`
`--blend` dosyasında parça mesh adları `GEO-` ile başlamalı; `--blend` yoksa örnek kahve makinesi çıkar.

**Intro mp4:** `python <S>/tarifler/video_intro.py --baslik … --alt … --cikti x.mp4 [--sure 4 --en 1280 --boy 720 --fps 30 --renk1 --renk2 --vurgu --font] && python <S>/olc.py x.mp4`

## Kabul (JSON)

- html: `fps` ≥55 (WebGL ≥30), `konsol_hata` 0, `reduced_motion` true, `duzen_animasyonu` false, `hareket` >0
- mp4: en/boy/fps/süre istenen, `dolu` true
- glb: `animasyon` ≥1, `mesh` beklenen sayıda

Geçtiyse bitti; kareye bakma. Geçmediyse ilgili ayarı değiştirip yeniden koş, ancak o zaman `<hedef>-kare/` PNG'sine bak.

## Kurallar

- Yalnız `transform`/`opacity` animasyonu; reduced-motion'da hareket kapanır, içerik görünür kalır.
- Giriş ≤600 ms, kademe ≤80 ms; LCP öğesi opacity 0'dan geç başlamaz.
- Pencere açma (`start`, `os.startfile`, `webbrowser` yok); Blender yalnız `-b`.

## Koşullu

- Hazır aday ↔ bizimki kıyası (`yan_yana.mjs`): önce `references/tam-metin.md` içinde `## Hazır-önce yan yana deneme (TELVE-HAZIR-1)` bölümünü oku (komut, sayfa sözleşmesi, lisans kapısı, karar).
- Poz/hareket yakalama (lisanslar, klon yolu): aynı dosyada `## Kurallar`.
- Model/doku/HDR bulma: blender-uretim skill'i, `varlik_getir.py`, `duzenle_b.py`.
- Tarif yetmezse ayrı skill'ler: çok sahneli/verili video → Remotion/hyperframes; karmaşık zaman çizelgesi → GSAP; 3D sahne kurgusu → Theatre.js.
