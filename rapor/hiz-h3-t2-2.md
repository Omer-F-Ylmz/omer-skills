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

## TUR 45
- Yazi->3D kadraj kirpma (--kirp 0.85, tools/gorsel_yazi_3d.py + tools/t45_yazi3d_kirp.py): T2 340 s (onceki 328/376/412), hat 502 s (FLUX 57 s; onceki 462), t2_ac 97 s, toplam 599 s. Kazanc YOK; hedef 240 s TUTMADI. GLB: C:\AI\ComfyUI-T2\output\hiz-t2\t45_altin_kirp_Textured_00001_.glb.
- Denenmedi: T2 --lowvram (VRAM tepe 6.7-7.3 GB, tavan hipotezi zaten dogrulanmadi; makinede ~55 python sureci, RAM %76 bostayken). DUR: dort olcum 328-412 s bandinda, neden olculemedi; sonraki adim yuksuz makinede tek olcum + RAM izleme.

## TUR 47
- Hakem (tools/t47_hakem.py, gemini-3.1-flash-lite vision, 2 cagri; 2.5-flash 404, 3.7/3.8-flash 503): kravat 3 kare (1s,5s,8s) PUAN=35 (dusuk poligonlu kenar, plastiklesmis kumas, CGI yapaylik); altin k_0120 PUAN=40 (yetersiz yuzey dokusu, agirliksiz yapay aydinlatma). Omer olcegi (iyi CGI=50-55); Desktop gozu 65/68 ile arada ~25-30 puan fark, tek kucuk model, guvenilirligi dusuk. Kareler: rapor/hiz-h3/t47/, cikti hakem.txt.
- Yazi->3D bellek olcumu (tools/t47_yazi3d_bellek.py): typeperf/Get-Counter "Performance Log Users" izni ister, calismadi -> Pages/sec OLCULEMEDI; yerine psutil RAM/bos/pagefile + nvidia-smi, 5 s. FLUX ayri surecte bitip kapandi, sonra T2. Gecerli iki kosu: T2 290 s ve 303 s (hat 453 / 391 s; FLUX 39-51 s + sunucu 73-132 s). Ara kosu ayni seed'le onbellekten 0 s dondu, gecersiz. T2 sirasinda RAM %57-75, bos >=8 GB, pagefile 6.1-6.4 GB sabit, GPU tepe 10.9 GB; RAM tepe %86.8 yalniz FLUX evresinde. SONUC: RAM/swap tasmasi hipotezi REDDEDILDI.
- Madde 2 KAPANDI. Neden: T2 sekil+doku adimlari kendi hizinda (~176 s + ~59 s), bellek darbogazi degil; 240 s bu donanimda tutmadi (~300 s). Cozum onerisi: --adim 4 --texadim 4 ayri olcum (kalite dusebilir) ya da hedefi 300 s kabul et.

## TUR SONU OZET (19 Kas, tur 47)
- Varsayilan yollar: Kravat `tools\foto_video.py` tek komut ~52 s; Altin render DEDUP=2 58 s; Yazi->3D `tools\gorsel_yazi_3d.py yalniz "<metin>" --kirp 0.85 --t2 "--sicak --cascade 1024 --adim 5 --texadim 5 --texsize 2048 --faces 40000"`: T2 290-303 s, hat 391-453 s, t2_ac ayri ~100 s. Detay: rapor/hiz-h3-t2-kullanim.md.
- Puanlar: Desktop gozu kravat ~65, altin ~68; bagimsiz hakem (gemini-3.1-flash-lite) kravat 35, altin 40 (tek kucuk model).
- Kalan: yazi->3D 240 s tutmadi; Pages/sec izni yok; ikinci bagimsiz hakem (Gemini 3.7/3.8-flash 503, 2.5-flash 404); test/CI kosulmadi; commit ATILDI: d410f83f (tur 47; onceki "YAPILMADI" notu eskiydi).

## TUR 48 (PROMPT-1) - kismi, 21:xx
- (1) foto_video.py BT.709: yeni mp4 bt709/tv etiketli, 3.16->3.71 Mbps, MAE R 1.60->0.93 (BT.709 zorlu cozum); kravat zemini medyan fark eski ve yeni -1/-1/0 => bu kravatta olculebilir renk kaymasi YOKTU. Sure model 62.8 + render 50.4 + ffmpeg 1.8 = 114.9 s (model adimi yuk altinda 62.8 s). tools/t48_renk_olc.py. Kare: rapor/hiz-h3/t48_a.
- (2) VIEW A/B (tools/t48_view_ab.py, rapor/hiz-h3/t48_b, t48_c, t48_d): kravat on/yan zemin Standard 81/102, AgX 78/101, Khronos 58/86 (foto 91). Kirpma>=250: Standard yan %1.15, AgX 0. Khronos on kareyi %34 karartiyor, on/yan oran sorunu (yan +25%) degismiyor -> kravatta Standard KALDI. Altin: Khronos+EXPO 0.3 daha doygun (Standard soluk sampanya) -> altin modunda varsayilan oldu (blender_turntable5.py). Altin render suresi yeniden OLCULMEDI.
- (3) Kumas/kenar (tools/t48_kumas_ab.py, rapor/hiz-h3/t48_e): bevel 0.006/4 seg, WEAVESTR 0.3, ROUGH 0.45, SHEENW 0.5 gozle ayirt edilmiyor; hakem gemini-3.1-flash-lite b=35, d=35 (a 503) -> +10 hedefi TUTMADI. Hakem kusuru: kenar tirtiklanmasi; EEVEE 4 vs 16 ornek kenar bandi AYNI => neden AA degil, kenar yuzu UV/geometri (dikey serit). Varsayilan degismedi; BEVW/BEVSEG env'i duz_urun_model.py'ye eklendi (varsayilan eski).
- (4) Yazi->3D --kirp 0.75 + FLUX base A/B: YAPILMADI (baglam siniri). (5) kullanim notu / Obsidian ders: YAPILMADI.
- Sonraki gercek adim: kenar bandi dikey seritlenmesi (kenar yuzu UV), sonra (4).
- DESKTOP YONU 22:10 (TUR 49 notunu DUZELTIR): olcum dogru, benim gozum yanildi -> kravatta Standard KALIR, altinda Khronos+EXPO 0.3 kabul. t48_e/hepsi.jpg baktim: yan sutundaki kenar bandinda dikey cizgili gerilmis doku net (teshis dogru). Cozum: kenar yuzlerine UV'li doku yerine kravat zemin medyaninda duz kumas malzemesi + ayni dokuma normali (box/triplanar projeksiyon ya da kenar yuzlerine ayri malzeme indeksi); bevel kenar yuzune ait kalsin. Karsilastirma jpg'leri hala dar serit kirpimi: hakem ve Desktop icin TAM KARE (kravatin tamami + fon) uret, hakemi tam kareyle tekrar kos. Sonra (4) yazi->3D kirp 0.75 + yeni istem.

## TUR 49
- Fon (cyclorama gradyan emisyonu) kravattan bagimsiz yukseltildi: blender_turntable5.py CYCEMIT (emisyon gucu, 1 = eski). BGLIFT (dunya rampasi) ve ilk CYCEMIT denemesi ETKISIZDI (fon medyan 86/91/103 sabit; gorunen fon cyclorama emisyonu, ramp kamera isini gormuyor). Olcum (Khronos, on kare, tools/t49_fon_ab.py, rapor/hiz-h3/t49_c): CYCEMIT 1/2/3/4 -> fon medyan 86/129/159/183 (R), kravat bandi 68/70/73 hepsinde AYNI. Foto kirpiminda gercek fon yok (kravat kareyi dolduruyor, kose medyan ~123 kravat kenari); gozle gri ~120-125 -> CYCEMIT=2 foto_video.py varsayilani oldu. Tam kare (kravat+fon, foto solda): rapor/hiz-h3/t49_c/tam_kare_on.jpg, tam_kare_yan.jpg.
- Khronos kravat varsayilani YAPILMADI: Desktop sarti 'sayilar destekliyorsa'; t48 sayilari desteklemiyor (on zemin Khronos 58 vs foto 91, Standard 81). Gorsel yargi Desktop'ta; sayisal telafi (EXPO) kravat kazancina dokundugu icin denenmedi. Karar Desktop'ta: Khronos istenirse VIEW="Khronos PBR Neutral" EXPO=? ayri olcum.
- Altin A/B: t48'de yapildi (Khronos+EXPO 0.3 varsayilan). Yazi->3D --kirp 0.75 + FLUX base A/B, kullanim notu, Obsidian dersi: YAPILMADI.
