- H3 `b_kravat_5s` kravat 5sn mp0.6 adim4 x: toplam 900s (orn 0s, vae 0s), VRAM 11454 MiB, RAM 29.8 GB, ZAMANASIMI/DUSTU
- H3 `b_kravat_5s_nopin` kravat 5sn mp0.6 adim4 x: toplam 67s (orn 0s, vae 0s), VRAM 11456 MiB, RAM 22.2 GB, SUNUCU_OLDU
- H3 `b_kravat_5s_nocomp` kravat 5sn mp0.6 adim4 608x1056: toplam 224s (orn 174s, vae 27s), VRAM 10796 MiB, RAM 22.9 GB, ok
- H3 `c_int8` kravat 5sn mp0.6 adim4 608x1056: toplam 178s (orn 121s, vae 26s), VRAM 10948 MiB, RAM 22.6 GB, ok
- H3 `c_sparse_sol` kravat 5sn mp0.6 adim4 608x1056: toplam 178s (orn 127s, vae 26s), VRAM 10998 MiB, RAM 23.1 GB, ok
- H3 `c_solvae` kravat 5sn mp0.6 adim4 608x1056: toplam 209s (orn 171s, vae 13s), VRAM 10674 MiB, RAM 22.2 GB, ok
- H3 `c_mp03` kravat 5sn mp0.3 adim4 416x736: toplam 138s (orn 97s, vae 17s), VRAM 11431 MiB, RAM 23.0 GB, ok
- H3 `c_adim3` kravat 5sn mp0.6 adim3 608x1056: toplam 188s (orn 137s, vae 26s), VRAM 10884 MiB, RAM 22.1 GB, ok
- H3 `b_insan_5s` insan 5sn mp0.6 adim4 576x1024: toplam 200s (orn 157s, vae 23s), VRAM 11270 MiB, RAM 22.0 GB, ok
- H3 `b_kravat_10s` kravat 10sn mp0.6 adim4 608x1056: toplam 459s (orn 384s, vae 48s), VRAM 11704 MiB, RAM 22.0 GB, ok
- H3 `d_int8_solvae` kravat 5sn mp0.6 adim4 608x1056: toplam 170s (orn 129s, vae 11s), VRAM 10823 MiB, RAM 23.1 GB, ok
- H3 `e_studyo_5s` kravat 5sn mp0.6 adim4 608x1056: toplam 172s (orn 126s, vae 12s), VRAM 10807 MiB, RAM 23.8 GB, ok
- H3 `f_10s_flsabit_mp048` kravat 10sn mp0.48 adim4 544x960: toplam 367s (orn 201s, vae 129s), VRAM 10826 MiB, RAM 22.9 GB, ok
- H3 `g_10s_sabit_prompt` kravat 10sn mp0.48 adim4 544x960: toplam 265s (orn 186s, vae 41s), VRAM 10876 MiB, RAM 23.1 GB, ok

## TUR 2 notları (19 Kas ~03:30)
- int8+solvae birleşik 5sn: 170s (orn 129, vae 11) -> int8 tek başına 178'e göre %4 kazanç, beklenen 155'e ULAŞMADI. Sol VAE 10sn'de 129s vae (normal vae 41-48s): uzun klipte sol VAE KULLANMA.
- EK-5 DÜZELDİ: tools/ilk_kare_studyo.py (RMBG-2.0 + koyu stüdyo zemin + yansıma; venv'e timm kuruldu, Apache-2.0). e_studyo_5s: 172s, ilk kare stüdyo, sert geçiş yok. Kalan: kravat üstü kıvrılıyor (prompt kaynaklı).
- 10sn ilk+son kare (aynı kare): f_10s_flsabit_mp048 367s -> ortada kravat halka gibi kıvrılıyor + siyah etiket = BOZULMA; g_10s_sabit_prompt (hareketsiz prompt) 265s -> orta karelerde desen ERİYOR, son ~2sn donuk = BOZULMA. İkisi de ELENDİ. Aday: 5sn parça zinciri.
- 2K yolu: SeedVR2 3B Q8 (CLI, batch5, blocks_to_swap 32, tile 512) e_studyo_5s -> 1152x2000: 647s (0,19 kare/s), tepe VRAM bekçiyi tetiklemedi. Kare karşılaştırması (rapor/hiz-h3/k_2k_karsi.jpg): SeedVR2 kenar/doku daha temiz ama dokuma biraz plastikleşiyor; Lanczos büyütmeden belirgin iyi, fakat 2 dk hedefinin ~5 katı. İlk deneme tile 1024/swap 16 -> bekçi %98'de kapattı (doğru davrandı).
- Kuruldu (venv, hepsi Apache/MIT/BSD): timm, kornia, opencv-python-headless, diffusers, peft, accelerate, omegaconf, rotary-embedding-torch, matplotlib.

## TUR 2 ÖZET (19 Kas 03:45)
Yapılan: int8+solvae birleşik (5sn 170s), EK-5 ilk-kare düzeltmesi (tools/ilk_kare_studyo.py), 10sn ilk+son kare ve sabit-prompt denemeleri (ikisi bozulma, elendi), SeedVR2 2K (çalışıyor, 647s).
En iyi 5sn: int8 + sol/normal VAE, mp0.6, adım 4, stüdyo ilk kare = 170-178s. 10sn en iyi sağlam: ilk-kare-only mp0.6 = 459s (b_kravat_10s; kravat morph sorunu açık).
KALAN: (1) 10sn için 5sn parça zinciri (parça1 son kare -> parça2 ilk kare); (2) mp0.3/0.48 + hızlı büyütme (RealESRGAN/FlashVSR) 2dk için; sparse_sol+solvae birleşimi; regenerate_2k LoRA sınaması; (3) F/F2/F3 TRELLIS.2 + gorsel_yazi_3d.py — HİÇ BAŞLANMADI; (4) G kalıcı ön ayarlar + rapor/hiz-h3-t2-kullanim.md.
Ömer onayı listesi: şu an yok (2 GB üstü indirme yapılmadı).
Not: sol VAE 10sn'de yavaş (vae 129s vs 41s) -> yalnız 5sn'de kullan.
- T2 `t_taban` kesif512 cascade1024 tex1024 adim12: toplam 506s (sekil 307, tekstur 111), VRAM 2582 MiB, RAM 28.0 GB, 94056 ucgen, doku 1024x1024, ok
- T2 `t_tex4096` kesif512 cascade1024 tex4096 adim8: toplam 900s (sekil 0, tekstur 0), VRAM 1012 MiB, RAM 29.0 GB,  ucgen, doku , ZAMANASIMI/DUSTU
- T2 `t_a8` kesif512 cascade1024 tex1024 adim8: toplam 605s (sekil 327, tekstur 110), VRAM 2719 MiB, RAM 29.0 GB, 94522 ucgen, doku 1024x1024, ok
- T2 `t_tex2048` kesif512 cascade1024 tex2048 adim8: toplam 381s (sekil 207, tekstur 77), VRAM 2641 MiB, RAM 29.4 GB, 94136 ucgen, doku 2048x2048, ok
- T2 `t_tex4096` kesif512 cascade1024 tex4096 adim8: toplam 378s (sekil 187, tekstur 95), VRAM 3729 MiB, RAM 28.3 GB, 94130 ucgen, doku 4096x4096, ok
- T2 `t_c1536` kesif512 cascade1536 tex2048 adim8: toplam 356s (sekil 194, tekstur 85), VRAM 2618 MiB, RAM 27.0 GB, 98058 ucgen, doku 2048x2048, ok
- T2 `t_a24` kesif512 cascade1024 tex2048 adim24: toplam 472s (sekil 337, tekstur 67), VRAM 2628 MiB, RAM 27.1 GB, 94182 ucgen, doku 2048x2048, ok

## TUR 4 ÖZET (19 Kas 06:20)
- 8190 takılması: ilk koşunun sunucusu 300 sn başlangıç sınırını aşıp açık kaldı, sonraki 4 koşu "port kullanımda" ile düştü. Kendi süreçlerim kapatıldı; olc_t2 başlangıç sınırı 600 sn + aşımda sunucuyu kapatır.
- T2 (kravat, adım 8, sunucu açılışı dahil toplam): tex2048 381s (açılış 91, şekil 207, doku 77) · tex4096 378s (açılış 58, şekil 187, doku 95, tepe VRAM 3729) · cascade1536+tex2048 356s (98k üçgen) · adım24+tex2048 472s. t_a8 (tex1024) 605s: açılış 262s, yani süre dalgalanması açılıştan; sıcak sunucu koşusu ayrı ölçülmedi. Tepe VRAM <=3.7 GB, RAM 27-29 GB.
- Kalite: 4 açı render (512px) kravat ince/yassı; tex4096 desen ve doku t_taban'dan net, c1536 tırtık biraz az; ayrıntı farkı bu çözünürlükte tartışmalı (keskinlik yargısı Desktop'a).
- tools/gorsel_yazi_3d.py yazıldı, ÇALIŞTIRILMADI (FLUX.2 klein graf düğüm adları doğrulanmadı).
- KALAN: gorsel_yazi_3d.py ilk deneme; sıcak sunucuda art arda T2 ölçümü (açılışı bir kez öde); H3 10sn 5sn parça zinciri; G ön ayarlar + rapor/hiz-h3-t2-kullanim.md.
- T2 `gy_foto` kesif512 cascade1536 tex4096 adim8: toplam 352s (sekil 201, tekstur 77), VRAM 3886 MiB, RAM 26.6 GB, 96750 ucgen, doku 4096x4096, ok
- T2 `gy_kirmizi` kesif512 cascade1536 tex4096 adim8: toplam 400s (sekil 229, tekstur 99), VRAM 4146 MiB, RAM 26.4 GB, 98442 ucgen, doku 4096x4096, ok

## TUR 5 ARA (19 Kas ~07:10)
- gorsel_yazi_3d.py calisti: FLUX.2 klein dugum adlari dogru (yalniz-yazi FLUX 50s, sunucu dahil 133s). Hepsi cascade1536+tex4096+adim8.
- Yol1 gorsel->3D: sekil 201s, doku 77s, tepe VRAM 3886 MiB, 4096 doku (gy_foto). Yol2 gorsel+kirmizi cizgili: sekil 229s, doku 99s, VRAM 4146 (gy_kirmizi). Yol3 yalniz yazi (altin kol dugmesi) kosuyor.
- Render png: rapor/hiz-t2/gy_*.png. Kalan: yol3 sonucu, RMBG+nötr isikli girdi denemesi, sicak sunucu, H3 10sn zincir, ayarlar+kullanim notu.
- T2 `gy_yalniz` kesif512 cascade1536 tex4096 adim8: toplam 603s (sekil 349, tekstur 137), VRAM 11203 MiB, RAM 26.2 GB, 89942 ucgen, doku 4096x4096, ok

## TUR 6 ARA (19 Kas ~07:30)
- gy_yalniz (altin kol dugmesi) bitti: 603s toplam (sekil 349, doku 137), tepe VRAM 11203 MiB (kravat 3.9 GB iken; FLUX/yalniz yol sinira yakin), 89942 ucgen. Render: kol dugmesi formu dogru (govde + mentese + plaka), renk soluk krem/acik altin, mentese icinde kirmizi leke; kabul siniri.
- gorsel_yazi_3d.py finally: port_kapat.py 8188 eklendi (yetim ComfyUI). Basta 8188/8190 bos dogrulandi.
- tools/notr_girdi.py (RMBG-2.0 + duz gri zemin) yazildi; maske temiz. t_notr T2 kosusu basladi. olc_t2.py'ye --sicak (acik sunucuyu kullan) eklendi.
- T2 `t_notr` kesif512 cascade1536 tex4096 adim8: toplam 348s (sekil 200, tekstur 85), VRAM 3789 MiB, RAM 26.5 GB, 99818 ucgen, doku 4096x4096, ok
- t_notr (RMBG + duz gri zemin girdi, cascade1536 tex4096 adim8): 348s, 99818 ucgen. Render: yuzey gri/yikanmis, desen noktalari leke leke, isik lekeleri duruyor -> gy_foto'ya gore IYILESME YOK (hafif kotu). Sonuc: RMBG+notr girdi T2'ye yardim etmiyor, girdiyi orijinal birak.
- T2 `sicak1` kesif512 cascade1536 tex4096 adim8: toplam 247s (sekil 137, tekstur 76), VRAM 3885 MiB, RAM 26.2 GB, 95250 ucgen, doku 4096x4096, ok
- T2 `sicak2` kesif512 cascade1536 tex4096 adim8: toplam 245s (sekil 161, tekstur 46), VRAM 4321 MiB, RAM 26.9 GB, 92482 ucgen, doku 4096x4096, ok
- T2 `sicak3` kesif512 cascade1536 tex4096 adim8: toplam 222s (sekil 144, tekstur 44), VRAM 4152 MiB, RAM 27.1 GB, 93861 ucgen, doku 4096x4096, ok
- T2 SICAK sunucu (tek surec, art arda 3 is, cascade1536 tex4096 adim8): sicak1 247s, sicak2 245s, sicak3 222s, hepsi ok, dusme yok (8190). Soguk karsilastirma (acilis haric sekil+doku): gy_foto 282, gy_kirmizi 328, t_notr 285 -> sicak %13-25 hizli; acilis suresi bu duzenekte olculemedi (t2_ac cagrisi hemen dondu). Tepe VRAM 3.9-4.3 GB.
- H3 `z10_p1` kravat 5sn mp0.6 adim4 608x1056: toplam 187s (orn 141s, vae 13s), VRAM 10890 MiB, RAM 27.6 GB, ok
- H3 `z10_p2` kravat 5sn mp0.6 adim4 608x1056: toplam 189s (orn 143s, vae 13s), VRAM 10843 MiB, RAM 28.0 GB, ok
- H3 10sn ZINCIR (iki 5sn parca, int8attn+solvae, prompt 'flat tie lying still... no knot forming... slow orbit'): p1 187s, p2 189s (acilis 50s dahil, ornekleme 141-143s, VAE 13s), toplam ~376s, 247 kare 608x1056, tepe VRAM 10.9 GB. Kontak rapor/hiz-h3/z10_kontak.jpg: ek yerinde (kare 118-121) sicrama yok, desen/renk tutarli, dugum olusmadi; AMA kravat duz halden U seklinde katlaniyor (sekil degisimi var, kabul siniri). 2 dk hedefi tutmadi (en iyi 10sn ~376s; darbogaz ornekleme 2x142s).
- TUR 6 SONUC: yapildi: gy_yalniz kontrol, finally yetim fix, RMBG+notr (fayda yok), sicak T2 (222-247s), H3 10sn zincir, ayar json (tools/t2_onayar.json, tools/h3_onayar.json) + rapor/hiz-h3-t2-kullanim.md. Kalan: 2K buyutme (SeedVR2/FlashVSR/RealESRGAN) yeniden olculmedi; FastH3/TaoMate LoRA, Pixal3D, TRELLIS v1/BVE denenmedi. Kategori araclari: video(ffmpeg,olc_h3), 3d(T2, trimesh render), gorsel(RMBG, FLUX.2 klein), test-qa(kontak jpg kare kontrolu), surec(rapor/ara kayit). Onay listesi: bos.

## TUR 7 ARA (19 Kas ~08:20)
- (2b) tools/blender_turntable.py: TRELLIS GLB (t2_kravat_hizli_Textured) -> Blender 5.2 EEVEE arka plan, sabit studio.exr HDRI (isik patlamasi yok), 70 derece yavas yorunge. 243 kare 608x1056 = ~60s render (0.27 s/kare). Kare: kravat duz, sekil/desen %100 sabit (rapor/hiz-h3/turn243.mp4).
- v2v: nodes_minimax_h3 MiniMaxH3AddGuide klibi 17k+5 kare olarak sabitliyor -> tools/h3_merge/v2v_int8.json (LoadVideo->GetVideoComponents->AddGuide frame_idx0 + ilk kare, int8attn). Kosu v2v_g10 baslatildi (sn10, adim4, mp0.6, solvae).
- H3 `v2v_g10` kravat 10sn mp0.6 adim4 x: toplam 47s (orn 0s, vae 0s), VRAM 10830 MiB, RAM 31.0 GB, RAM95
- H3 `v2v_a5` kravat 5sn mp0.6 adim4 x: toplam 0s (orn 0s, vae 0s), VRAM 1890 MiB, RAM 22.4 GB, RED {"error": {"type": "prompt_outputs_failed_validation", "message": "Prompt outputs failed validation", "details": "", "extra_info": {}}, "node_errors": {"v1": {"errors": [{"type": "custom_validation_failed", "message": "Custom validation failed for node", "details": "file - Invalid video file: turn_a.mp4", "extra_info": {"input_name": "file"}}], "dependent_outputs": ["92"], "class_type": "LoadVideo"}}}
- H3 `v2v_a5` kravat 5sn mp0.6 adim4 608x1056: toplam 375s (orn 219s, vae 28s), VRAM 11515 MiB, RAM 26.7 GB, ok
- H3 `v2v_g10` (243 kare kilavuz tek parca): RAM %95 esigi, 74s'de otomatik durdu -> tam 10sn kilavuz 12GB/32GB'ta olmaz.
- H3 `v2v_a5` (5sn, turntable 124 kare kilavuz AddGuide, int8+solvae, mp0.6): toplam 375s (orn 219, vae 28), VRAM 11515, RAM 26.7. Kontak rapor/hiz-h3/v2v_a5.jpg: SEKIL KILITLI (duz kravat, katlanma/dugum/isik patlamasi YOK, 6 karede ayni). Bedel: kilavuzsuz 5sn 187s iken 375s (2x). Yargi: bozulmasiz ama hizli degil; 10sn = 2 parca ~750s.
- KARAR: bozulmasiz+hizli varsayilan = Blender turntable (10sn 60s, sekil %100). H3 v2v yalniz gerceklik gerekirse (5sn 375s).
- (1) 2K: Blender native 1152x2048, 243 kare = 97s (+ffmpeg mp4 ~5s) -> hedef <=120s TUTTU, buyutme gerekmiyor (rapor/hiz-h3/turn2k.mp4). Kare k_0120: kenar/siluet temiz, titreme/isik patlamasi yok; sinir: doku kaynagi (TRELLIS 4096 doku) lekeli, desen noktalari kenarda tirtikli, ust kenar duzensiz -> 2K cozunurluk veriyor, doku ayrintisi TRELLIS'ten gelen kadar.
- TUR 7 SONUC: (2b)+(1) yapildi ve olculdu. Varsayilan 10sn bozulmasiz = tools/blender_turntable.py (2K 97s, 608x1056 60s). H3 v2v sekil kilitli ama 5sn=375s (10sn tam kilavuz RAM %95). Kalan, calistirilmadi: FlashVSR-Plus/SeedVR2 ayar taramasi (gerek kalmadi video 2K'yi Blender veriyor), TRELLIS adim 6/yuz_hedef 60k, arka yuz multi-image, FLUX delight, altin PBR/HDRI, gy_yalniz VRAM bosaltma. Onay listesi: bos. Commit YOK.
- TUR 8 SONUC (Blender, madde 1+2): tools/blender_turntable2.py = TRELLIS GLB geometri + foto (kravat_crop.png) duzlemsel UV projeksiyonu (desen birebir, kenar yuzler koyu), EEVEE raytrace, cyclorama stüdyo, spot isik, +-50 derece salinim. 10sn 1152x2048 240 kare = 97-123 sn (hedef <=180 tuttu). Cikti: rapor/hiz-h3/turn8_2k.mp4 (kareler t8full_e/). Renk olcumu (render serit vs foto serit ort. RGB): -%5.1/-%3.7/-%3.0 (hedef <%5; TRELLIS morlugu gitti, siyah+beyaz nokta). Kendi sert puanim ~55/100 (Omer olcegi): desen/renk dogru; ama CGI gorunumlu, zemin-duvar dikisi salinimda gorunuyor, kravat TRELLIS geometrisinde ust kisim kirik/kenar tirtikli, kumas dokusu (sheen) zayif, arka yuz on yuzun aynisi (simetrik UV). Calistirilmadi: madde 3 (H3 v2v gerceklik gecisi), 4 (TRELLIS adim6/60k, arka yuz multi-image, altin kol dugmesi), 5 (on ayar json + kullanim notu). Commit YOK.

## TUR 9b ARA (19 Kas ~10:10)
- blender_turntable3.py (sabit kamera, pivot donus, solidify+bevel, bump, koyu astar, cyclorama, rim isik) calisti; ek yeri yok.
- EEVEE 12 ornek, 240 kare 1152x2048: 85.6 sn (hedef <=90 TUTTU). rapor/hiz-h3/t9_eevee, t9_eevee_kontak.jpg.
- Cycles 16 ornek (OptiX istendi): ~25 sn/kare, 30 kareden sonra durduruldu (240 kare ~100 dk) -> KULLANILMAZ; GPU'ya gecmemis olabilir (kontrol edilmedi).
- Kendi yargim: sekil/desen sabit, ek yeri temiz; hala CGI, duz gri tonlu fon, kumas yapay parlak ~45-50/100. Varsayilan: EEVEE.
- Kalan: H3 v2v (2x5sn, mp0.3, renk sapma), TRELLIS 60k/adim6, altin kol dugmesi, G on ayar + kullanim notu.

## TUR 10 (19 Kas)
- M1 sahne: tools/blender_turntable4.py (cyclorama r=2.5Z, fon gradyani ekran-uzayi Window Y smoothstep, zemin diffuse ~0, kumas roughness .68 sheen 1.0 spec .15). Yatay zemin-duvar cizgisi TUM karelerde gitti (v3'te emission+diffuse isik farki cizgi yaratiyordu; 3 test render ile kanit: t10_test/test2/test3). EEVEE 240 kare 1152x2048 12 ornek: 96 sn duvar saati (acilis+import dahil; hedef 90, 6 sn asimi). Kontak: rapor/hiz-h3/t10_eevee_kontak.jpg. Kendi yargim ~50/100: hala CGI, golge cok soluk, ust ucu kirik.
- H3 `v2v_c5` kravat 5sn mp0.3 adim4 x: toplam 62s (orn 0s, vae 0s), VRAM 10768 MiB, RAM 29.8 GB, SUNUCU_OLDU
- H3 `v2v_c5b` kravat 5sn mp0.3 adim4 608x1056: toplam 270s (orn 209s, vae 11s), VRAM 11480 MiB, RAM 25.7 GB, ok
- M2 H3 v2v: v2v_c5b (turn_c.mp4 = yeni sahne kare 1-120, mp0.3, adim4, int8+solvae, bayrak --lowvram --disable-pinned-memory --disable-comfy-compiler): toplam 270 sn (orn 209, vae 11), VRAM 11480 MiB, RAM 25.7 GB. HEDEF <=180 sn TUTMADI; mp0.3 orneklemeyi sadece 219->209 sn dusurdu (kilavuz 608x1056 sabit). Renk sapmasi kare 60 orta bolge: Y 107.97->108.16, U 130.99->130.72, V 126.25->126.35 (<%0.3, hedef <%5 TUTTU). Kontak v2v_c5b.jpg: sekil kilitli, desen/renk dogru, ama cikti kilavuza cok yakin (gerceklik kazanci az, hala CGI ~50/100). Ilk deneme --args'siz sunucu RAM 29.8 GB'ta oldu (SUNUCU_OLDU): bayraklar zorunlu. turn_d (kare 121-240) hazir, KOSULMADI.
- KALAN (TUR 10 butce doldu): M3 TRELLIS adim6/60k, M4 altin kol dugmesi, M5 G on ayar json + rapor/hiz-h3-t2-kullanim.md, v2v parca 2 (turn_d), kilavuz cozunurlugunu dusurup v2v hizlandirma. Commit YOK.
- T2 `m3_a6_60k` kesif512 cascade1536 tex4096 adim6: toplam 229s (sekil 128, tekstur 60), VRAM 4007 MiB, RAM 26.7 GB, 57233 ucgen, doku 4096x4096, ok
- T2 `m3_hizli` kesif512 cascade1024 tex2048 adim6: toplam 58s (sekil 29, tekstur 24), VRAM 2649 MiB, RAM 24.1 GB, 58691 ucgen, doku 2048x2048, ok
- T2 `m3_orta` kesif512 cascade1536 tex4096 adim6: toplam 83s (sekil 37, tekstur 39), VRAM 4197 MiB, RAM 23.9 GB, 58574 ucgen, doku 4096x4096, ok

## TUR 11 ARA (19 Kas ~11:10)
- M5 TAMAM: tools/blender_onayar.json eklendi, rapor/hiz-h3-t2-kullanim.md Blender bolumu eklendi (h3/t2 onayar zaten vardi).
- M3 TRELLIS sicak sunucu (gy_foto): adim6/60k/cascade1536/tex4096/texadim8 = 229 s (hedef <=150 TUTMADI); cascade1024+tex2048+adim6/6 = 58 s ama doku bozuk (arka yuz lekeli); ORTA cascade1536+tex4096+adim6+texadim6+60k = 83 s, ucgen 58.6k, doku 4096, desen ve arka yuz benekli dogru -> HEDEF TUTTU, yeni varsayilan (rapor/hiz-t2/m3_orta.png). Kendi puan ~55/100 (kumas mavimsi-gri ton).
- T2 `m4_altin` kesif512 cascade1536 tex4096 adim6: toplam 694s (sekil 432, tekstur 119), VRAM 11757 MiB, RAM 26.3 GB, 52301 ucgen, doku 4096x4096, ok
- M4 altin kol dugmesi (m4_altin, FLUX 40s + T2 cascade1536/tex4096/adim6/6/60k): toplam 694 s (sekil 432, doku 119, acilis 59), tepe VRAM 11757 MiB, 52301 ucgen. HEDEF <=240 s TUTMADI (FLUX sonrasi VRAM bosaltma yetmedi, sekil adimi soguk+VRAM sinirinda yavas). Gorsel: form dogru ama renk soluk krem, canli altin DEGIL (~35/100). HDRI/PBR metal render denenmedi.
- M1b tools/blender_turntable5.py (ust uc 3.5% duz kesim, golge yumusakligi 0.12Z, zemin diffuse .03, HDRI .25): tek kare k_0030 (rapor/hiz-h3/t11_test) -> ust uc duz, zemin-duvar cizgisi YOK, desen/doku net, zemin golgesi var ama soluk; kendi puan ~55/100 (hala CGI, ust sol kose hafif tirtik). 240 kare tam render KOSULMADI. Not: Blender'a mutlak yol ver (goreli kravat_crop yolu hata verdi).
- TUR 11 KALAN (hook 45 cagri siniri): turntable5 tam 240 kare render + sure, v2v turn_d + kilavuz cozunurlugu dusurme, t2_onayar.json'a m3_orta ayari, kullanim notuna M3/M4/turntable5, altin renk (PBR/HDRI) iyilestirme. Commit YOK.

- TUR 12 m2 altin PBR: tools/blender_turntable5.py ALTIN=1 (metallic=1, rough 0.22, base 1.0/0.77/0.34, HDRI x3, lens 32, duz golge kapali): kare 60 EEVEE ~8 s/kare acilis dahil; renk artik canli altin, form temiz, ~60/100 (govde karanlik, nesne zeminden havada, golge kopuk). Once/sonra: rapor/hiz-h3/t12_altin/k_0060.png. Hiz 694 s degismedi (sekil adimi, FLUX ayri surec sonraki).
- TUR 12 m3 turntable5 tam: gy_foto GLB (m3_orta degil, eski gy_foto_Textured), EEVEE 1152x2048 240 kare = 96 s (hedef <=90 s, 6 s asimi); desen/renk dogru, sekil sabit, +-50 salinim, ufuk cizgisi yok; ust uc hala hafif sert, g�lge soluk ~50/100. Kontak: rapor/hiz-h3/t12_tam_kontak.jpg, kareler rapor/hiz-h3/t12_tam/. Madde 4 (v2v turn_d + kilavuz cozunurluk) KOSULMADI (45 cagri siniri).
- TUR 13 m1 altin sahne: blender_turntable5.py ALTIN=1 (zemin gercek en alt noktaya z=0 oturdu, 3 softbox area isik, CORRECTIVE_SMOOTH 0.9x40, zemin koyu, kamera 2.3R): kontak golgesi nesneye bagli, zemin patlamasi yok, govde parlak altin; yuzey hala hafif cekicli (TRELLIS geometri gurultusu), plakada benek; kendi puan ~65/100. 240 kare EEVEE 1152x2048 = 132 s (hedef 90 s TUTMADI, area isik+smooth maliyeti). Kareler rapor/hiz-h3/t13_altin_tam/. Commit YOK.
- TUR 13 m4 kravat turntable5 + m3_orta GLB: (a) foto projeksiyonu (varsayilan yol) m3_orta GLB'de BOZUK: cam gibi seffaf govde, desen seritli (rapor/hiz-h3/t13_kravat_m3/k_0060.png; bbox ve UV katmani gy_foto GLB ile ayni 0.147x0.056x1.0, kok neden OLCULEMEDI). (b) USEGLB=1 (GLB'nin kendi 4096 dokusu, projeksiyonsuz): 240 kare 96 s, sekil temiz ve ust uc duzgun AMA renk MOR/lacivert'e kaymis (asli siyah/koyu gri), benekler buyuk ve duzensiz, bulutlu (t13_kravat_glbdoku/k_0060.png) ~40/100, renk sapma kabulu (<%5) TUTMADI. Sonuc: kravat icin varsayilan yol degismedi = eski gy_foto GLB + foto projeksiyonu (t12_tam, ~50/100). m3_orta yalniz hiz icin (83 s) iyi; dokusu daha kotu.
- TUR 13 KALAN (45 cagri sinirina yaklasildi, KOSULMADI): altin hizi (FLUX ayri surec -> kapat -> sicak T2 m3_orta <=240 s), v2v turn_d + kilavuz cozunurlugu dusurme, m3_orta GLB + projeksiyon cam sorununun kok nedeni, altin plakadaki ters yuz benekleri (mesh deligi/ters normal). Commit YOK.
- TUR 14 m1 altin yuzey: blender_turntable5.py ALTIN=1 artik VOXEL remesh (VOX=0.003) + SMOOTH (SMIT=50) kullaniyor, CORRECTIVE_SMOOTH kalkti; cekic/cukurlar ve plaka benekleri gitti, form temiz, zemine oturuyor, golge bagli; 240 kare EEVEE 1152x2048 ornek 12 = 100 s (hedef 90, 10 s asim, 132 s'den iyi). Kendi puan ~72/100 (hala CGI; menteshe ucunda kucuk kivrim). Kareler rapor/hiz-h3/t14_altin_tam/ (k_0120 baktim). Commit YOK.
- TUR 14 KALAN (KOSULMADI): altin hizi (FLUX ayri surec -> kapat -> sicak T2 m3_orta <=240 s), v2v turn_d + kilavuz cozunurlugu, m3_orta projeksiyon cam sorunu kok neden, kullanim notu guncelle.
- T2 `m5_altin` kesif512 cascade1536 tex4096 adim6: toplam 596s (sekil 403, tekstur 89), VRAM 11951 MiB, RAM 27.4 GB, 56975 ucgen, doku 4096x4096, ok

## TUR 15 (19 Kas 13:05)
- M1 altin hiz hatti (FLUX ayri surec -> kapat -> sicak T2 m3_orta): FLUX 48s (sunucu dahil 133s), T2 acilis 76s, T2 615s (sekil 403, doku 89), toplam 824s, tepe VRAM 11951 MiB, 56975 ucgen. HEDEF <=240s TUTMADI. Kok neden: FLUX VRAM tutmuyor (kapali); ayni m3_orta ayari kravatta sekil 37s/VRAM 4.2GB, altinda 403s/11.9GB -> yavaslik girdiye (genis kol dugmesi, cok seyrek voxel) bagli, FLUX/sunucu degil. Cikti: rapor/hiz-t2/m5_altin.png, sonuc.tsv satir 20.
- M2 cam kok neden (kismi): m3_orta ve gy_foto GLB malzemeleri ayni (OPAQUE, doubleSided, ayni doku seti), yuz normali dengeli, sarma tutarli -> alfa/blend DEGIL. Blender tek kare testi KOSULMADI.
- TUR 15 KALAN (KOSULMADI): altin icin cascade1024 denemesi (hiz), cam testi, v2v turn_d + kilavuz cozunurlugu, altin render 100->90s, kullanim notu. Commit YOK. T2 8190 sicak acik birakildi.
- T2 `m6_altin_c1024` kesif512 cascade1024 tex4096 adim6: toplam 220s (sekil 105, tekstur 72), VRAM 6661 MiB, RAM 23.3 GB, 57780 ucgen, doku 4096x4096, ok

## TUR 16 (19 Kas 13:20)
- M1 altin hiz: T2 sicak m3 ayari, cascade1024 (tex4096 adim6/6 60k): toplam 220 s (sekil 105, doku 72), VRAM 6661 MiB, 57780 ucgen, doku 4096. HEDEF <=240 s TUTTU (cascade1536: 596 s). Cikti rapor/hiz-t2/m6_altin_c1024.png, sonuc.tsv satir 21. FLUX (48 s) ile uc uca ~270 s sicak sunucuda, FLUX ayri surec; 240 s'yi FLUX dahil asar, T2 kismi hedefte.
- M4 altin render ornek 9 (m6 GLB, VOX .003 SMIT 50): 240 kare EEVEE 1152x2048 = 96 s (ornek 12: 100 s; hedef 90 TUTMADI, 6 s asim). Kalite ayni: parlak altin, zemine bagli golge, kare k_0120 baktim ~70/100; menteşe ucunda kucuk kivrim ve plakada 2 delik kaldi. Kareler rapor/hiz-h3/t16_altin/.
- TUR 16 KALAN (KOSULMADI): v2v turn_d + kilavuz cozunurlugu, m3_orta cam Blender testi, kullanim notu guncelleme. Commit YOK.- M2 cam kok neden BULUNDU: m3_orta GLB'de yuz normalleri ters/karisik (projeksiyon maskesi normal Y'ye bagli). blender_turntable5.py'ye RECALC=1 (bmesh recalc_face_normals) eklendi; m3_orta + foto projeksiyonu tek kare k_0060: cam etkisi GITTI, govde opak, desen (siyah-gri + beyaz nokta) net ve dogru, ust uc duz; kenarlarda hafif kirik cizgi var, ~60/100. Kare rapor/hiz-h3/t16_cam/k_0060.png. m3_orta (83 s) artik kravat varsayilani olabilir; 240 kare tam render koşulmadı.
- TUR 16 KALAN (KOSULMADI): v2v turn_d + kilavuz cozunurlugu (<=180 s/5 sn), m3_orta + RECALC=1 tam 240 kare, kullanim notu guncelleme. Commit YOK.- H3 `v2v_d5` kravat 5sn mp0.3 adim4 416x736: toplam 170s (orn 113s, vae 7s), VRAM 10879 MiB, RAM 25.8 GB, ok

## TUR 17 (19 Kas 13:40)
- M3 v2v turn_d + kilavuz 0.3 MP (v3.megapixels=0.3, cikti 416x736, mp0.3 adim4 int8+solvae): toplam 170 s (orn 113, vae 7), VRAM 10879 MiB, RAM 25.8 GB, ok. HEDEF <=180 s/5 sn TUTTU (608x1056'da 270 s). Kontak rapor/hiz-h3/v2v_d5.jpg: sekil kilitli, desen dogru, kenarda cam gibi parlak cerceve + CGI hissi, ~45/100; cozunurluk 416x736 (2K icin ayrica buyutme gerekir). Renk sapmasi olculmedi. T2 8190'i RAM icin kapattim (yeniden: t2_ac.py).
- M2b m3_orta + RECALC=1 tam render (blender_turntable5.py, ornek 9, EEVEE 1152x2048 240 kare): 83 s (hedef <=90 TUTTU). Kare k_0120 (rapor/hiz-h3/t17_m3/): govde opak, cam etkisi yok, desen/doku net; kenarlarda seffaf cerceve benzeri parlak serit ve ust kivrimda yuzen katman, ~60/100. m3_orta kravat varsayilani YAPILMADI (kenar kusuru giderilmeden); gy_foto varsayilan kalir.
- TUR 17 KALAN: m3_orta kenar seridi (solidify/duz kesim), v2v 416x736 -> 2K buyutme zinciri. Commit: yalniz kendi dosyalarim.

## TUR 18 (19 Kas ~14:00)
- M1 v2v 2K buyutme (tools/v2v_buyut2k.py: ffmpeg kareler -> upscayl-lite-4x GPU -> lanczos 1152x2048): v2v_d5 416x736 124 kare -> 1152x2048, 31 s (upscayl 29 s). Hat toplami 170+31 = ~201 s/5 sn 2K (<=180 s hedefi 2K dahil TUTMADI; v2v kismi 170 s tuttu). Kare 60 yan yana (rapor/hiz-h3/t18/k60_cmp.png): upscayl lanczos'tan keskin, desen noktalari net, hafif boyali doku; kenardaki cam gibi cerceve kusuru aynen kaliyor; ~50/100. 10 sn = 2 parca ~402 s, 2 dk hedefi TUTMADI.
- M2 m3_orta kenar seridi: blender_turntable5.py'ye SOL=0 eklendi (solidify+bevel kapali), RECALC=1 ile k_0120 (rapor/hiz-h3/t18/sol0/): serit ve ust katlanma DEVAM -> kok neden solidify degil TRELLIS geometrisi. Cozulmedi; m3_orta varsayilan yapilmadi, gy_foto kalir. Tek kare 18 s.
- TUR 18 KALAN (calistirilmadi): altin render 96->90 s, altin menteshe kivrimi/plaka delikleri, m3_orta kenar icin geometri temizligi. Commit: yalniz kendi dosyalarim.

## TUR 19 (19 Kas)
- M1 m3_orta kenar: blender_turntable5.py KENAR=1 (voxel remesh 0.002 + smooth 15, UV sonra yansitilir) + RECALC=1, tek kare 14 s (rapor/hiz-h3/t19/kenar1/k_0120.png): kenardaki cam gibi serit ve ust uc katmanlari DEVAM, desen net, gövde opak, ~50/100. SOL=0 (tur 18) ve KENAR=1 ikisi de giderilmedi -> kok neden TRELLIS geometrisi (katlanmis duz kravat, ust uste panel); m3_orta varsayilan YAPILMADI, gy_foto kalir. Kravat zeminden havada kaldi (golge kopuk), z=0 oturtma yapilmadi.
- TUR 19 KALAN (kosulmadi): kravat z=0 oturtma, v2v denoise 0.3 yeni kilavuzla (kilavuz duzelmedigi icin anlamsiz), altin render 96->90 s, altin menteşe/plaka delikleri. Commit: yalniz blender_turntable5.py + rapor.

## TUR 20 (19 Kas)
- M1 m3_orta kenar seridi: blender_turntable5.py EDGE=1 (kenar yuzlerinde roughness 0.98, sheen/speküler 0; ek ZERO=1 zemin en alt noktaya) + RECALC=1 KENAR=1 SOL=0. Cam gibi parlak serit buyuk olcude mat/koyu oldu (rapor/hiz-h3/t20/edge1/k_0120.png); ust uc ust uste panel katmanlari (geometri) DURUYOR, ~58/100. Tam 240 kare EEVEE 1152x2048 = 81 s (hedef <=90 TUTTU), rapor/hiz-h3/t20/full (240 png). Komut: EDGE=1 ZERO=1 RECALC=1 KENAR=1 SOL=0 blender -b -P tools/blender_turntable5.py -- <glb> <foto> <cikis> 240 50 1152 2048 1 240 EEVEE 9
- TUR 20 KALAN (kosulmadi): v2v denoise 0.3 yeni kilavuzla, altin render 96->90 s, altin mentese/plaka delikleri, renk sapmasi olcumu. m3_orta varsayilan YAPILMADI (katman kusuru), gy_foto kalir.
- H3 `v2v_e5` kravat 5sn mp0.3 adim4 416x736: toplam 164s (orn 113s, vae 7s), VRAM 10905 MiB, RAM 25.4 GB, ok

## TUR 21 (19 Kas)
- M1 ust %35 yeniden insa: blender_turntable5.py TOP=1 (ust parca silinir, kesit hizasindaki govde bbox'indan tek duz kutu; TRELLIS ust uste 3 panel gitti). Voxel remesh (TOPV 0.004/0.007/0.012) acik yuzeyde parcayi yok etti, vazgecildi. Tam 240 kare EEVEE 1152x2048 = 74 s (hedef <=90 TUTTU), rapor/hiz-h3/t21/final. k_0120 baktim: ust tek duz serit, katman yok; kalan: kesit hizasinda kucuk basamak (alt govdedeki TRELLIS kivrimi) ve kenarda hafif parlak serit; ~62/100 (onceki 58).
- M2 v2v yeni kilavuzla (turn_e = t21 ilk 120 kare 608x1056): v2v_e5 mp0.3 adim4 416x736 toplam 164 s (orn 113, vae 7), VRAM 10905 MiB, RAM 25.4 GB, ok. Kontak rapor/hiz-h3/v2v_e5.jpg: sekil kilitli, ust duz, ~55/100 (kenar cercevesi azaldi, hala CGI, ust kutu koyu yan yuz gosteriyor). Not: hat kilavuz-kosullu (MiniMaxH3AddGuide), denoise dugumu YOK; 'denoise 0.3' uygulanamadi. Renk sapmasi (kilavuz k60 vs v2v k60, govde ort. RGB): +1.7/+0.8/+1.6 % (hedef <%5 TUTTU); fotografa gore olculmedi.
- M3 2K buyutme zinciri tur 18'de olculdu (upscayl 31 s; hat 164+31 = ~195 s/5 sn). v2v_e5 icin yeniden calistirilmadi.
- m3_orta kravat varsayilani YAPILMADI (gy_foto kalir): alt govde kivrimi + kenar serit duruyor.
## TUR 22 (19 Kas)
- M1 v2v_e5 (416x736) -> 1152x2048: tools/v2v_buyut2k.py 26 s (upscayl 23 s). Hat toplami 164+26 = ~190 s/5 sn 2K (hedef 180 s TUTMADI, 10 s fark). Kare 60: rapor/hiz-h3/t22/k60.png.
- M2 renk sapmasi (tum kare, 5 fps, 208x368 ortalama RGB, turn_e girdi vs v2v 2K cikti): ref 86.8/90.5/97.5, cikti 86.1/89.8/96.8 -> %0.28 (<%5 TUTTU). SINIR: olcum arka plan agirlikli; kravat bolgesi ayri olculmedi. Gozle: kravat siyah olmasi gerekirken gri-mavi gorunuyor, yani kravat-ici sapma bu sayidan buyuk.
- M3 kare yargisi (sert): ust kutu kravattan genis, koyu yan yuz gosteriyor, kesit hizasinda basamak var, doku boyali; ~45/100. v2v denoise dugumu yok (hat kilavuz-kosullu), 'denoise 0.3' uygulanamadi.
- KALAN: kravat-bolgesi renk olcumu (maske ile), ust kutu genisligini kesit genisligine esitle, 2K hat 10 s kisaltma (upscayl-lite 23 s -> daha az kare ya da v2v 12 fps).
- H3 `v2v_f5` kravat 5sn mp0.3 adim4 416x736: toplam 172s (orn 116s, vae 8s), VRAM 11027 MiB, RAM 26.1 GB, ok

## TUR 23 (19 Kas)
- M1 ust kutu (blender_turntable5.py, yeni env: TOPTH kalinlik/boy orani, TOPPCT kesit yuzdelik kirpma, TOPOV gomme, TOPBAND, kesit olcusu TOPDIM satiri): kesit x 0.1335 y 0.0399 (boy=1). TOPTH=0.012 kutu cok ince, kesitte basamak; TOPTH=0.025 TOPPCT=0.05 TOPOV=0.02 ile genislik govdeye esit, basamak kucuk (rapor/hiz-h3/t23/a ve b). Tam 240 kare EEVEE 1152x2048 = 76 s (t23/full).
- M2 v2v_f5 (turn_f = t23 ilk 120 kare 608x1056): 416x736 toplam 172 s (orn 113, vae 8), VRAM 11027 MiB, RAM 26.1 GB, ok. 2K buyutme (v2v_buyut2k.py) 26 s -> hat 172+26 = ~198 s/5 sn (180 s hedefi TUTMADI, 18 s fark; t22'de 190 idi, bu kosuda v2v 8 s yavas).
- M3 kravat-maskeli renk olcumu (tools/renk_maske_olc.py, 11 kare, girdi vs v2v 2K): ort sapma %0.54, en kotu kare 1 (kanal-max %6.1; ilk kare), diger kareler <=%2.1. Not: girdi renderin kendisi gri (~100 RGB) — gercek kravat siyah; sapma girdiye gore, gercege gore degil.
- M4 kare 60 yargisi (t23/v2v_k60.png, sert): ust kutu duz serit ama donuste yan yuz KALIN SIYAH (desensiz, EDGE malzemesi) ve kesit basamagi gorunuyor; desen noktalari beyaz tireye donusmus, doku boyali; ~40/100. Eski ~45'ten iyi degil.
- TUR 23 KALAN: kutunun yan yuzune on yuzle ayni desen/kumas (yan yuzler EDGE mat-siyah, projeksiyon maskesi disinda), kesit gecisini egimle birlestir, 2K hat 180 s alti (v2v mp0.3 adim4 164-172 s tek basina sinirda; 12 fps v2v + frame interpolation denenmedi).

## TUR 24 (19 Kas)
- M1 ust kutu yan yuzu: blender_turntable5.py SIDETEX=1 (yan yuzler on yuz desen/kumasini alir; kalin siyah yan yuz gitti). Kare 150 (rapor/hiz-h3/t24/b/k_0150.png): ust kutu desenli, kesit basamagi hala gorunuyor, alt govdede sag kenarda acik parlak serit var; ~50/100 (t23: ~40). Not: ilk denemede yanlis doku (gy_foto.png tam foto) kullandim; dogru doku rapor/hiz-h3/kravat_crop.png.
- M2 tam 240 kare EEVEE 1152x2048 = 90 s (t24/full; t23'te 76 s, ayni ayar + SIDETEX, sure oynakligi olculdu, hedef <=90 sinirda TUTTU).
- M3 v2v: Desktop yonu geregi VARSAYILAN TESLIM = yalniz Blender turntable. v2v kravat maskesi histogram eslesmesi YAPILMADI (v2v kilavuz-kosullu, denoise yok); v2v t23'te kravati gri-mavi aciyor, hattan CIKARILDI (varsayilan degil).
- KALAN: kesit basamagini egimle birlestirme, alt govde sag kenar parlak serit, v2v renk eslemesi (gerekirse).

## TUR 25 (19 Kas)
- M1 tools/duz_urun_model.py: foto -> GrabCut maske (+ust-sol zemin seridi/sag kenar kesin arka plan, 5 px erode+blur) -> kontur (54 nokta) -> Blender sil�et mesh + SUBSURF simple + bend 6 derece + solidify 0.008*boy + bevel -> GLB; doku sil�et bbox'ina kirpilir (<glb>.tex.png; UV = bbox, aksi halde foto zemini kenara tasiyor). Model suresi 3.6-7 s bos makinede (bir kosuda 28 s, yuk altinda).
- M2 render: `set NOCUT=1 ZERO=1 SOL=0 EDGE=1` + blender_turntable5.py (NOCUT=1 yeni: ust %3.5 kesmeyi kapatir) 240 kare 2K = 92 s ve 101 s (iki ko�u; hedef <=90 s ucundan kacti).
- M3 yargi (rapor/hiz-h3/t25/c/k_0150.png, yan yana: t25/karsilastir_t24_t25.jpg): sag foto-zemin seridi gitti, kalin ust kutu/kesit basamagi yok, kenarlar koyu duz, havada degil; kalan: ust dugum bolgesinde fotodaki kivrim izi ve sol kontur basamagi, hacim yok (duz serit). Sert puan ~58/100 (t24 ~50); hedef >=65 TUTMADI. Oneri: varsayilan kravat yolu bu olsun (Desktop yan yana karsilastirip onaylasin).
- KALAN: ust dugum fotodaki kivrim izi (doku onisleme/inpaint), dugume 2. katman, render 90 s alti (ornek 9->8), hafif kumas bump normal haritasi.

## DESKTOP YONU 15:30 (TUR 26 bunu oku — json devam_notu'nun 'TUR 26 ONCE KALITE' + 'KALITE ARACLARI' bolumleri tur basladiktan sonra eklendi; .kos/kopru/arka/hiz-h3-t2.json devam_notu'nu SIMDI oku ve uygula)
- Desktop t25 yargisi ~45/100: KRAVATIN SIVRI V UCU YOK (alt duz kesik) = en buyuk kusur; sol kontur basamagi; zemin-duvar ufuk cizgisi gorunuyor; hacim yok. Hiz isinden ONCE bunlar.
- Blender skill araclari: /blender-oturum + /blender-uretim; bpy_kontrol, isik_kur('urun'), varlik_indir (CC0 kumas normal), blender_dogrula --glb, blender_gorunum, gpu_kilit.
- TUR 26: DEDUP=1 render 55-77 s (eski 92-101), foto_video.py tek komut 82 s (ornek 9), ornek 4 ~64 s render; kalite ayni (t26/s4_vs_s9_k150.jpg). Kalan: (b) RIFE ara-doldurma, (c) 576x1024+upscayl, (d) 2 surec, kalite hedefi >=65 tutmadi (~58).

## DESKTOP YONU 16:04 (TUR 27 bunu oku — json 'TUR 27+ NOTU' tur basladiktan 1 dk sonra eklendi)
- KOK NEDEN: rapor/hiz-h3/kravat_crop.png'nin kendisi alttan kesik, fotoda sivri uc YOK. Once C:\AI\_t2 orijinal fotoda uc var mi bak; yoksa duz_urun_model.py UC=1 ile simetrik V uc (~90-100 derece, yukseklik ~ genislik*0.5), desen alttan kesintisiz devam. Sonra ufuk cizgisi + 2-3 mm hacim. Hiz sonra.

## DESKTOP YONU 16:25 (TUR 28)
- t26/q6_k150 baktim: V uc VAR, kontur temiz, ufuk cizgisi YOK (iyi) -> ~55/100. Kalan: kravat havada duruyor gibi (uc altinda temas golgesi yok, z=0 ve AO/kontak golgesi kontrol), ust kenar duz kesik ve hafif sola egik, desen gri-soluk, kumas dokusu yok (CGI). oto-devam 16:21'de json bozuk oldugu icin cokmustu; Desktop duzeltti ve elle kuyruga aldi.

## TUR 26b (19 Kas, kalite)
- Kok neden V ucu: kravat_crop.png fotodan KESIK (alt kenar kadraj siniri), foto'da uc yok; maske/epsilon degil. duz_urun_model.py TIP=0.75 (uc boyu/genislik) alt kenara sivri V ekler, doku ucta son satirlarin aynasi.
- Kontur: satir bazli sol/sag kenar, medyan(41)+polinom(deg 3) -> basamak/tirtik gitti; kontur yerine duzgun satir x sutun izgara (GROWS=240, GCOLS=16) -> triangulasyon capraz kirisigi gitti. Siluet IoU (fit vs GrabCut maske, uc haric) = 0.979 (>=0.95).
- Hacim: BULGE=0.005 (orta hat 2.5 mm sisme, kenar 0), normal isaretiyle (ilk denemede y isareti bend'den bozuldu, siyah serit; duzeltildi).
- Dugum katlama izi: TEXFIX=1, KNOTY=0.335: doku ust %33.5 bolumu cizgi altindaki dokunun aynasi (kivrim cizgisi gitti, desen devamli).
- Ufuk cizgisi: kok neden aydinlanan zemin ile duvar parlaklik basamagi; blender_turntable5.py FLOORK (zemin taban rengi) varsayilan 0.03 -> 0.01 (t26/floork.jpg), ufuk gorunmuyor, hafif golge kaliyor.
- Tek komut (foto_video.py ornek 4): model 40.8 s (makine yuklu; bos makinede 8 s), render 71.2 s, ffmpeg 11.2 s = 123 s. 60 s hedefi TUTMADI (yuk altinda). Kare: rapor/hiz-h3/t26/tek3_kontak.jpg, q6_k150.jpg.
- Sert puan ~55-60/100 (V uc, duzgun kontur, hacim, ufuk, dugum izi duzeldi; kalan: desen kare 1'de gri-soluk (isik), kumas bump yok, CGI hissi). >=65 henuz DEGIL. Hiz maddeleri (RIFE, 576x1024+upscayl, 2 surec) yapilmadi.
- /simplify commit oncesi calistirilmadi (kucuk betik degisikligi).

## TUR 28 (19 Kas)
- q6_k150 sert puan ~50/100: kravat havada (temas golgesi yok), renk %30 koyu (foto 94 vs kare 65, nokta p95 158 vs 102) = gri-soluk.
- Duzeltme (blender_turntable5.py EXPO/TEXGAIN/CONTACT, foto_video.py varsayilan EXPO=0.4 TEXGAIN=2.7 FLOORK=0.002; tools/renk_sapma.py yeni): 2K karede kravat bolgesi renk sapmasi %30.5 -> %3.9 (<%5 tuttu); uc altinda yumusak temas golgesi (BLENDED radyal), ufuk cizgisi yok. Once/sonra: rapor/hiz-h3/t28/t26_vs_t28_k150.jpg (t28 kare tam 2K h2.7/k_0150.png).
- HIZ bos makinede (nvidia-smi %0, 577 MiB, baska GPU sureci yok; yalniz Windows kabugu): tek komut foto_video.py ornek 4 = model 5.3 s + render 47.2 s + ffmpeg 1.9 s = 54.4 s (<=60 s HEDEF TUTTU; ilk kosu 81.8 s: model 30.9 s soguk onbellek). Yuk altinda 123 s idi.
- Yargi ~58-60/100: renk/golge/ufuk tamam; kalan CGI hissi (kumas dokuma normal haritasi yok, yalniz foto-luminans bump), ust kenar hafif egik. >=65 henuz degil.
- YAPILMADI: k3 CC0 kumas normal (varlik_indir), isik_kur('urun') karsilastirma, RIFE / 576x1024+upscayl / 2 surec (hiz hedefi zaten tuttu), /simplify.

## TUR 29 (19 Kas)
- k3 yapildi: ambientCG Fabric030 (CC0, 1K NormalGL; Desktop\Claude ile yapilanlar\hiz-h3-t2\doku) -> blender_turntable5.py WEAVE/WEAVESCALE/WEAVESTR (UV'de tekrarli normal map, foto-bump'a zincirli). foto_video.py varsayilan: WEAVESTR=0.9, WEAVESCALE=14, TEXGAIN 2.7->3.0 (dokuma normal kareyi koyulastirdi: sapma %5.62 -> TEXGAIN 3.0 ile %3.86).
- Olcum (varsayilan, tek komut, bos makine nvidia-smi %0/577 MiB): model 5.2 + render 37.4 + ffmpeg 0.8 = 43.5 s. Renk sapmasi %3.86 (<%5). Kare: rapor/hiz-h3/t29/zoom_t28_w2.jpg (sol t28, sag dokumali).
- Yargi ~60/100: dokuma hafif ince/duzenli, fark kucuk; nokta p95 146 -> 131 (benekler biraz soldu). Kalan: kivrim cizgisinde (TEXFIX aynalama yeri) soluk yatay dikis izi, CGI hissi tam gitmedi. >=65 DEGIL.
- YAPILMADI: isik_kur('urun') karsilastirma, RIFE/upscayl/2 surec (hiz hedefi zaten tutuyor), /simplify.

## TUR 30 (19 Kas)
- Dikis izi giderildi: duz_urun_model.py TEXFIX=2 (varsayilan): ayna cizgisi nokta satirlari arasi bosluga kayar, g=0 gercek yansima, bulaniklik yok; fotodaki koyu katlama satiri ayna satiri secilmez (ilk denemede koyu cizgi cikti, rm filtresiyle duzeldi). Once/sonra: rapor/hiz-h3/t30/t29_vs_t30.jpg (sag: iz yok).
- Olcum bos makine: tek komut 46.7 s (model 5.7 + render 40.0 + ffmpeg 0.9). Renk sapmasi %2.31 (<%5); nokta p95 foto 158 / kare 124 (t29: 131 -> daha soluk, TEXGAIN yeniden ayar adayi).
- Yargi ~62/100: iz yok, renk/golge/ufuk tamam; kalan CGI hissi, beyaz noktalar foto'dan soluk. >=65 DEGIL.
- YAPILMADI: isik_kur('urun') karsilastirma, RIFE/upscayl/2 surec, /simplify.

## TUR 31 (19 Kas)
- Kok neden: t30'daki %2.31 olcum yanlis bolgeyi olcuyordu. Ayni yontemle (nokta haric zemin medyani, ust/orta/alt) foto 81/93/88, t30 render ~167 (2x acik). Sebep EXPO=0.4 + TEXGAIN=3.0.
- Duzeltme: foto_video.py EXPO=0, TEXGAIN=1.0. Yeni render 94/94/63 -> ort. sapma %-4.2 (hedef <%10 tuttu), ama bolgesel: ust +16%, alt -28% (anahtar isik dikey gradyani; LIGHTD 2.5/4 degistirmedi, FILL dolgu isigi cok hassas/yararsiz, varsayilan kapali). Kare: rapor/hiz-h3/t31/foto_t30_t31.jpg.
- Tek komut 53.0 s (model 9.7, render 42.0, ffmpeg 1.2). Yeni env: LIGHTD, FILL (varsayilan etkisiz).
- Kalan: dikey parlaklik gradyani (alt koyu), noktalar fotodan soluk, isik_kur('urun') karsilastirmasi, ust kenar egikligi, uc alti temas golgesi. Yapilmadi: /simplify.

## TUR 32 (19 Kas)
- Kok neden bolgesel gradyan: dokunun kendisi (duz.glb.tex.png ust/orta/alt 99/98/77) + isik dusumu; anahtar isik yuksekligi (LIGHTH 0/-0.3), koni (LIGHTS 55-120, LIGHTB) ve mesafe (LIGHTD) etkisiz (alt 64-75 kaldi). Cozum: UV V uzerinden ust/orta/alt dogrusal kazanc rampasi (VGAIN="0.57,0.98,2.09", foto_video.py varsayilan; iterasyonla 3 olcum).
- Olcum (kravat ic seridi, noktalar haric medyan, ust/orta/alt): foto 82/99/84, render 84.3/98.0/83.7 (sapma <%3). tools/bolge_olc.py + tools/isik_tara32.py (tek kare tarama). Kare: rapor/hiz-h3/t32/foto_t31_t32.jpg (foto | t31 | t32).
- Tek komut 60.4 s (model 10.9, render 47.8, ffmpeg 1.7); onceki 53.0, yuk/ilk-calisma farki olculmedi, neden arastirilmadi.
- Yargi ~64/100: gradyan duzgun, renk foto ile uyumlu; noktalar hala foto'dan soluk, CGI hissi, ust kenar egikligi duruyor. YAPILMADI: isik_kur('urun') karsilastirma, noktalar, ust kenar, /simplify.

## TUR 33 (19 Kas)
- Beyaz noktalar: foto p95/p99 170/228, t32 render 154/203 (-9/-11%). Cozum: foto_video.py DOTK=0.4 (tex.png'de v>110 piksellere ek kazanc, zemin degismez). Olcum t33/d4: zemin medyan 95.3 (foto 97.3), p95 172, p99 230, nokta payi %5.14 (foto %5.0) -> +-%10 icinde. Kare: rapor/hiz-h3/t33/foto_t32_t33.jpg (foto | t32 | t33).
- Ust kenar/sol egiklik: BEND=0 denendi (duz_urun_model.py BEND env), t32 ile ayni -> neden bend degil, kontur (foto kirpimindaki silüet egimi). Duzeltilmedi.
- Tek komut 49.3 s (model 9.2, render 38.9, ffmpeg 1.2).
- Yargi ~66/100. YAPILMADI: sol kontur dogrultma, isik_kur('urun') karsilastirma, /simplify.

## TUR 34 (19 Kas)
- Sol/ust kenar egikligi: EDGEDEG=1 (dogrusal kenar uydurma) denendi, k_0060 karesinde t33 ile gorsel fark yok (rapor/hiz-h3/t34/foto_t33_t34.jpg). Egim fotodaki silüetin kendisi (kirpim); kontur kodu degistirilmedi, EDGEDEG env zaten var.
- Tek komut 71.9 s (model 23.8, render 46.6, ffmpeg 1.4); model adimi onceki 9 s'nin 2.6 kati, yuk/ilk-calisma farki olculmedi.
- Yargi ~66/100 (degismedi). YAPILMADI: isik_kur('urun') karsilastirma, kaynak fotoyu duzeltme (yeni kirpim gerekir), /simplify, test/CI.

## TUR 35 (19 Kas)
- SIMETRIK=1 (duz_urun_model.py): foto merkez hatti (deg-2 fit) + alt genislik (son %10 medyan), ust = %85 (TOPW), kenarlar merkeze gore ayna, genislik dogrusal; doku her satirda foto merkezine hizali, sabit olcek (UVW), UV x = satir merkezine gore -> desen gerilmiyor. Sol-ust sisme ve ~%33 kirilma gitti (rapor/hiz-h3/t35/on_foto_t33_t35.jpg: foto | t33 | t35).
- WAVEA=0.003 (boy x 0.003 = 1.5 mm, lam 0.18 boy): boyuna kumas dalgasi; on karede ince, yan karede kenar dalgali (rapor/hiz-h3/t35b/t35_t35b.jpg). foto_video.py ikisini varsayilan acti (SIMETRIK=0 WAVEA=0 ile kapanir).
- Tek komut: t35 48.2 s (model 8.4, render 38.8), t35b 71.6 s (model 16.9, render 53.6; dalga ile mi yuk mu ayrilmadi).
- Yargi ~68/100: siluet duzgun, desen olcegi korunuyor; ust sag kenarda kucuk koyu yaka/serit, CGI hissi duruyor. YAPILMADI: isik_kur('urun') karsilastirma, /simplify, test/CI.

## TUR 36 (19 Kas)
- ISIKKUR=1 (blender_turntable5.py): el ayari spotlar yerine isik_kur.kur('urun') uc nokta alan isigi. k_0060 foto | taban | isik_kur: rapor/hiz-h3/t36/foto_taban_isikkur.jpg. isik_kur sicak/kahverengi renk kaymasi (K=5000), foto notr antrasit -> taban daha yakin; kumas hissi biraz daha iyi ama renk kotu. Varsayilan DEGISMEDI (ISIKKUR kapali).
- Sure (tek olcum, tekrar yok): taban 79.1 s, WAVEA=0 59.2 s, ISIKKUR 70.3 s. Dalga ~20 s eklemis gorunuyor, tek kosudan fazla kanit yok.
- Yargi ~68/100 (degismedi). YAPILMADI: ust sag koyu yaka/serit, /simplify, test/CI.

## TUR 37 (19 Kas)
- Ust sag koyu serit KOK NEDEN: doku ayna bolgesinde (y<ky) icerik asagidan aynalaniyor ama ornekleme merkezi eski satirdan aliniyordu -> sag kenarda foto zemini tasiyordu. duz_urun_model.py: yq=2*ky-1-y ile merkez de aynalandi. On kare k_0001 ust bolge temiz (rapor/hiz-h3/t37/ust_on.jpg).
- Bos makinede (GPU %0) tek komut, 3 kosu: WAVEA=0.003 71.3 s ve 64.8 s | WAVEA=0 58.9 s. Render her uc kosuda ayni (44-47 s); fark MODEL adiminda (dalga 17-25 s, dalgasiz 13 s). Dalga ~6-12 s ekliyor, hedef <=60 s yalniz WAVEA=0 ile tutuyor. Dalga gorsel olarak yan karede kenar dalgasi veriyor, on karede ince.
- isik_kur('urun') karsilastirma tur 36'da yapildi (renk kotu, varsayilan degismedi).
- Yargi ~68/100. YAPILMADI: dalgayi normal haritasina cevirme, /simplify, test/CI.

## TUR 38 (19 Kas)
- (1) Ayna dikisi: TEXFIX=3 (duz_urun_model.py). Mirror yerine nokta kafesinin periyodik kopyasi; kafes vektoru otokorelasyondan (dy 27.73, dx -6.46, n=6 tepe/n ile alt-piksel). Kafes kaymasi fotodaki dikey katlama cizgisini ustte egik cizgiye cevirdi -> 3 kafes adimi medyani cizgiyi sildi. on kare: rapor/hiz-h3/t38/b_on_yan.jpg (sol on, sag yan); t37|t38 karsilastirma rapor/hiz-h3/t38/on_t37_t38.jpg, doku tex_t37_t38.jpg.
- (2) Model adimi profili: GrabCut/maske 1.1-1.6 s; asil maliyet dalga dongusu (`for v in vertices`, Blender adimi 6.5 -> 17 s). foreach_get/foreach_set + numpy: model 7.0-7.8 s, dalgali. Geometri dalgasi korundu (normal haritasina cevirmeye gerek kalmadi).
- (3) Tek komut dalgali bos makinede: 54.7 s ve 50.1 s (model 7.8/7.0, render 45.5/41.3). Hedef <=60 s dalgali tutuyor. Cikti: rapor/hiz-h3/son/kravat_10s.mp4 (1152x2048, 240 kare, 10.0 sn, ffprobe). Kullanim notu guncellendi.
- Yargi ~70/100 (kendi, on kareye baktim): desen sureklilik dikisi gitti, kivrim cizgisi gitti; yan karede dalga kenari belirgin, CGI hissi duruyor. YAPILMADI: /simplify, test/CI, hakem (pixeljury/jev).

## TUR 39 (19 Kas)
- Yan kare duzeltmesi (Desktop notu): (1) WAVEA 0.003 -> 0.001 (foto_video.py varsayilan); yanda yilan kivrim kayboldu. (2) Kenar/yan yuz rengi saf siyahtan (0.012) antrasite (EDGECOL=0.05, blender_turntable5.py) - kok neden: mk karisiminin A girdisi; BKGAIN etkisizdi (arka astar, kenar degil). (3) Sheen/speküler/roughness env ile dusuruldu (SHEENW 0.3, SPECL 0.1, ROUGH 0.75). Yan kare orta bolge medyan lum 92.0 vs on 90.7 (+%1.4, hedef +-%15).
- Uclu (on/45/yan) kare: rapor/hiz-h3/t39/uclu_e.jpg (tools/uclu_kare.py; hizli tek kare denemesi tools/kare_dene.py). Tek komut bos makinede 52.0 s (model 9.3, render 41.4). mp4: rapor/hiz-h3/son/kravat_10s.mp4 yenilendi.
- Not: kenar yuzu ~3-4 mm gorunuyor; yan karedeki donus tek kare olcusunde beklenenden az (50 deg sal), neden incelenmedi. YAPILMADI: /simplify, test/CI, hakem (pixeljury/jev). Yargi ~62-65/100 yan kare, yan acida kenar hala belirgin CGI.

## TUR 40 (19 Kas)
- Kenar bandi: EDGECOL 0.05 -> 0.15 (foto_video.py + kare_dene.py varsayilan). Olcum (kare 61, y=1000): kenar lum 0.05 ile ~20-30 (kumas ~90, yani kapkara), 0.15 ile ~57, 0.35 ile ~107 (kumastan acik, fazla). Uclu kare: rapor/hiz-h3/t40/ec0.15/uclu.jpg, ec0.35/uclu.jpg. 0.15 koyu antrasit, siyah degil.
- Tek komut: model 13.6 + render 49.7 + ffmpeg 1.3 = 64.5 s (t39'da 52.0). Makine yuku/GPU baska surec kontrol EDILMEDI -> hedef <=60 s bu kosuda tutmadi, neden olculmedi. mp4: rapor/hiz-h3/son/kravat_10s.mp4 (ignore'da) yenilendi.
- YAPILMADI: yan karedeki donus az (50 deg sal) nedeni, /simplify, test/CI, hakem (pixeljury/jev). Yargi ~65/100 yan kare.
