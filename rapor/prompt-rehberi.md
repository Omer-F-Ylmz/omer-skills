# Prompt ve kalite rehberi — video + 3D hattı (PROMPT-1, 19 Kas)

## 1. FLUX.2 klein (yazı→görsel, görsel düzenleme)
- Distilled klein (bizdeki `flux-2-klein-9b-Q5_K_M.gguf`, 4 adım, CFG 1): **negatif istem tamamen atılır** (CFG 1'de ComfyUI koşulsuz geçişi yapmaz). BFL resmî: FLUX.2 negatif istemi desteklemez; istenmeyeni olumlu yaz ("not blurry" → "sharp focus, crisp details"; "no people" → "empty scene").
- "no text / no shadow / no other objects" gibi ifadeler pozitif istemde kalırsa model o kelimeyi **çağırabilir**. Yasak: `no`, `without`, `avoid` → karşılığı olan olumlu nitelik yazılır.
- Kelime sırası önemli: **özne önce**, sonra kompozisyon, ışık, renk/beyaz dengesi, lens, malzeme. Distilled için ~150 kelime altı.
- Distilled: tam 4 adım, CFG 1.0 (fazla adım → mumsu/"deep-fried"). Base klein: 20–50 adım, CFG 3.5–5 ve ancak o zaman negatif istem çalışır (daha yavaş; kalite A/B adayı).
- Renk: "neutral 5500K white balance, true-to-life accurate colors"; gerekirse hex renk ("#1B2A4A navy") — FLUX.2 hex'i destekler.
- Düzenleme (referanslı): tek değişiklik söyle + korunacakları say ("keep shape, proportions, colors, materials identical").

## 2. TRELLIS.2 girdisi (görsel→3D)
- Kalitenin ana belirleyicisi girdi görseli. Nesne kadrajın **%60–80**'i (bizim `--kirp 0.85` fazla sıkı → **0.75** dene), ortalanmış, kare.
- Düz/eşit ışık; sert gölge şekil sanılır. Arka plan sade, nesneden net ayrık; tek nesne.
- 3/4 açı + hafif yukarıdan; ince yüzey detayı keskin.
- Parametreler: ss_guidance ~7.5 (yüksek = girdiye sadık), adım artışı kalite/süre dengesi.

## 3. Video modelleri (Wan 2.2 / LTX vb., ileride)
- Bunlarda negatif istem ÇALIŞIR. Resmî Wan negatifi (Çince, ComfyUI şablonu): aşırı doygun renk, aşırı pozlama, statik, bulanık detay, altyazı, gri/soluk genel ton, en kötü kalite, JPEG artefaktı, bozuk el/yüz, kaynaşmış parmak, karmaşık arka plan…
- Video negatif kümesi 4 sınıf: kalite (blur, compression), anatomi, üst yazı (watermark, text, logo), hareket (flicker, jitter, morphing) + kayma (color shift, texture crawl, identity drift).
- Pozitif çerçeve: hareket + kamera + ortam + hız/şiddet.

## 4. Render ve kodlama — "renk kayması / bozulma" kaynakları (prompt dışı)
- **ffmpeg RGB→yuv420p**: matris belirtilmezse BT.601 dönüşür ve etiketsiz kalır; oynatıcı HD'de BT.709 varsayar → kırmızı/turuncu kayma, soluk görüntü. Çözüm: `scale=out_color_matrix=bt709:out_range=tv,format=yuv420p` + `-colorspace/-color_primaries/-color_trc bt709 -color_range tv`. NVENC'te `format=yuv420p` yoksa bt470bg etiketlenir (ffmpeg #11541). → `foto_video.py`'ye uygulandı.
- **NVENC `-cq` tek başına**: `-rc vbr -b:v 0` olmadan bit hızı tavanı kalır, 2K'da blok/bant. → `-rc vbr -cq 18 -b:v 0 -tune hq -spatial-aq 1 -temporal-aq 1` uygulandı.
- **Blender view transform**: bizde `Standard` — parlak noktada sert kırpma (plastik/CGI görünüm). `Khronos PBR Neutral` ürün rengini sRGB taban rengine sadık tutar ve vurguyu yumuşak indirir; `AgX` tonu korur ama renk doğruluğundan feda eder. → `VIEW` env ile A/B (varsayılan değişmedi).
- Doku renk uzayı: renk dokusu sRGB, normal/roughness **Non-Color**.
- Kumaş gerçekçiliği (hakem: "plastik kumaş, köşeli kenar"): taban renk ≤0.8 parlaklık; ince dokuma normali (bump %2–5); Sheen'i dokuma maskesiyle sür (ipek: roughness 0.3–0.45, sheen 0.3–0.5, hafif anizotropi yönü atkı boyunca); kenarda bevel + smooth shading.

## Kaynaklar
- BFL: help.bfl.ai "Does FLUX.2 support Negative Prompting?", docs.bfl.ai prompting reference
- DiffSynth/ComfyUI Klein düğüm notu (CFG 1 → negatif atılır); thundercompute Flux ComfyUI rehberi (adım/CFG)
- fal.ai TRELLIS 2 rehberi; dev.to "10 Trellis 2 tips" (%60–80 kadraj); 3daistudio Trellis 2
- Wan2.2 ComfyUI şablonu (HF stablediffusiontutorials/wan-workflows); veed Wan 2.2 rehberi; invideo negatif istem SSS
- ffmpeg trac #11541; ahosting "washed out"; SO "avoid color shift libx264"
- Blender kılavuzu Displays & Views (Khronos PBR Neutral); julia moller renk doğruluğu testi
- novedge V-Ray kumaş katmanlı yansıma notu
