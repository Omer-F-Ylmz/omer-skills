# H3 + TRELLIS.2 kullanim (RTX 4070 Ti 12 GB; 19 Kas olcumleri)

## VARSAYILAN YOLLAR
1. **Kravat / yassi urun -> 10 sn 2K video (TEK KOMUT, ~52 s, bos makinede):**
   `python tools\foto_video.py <foto.png> <cikis_klasoru>` -> `<cikis>\turntable.mp4` (1152x2048, 240 kare, 24 fps).
   Varsayilanlar (kodda, foto_video.py): SIMETRIK=1 WAVEA=0.001 EDGECOL=0.15 (tur 40; 0.05 ince kalkiyordu) SHEENW=0.3 SPECL=0.1 ROUGH=0.75 TEXFIX=3 DOTK=0.4 DEDUP=1 EEVEE ornek 4.
   Ornek cikti: `rapor\hiz-h3\son\kravat_10s.mp4`. Kalite: Desktop ~65/100 (tur 41); bagimsiz hakem OLCULEMEDI (ucretsiz kota 429).
2. **Altin / metal -> video (T2 + Blender):** GLB `C:\AI\ComfyUI-T2\output\hiz-t2\<ad>_Textured_*.glb`; render `set ALTIN=1 DEDUP=2 VOX=0.003 SMIT=50` + `blender -b -P tools\blender_turntable5.py -- <glb> <foto> <cikis> 240 50 1152 2048 1 240 EEVEE 12` = **58 s** (DEDUP=1 128 s). Kalite ~68/100. (Tam komut dizisi: asagida 'Gecmis' TUR 42 satiri.)
3. **Yazi -> 3D (FLUX.2 klein -> TRELLIS.2):** `python tools\t42_yazi3d_olc.py` (ornek metin icinde) ya da `python tools\gorsel_yazi_3d.py yalniz "<metin>" --ad <ad> --t2 "--sicak --cascade 1024 --adim 5 --texadim 5 --texsize 2048 --faces 40000"`.
   Sure: **565 s** (t2_ac 103 s ayri + hat 462 s: FLUX 40 s, T2 328 s). Hedef 240 s **TUTMADI**; 3 olcumde T2 328/376/412 s, neden olculemedi (tur 16'daki 220 s tekrarlanmadi). Sunucuyu acik tut; tepe RAM 27.8 GB (32 GB'ta %87).

## Gecmis (eski notlar, kronolojik)
﻿# H3 + TRELLIS.2 kullanim (RTX 4070 Ti 12 GB, 19 Kas olcumleri)

## H3 video (608x1056, turbo 4 adim)
- Ayar: tools/h3_onayar.json (INT8 attention + sol VAE, `--lowvram --disable-pinned-memory --disable-comfy-compiler`).
- 5 sn: ~187 s (taban 224 s), kalite ayni. Calistir: `C:\AI\ComfyUI\.venv\Scripts\python.exe tools\olc_h3.py --ad ad --sn 5 --merge tools/h3_merge/int8attn.json --patch 105:11.vae_name=minimax_h3_sol_vae_fp16.safetensors`
- 10 sn: tek parca ilk 4 karede sekil bozuluyor; iki 5 sn parca zinciri (`rapor/hiz-h3/zincir10.sh`) ek yerinde sicramasiz, ~376 s. Duz kravat U seklinde katlaniyor, dugum olusmuyor (kabul siniri).
- 2K ve 2 dk hedefi TUTMADI: 10 sn en iyi ~376 s; buyutme (SeedVR2 647 s) ustune biner.

## Blender turntable (en bozulmasiz 10 sn yolu)
- Ayar: tools/blender_onayar.json. TRELLIS GLB -> `blender_turntable4.py` EEVEE: 10 sn 1152x2048 = ~90 s (H3'ten hizli, sekil %100 sabit).
- Gerceklik icin ustune H3 v2v (v2v_int8.json): 5 sn 270 s, renk sapmasi <%0.3, kazanc az; 180 s hedefi tutmadi.

## TRELLIS.2 (3D)
- Ayar: tools/t2_onayar.json. Kalite = cascade1536 + doku 4096 + adim 8 (~95-100k ucgen, 4096 doku).
- Soguk 350-400 s; sicak sunucuda art arda 222-247 s (`--sicak`, 3 is dusmeden gecti).
- Girdi: orijinal foto ver. RMBG + gri zemin iyilestirmedi. Fotodaki isik dokuya gomuluyor (acik seritler/leke).
- Tek tik hat: `python tools/gorsel_yazi_3d.py <gorsel> ["metin"]` | `... yalniz "metin"` (FLUX.2 klein -> T2). 3 yol da calisti: gorsel 352 s, gorsel+kirmizi cizgili 400 s, yalniz yazi 603 s (tepe VRAM 11.2 GB, baska is acma).
- M3 varsayilan (`t2_onayar.json` m3_orta): cascade1536 + doku4096 + adim6 + texadim6 + 60k yuz = sicak 83 s (hedef 150 s tuttu), ~55/100.
- M4 altin kol dugmesi: 694 s (hedef 240 s TUTMADI; sekil adimi 432 s, VRAM 11.7 GB), renk soluk krem ~35/100; PBR/HDRI duzeltmesi tur 12'de.
- `tools/blender_turntable5.py`: ust uc + golge duzeltmeli turntable (tam 240 kare EEVEE 1152x2048 = 96 s; ALTIN=1 ortam degiskeni duz PBR altin modu (metallic, HDRI, lens 32)).
- Bilinen kalite: kirmizi cizgili modelde arka yuz duz kirmizi + dugum ustunde mor leke; yalniz-yazi kol dugmesi form dogru, renk soluk krem.

## Ã–mer onayi gereken
- Yok (2 GB ustu indirme yapilmadi). FastH3/TaoMate 3-4 adim LoRA ve Pixal3D denenmedi.

- blender_turntable5.py ek modlar: ALTIN=1 (zemin en alt noktaya oturur, softbox, smooth; 240 kare 132 s) · USEGLB=1 (GLB'nin kendi dokusu; kravatta renk morlasiyor, onerilmez).
- TUR 16: altin T2 = cascade1024+tex4096+adim6/6+60k sicak sunucu 220 s (cascade1536 596 s); altin render ornek 9 = 96 s. Kravat m3_orta GLB icin RECALC=1 ortam degiskeni (cam sorunu cozer).
- TUR 17: v2v hizli = `olc_h3.py --ad x --sn 5 --mp 0.3 --adim 4 --merge tools/h3_merge/v2v_int8.json --patch v1.file=<kilavuz.mp4> --patch v3.megapixels=0.3 --patch 105:11.vae_name=minimax_h3_sol_vae_fp16.safetensors --args "--lowvram --disable-pinned-memory --disable-comfy-compiler"` = 170 s/5 sn, 416x736 (608x1056: 270 s). T2 sicak sunucu acikken v2v kosma (RAM).
- TUR 17: kravat m3_orta GLB icin `RECALC=1`, EEVEE ornek 9 = 83 s/240 kare; kenarda seffaf serit kusuru var (~60/100).
- TUR 18: v2v 2K = `python tools/v2v_buyut2k.py <v2v.mp4> <cikti.mp4>` (416x736 -> 1152x2048, 5 sn icin 31 s; toplam v2v+buyutme ~201 s). blender_turntable5.py SOL=0 kenar seridini gidermedi (geometri kaynakli).
- TUR 19: blender_turntable5.py KENAR=1 (voxel remesh+smooth) m3_orta kenar seridini gidermedi (SOL=0 de gidermedi); kok neden TRELLIS geometrisi, kravatta gy_foto varsayilan.
- TUR 20: kravat turntable en iyi: EDGE=1 ZERO=1 RECALC=1 KENAR=1 SOL=0 (m3_orta GLB, 240 kare 2K = 81 s); kenar cam seridi mat, ust katman kusuru kalir (~58/100).

Kravat turntable (m3_orta GLB, guncel, 19 Kas tur 21): `set EDGE=1 ZERO=1 RECALC=1 SOL=0 TOP=1` + `blender -b -P tools\blender_turntable5.py -- <glb> <foto.png> <cikis> 240 50 1152 2048 1 240 EEVEE 9` -> 240 kare 2K = 74 s. v2v (kilavuz, mp0.3, 416x736, 5 sn) = 164 s; 2K buyutme (tools\v2v_buyut2k.py) +31 s.
- v2v 2K buyutme: python tools/v2v_buyut2k.py <v2v.mp4> <cikti.mp4> -> 26 s (5 sn, 416x736 -> 1152x2048). Hat toplami v2v 164 s + 26 s = ~190 s. Renk sapmasi tum kare %0.28 (kravat bolgesi olculmedi).

- TUR 23: ust kutu env: `TOPTH=0.025 TOPPCT=0.05 TOPOV=0.02` (TOP=1 ile birlikte); komut: `set EDGE=1 ZERO=1 RECALC=1 SOL=0 TOP=1 TOPTH=0.025 TOPPCT=0.05 TOPOV=0.02` + ayni blender komutu -> 240 kare 2K 76 s. v2v 172 s + 2K buyutme 26 s = ~198 s/5 sn. Renk olcumu: `python tools\renk_maske_olc.py <kare_klasor> <v2v_2k.mp4>`. Bilinen kusur: ust kutu yan yuzu siyah/desensiz.
- TUR 24 VARSAYILAN YOL = yalniz Blender turntable (v2v hattan cikarildi, kravati gri aciyor): `set EDGE=1 ZERO=1 RECALC=1 SOL=0 TOP=1 TOPTH=0.025 TOPPCT=0.05 TOPOV=0.02 SIDETEX=1` + `blender -b -P tools\blender_turntable5.py -- <glb> rapor\hiz-h3\kravat_crop.png <cikis> 240 50 1152 2048 1 240 EEVEE 9` -> 240 kare 2K 76-90 s. SIDETEX=1 ust kutu yan yuzune desen verir.
- TUR 25 DUZ URUN (kravat varsayilan adayi, TRELLIS'siz, model 4-7 s): `python tools\duz_urun_model.py rapor\hiz-h3\kravat_crop.png <cikis>\duz.glb` sonra `set NOCUT=1 ZERO=1 SOL=0 EDGE=1` + `blender -b -P tools\blender_turntable5.py -- <MUTLAK>\duz.glb <MUTLAK>\duz.glb.tex.png <cikis> 240 50 1152 2048 1 240 EEVEE 9` -> 240 kare 2K 92-101 s. Sert puan ~58 (t24 ~50).
- TUR 26 TEK KOMUT: `python tools\foto_video.py <foto.png> <cikis_klasoru> [ornek=4]` -> duz model (6 s) + DEDUP=1 render + NVENC mp4. DEDUP=1 (blender_turntable5.py): salinim simetrik, 240 karenin 121'i benzersiz; yalniz onlar render edilir, kalani kopyalanir (gercek render ile fark max 1/255). Render 240 kare 2K: 92-101 s -> 55-77 s; ornek 4 vs 9 gorsel ayni (ort. fark 0.12) ve ~13 s hizli. Olculen tek komut toplam: 82 s (ornek 9, yuk altinda); hedef 60 s tutmadi, darbogaz = Blender kurulum+shader ~16 s + 121 kare x 0.35 s.

- TUR 37 KRAVAT VARSAYILAN YOL (duz_urun_model + foto_video): python tools/foto_video.py <foto.png> <cikis_klasoru> -> model + 240 kare 2K (DEDUP, EEVEE ornek 4) + NVENC mp4, 10 sn. Varsayilanlar SIMETRIK=1 WAVEA=0.003 DOTK=0.4 EDGE=1 ZERO=1. Bos makinede 65-71 s (model 17-25, render 45); dalgasiz (WAVEA=0) 59 s. Dalga yalniz model adimini uzatiyor.

- TUR 38 KRAVAT TEK KOMUT (guncel): `python tools/foto_video.py <foto.png> <cikis_klasoru>` -> 1152x2048, 240 kare, 10 sn mp4. Varsayilanlar: SIMETRIK=1 WAVEA=0.003 TEXFIX=3 (periyodik nokta kafesi, ayna yok) DOTK=0.4 EDGE=1 ZERO=1 EEVEE ornek 4. Bos makinede 50-55 s (model 7-8, render 41-46, ffmpeg ~1.5). Dalga artik model adimini uzatmiyor (Python dongusu numpy'a cevrildi). Ornek cikti: rapor/hiz-h3/son/kravat_10s.mp4. Kapatma: TEXFIX=2 (eski ayna), WAVEA=0.
- TUR 42 ALTIN RENDER: DEDUP=2 (benzersiz 121 kare animasyon modunda 2 aralik + kopya): `set ALTIN=1 DEDUP=2 VOX=0.003 SMIT=50` + blender komutu ... 1 240 EEVEE 12 = 58 s (DEDUP=1 128 s). Yazi->3D tam hat (FLUX+T2) 462 s sicak, hedef 240 s tutmadi.
