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
