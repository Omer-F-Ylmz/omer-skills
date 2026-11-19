# HIZ-H3-T2 rapor 2 (tur 44+; eski satirlar: hiz-h3-t2-1.md, 46 KB)

## Guncel durum (19 Kas)
- Kravat: tek komut `tools\foto_video.py` ~52 s, Desktop ~65/100, varsayilan yol. Kullanim notu yeniden yazildi (en ustte VARSAYILAN YOLLAR).
- Altin render: DEDUP=2, 58.4 s (hedef <=90 s TUTTU), ~68/100.
- Yazi->3D: 565 s (t2_ac 103 + hat 462), hedef 240 s TUTMADI; T2 328/376/412 s, neden OLCULEMEDI.
- Bagimsiz hakem: 429 kota; tek puan 35/100 (tek kare, kucuk model, Ömer olcegi sert).
- Yapilmadi: T2 yavaslik nedeni, test/CI.

## TUR 44
- Hakem t41/yargic*.jsonl ozeti: 7 kare isteginin 6'si 429 (gemma-4-31b :free kota), tek basarili puan k_2.5 = 35/100 (nemotron-nano-omni; "kenarlar keskin, kumas 2D, isik esit"); 3 kareli hakem OLCULEMEDI.
- Altin: t42_altin2/k_0120 Desktop gozu ~68/100; render sure 58.4 s DEDUP=2 (DEDUP=1 128.6 s); kare farki max 1-2/255 (bazi kenar karelerde 6-15/255, EEVEE gurultusu).
- Yazi->3D ipuclari: cascade1024 + 40k yuz uygulandi (T2 328 s); denenmedi: girdide nesneyi kadrajin %85'ine kirpma (yazi girdisinde FLUX ciktisi), T2 --lowvram/--reserve-vram. Tepe VRAM 6.7-7.3 GB (12 GB'in altinda) -> VRAM tavani hipotezi bu olcumde DOGRULANMADI; RAM tepe 27.8 GB (%87) olasi aday, ama olculmedi.
- Kullanim notu: rapor/hiz-h3-t2-kullanim.md yeniden yazildi (VARSAYILAN YOLLAR + Gecmis).
