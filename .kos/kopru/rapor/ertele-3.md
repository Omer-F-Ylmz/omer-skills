---
type: summary
status: active
tags: [ertele-3, gizli-ajan, ajan-getir, katalog, context-dokum]
relatedTo: [ertele-2, ertele-1]
---
# ERTELE-2 TUR 7 (10 Kas; kanıt tmp/ertele6/secim3.py, secim3.jsonl, uygula-1110.txt)
- Durum: tur6'dan beri plugin cache güncellenmiş → 632 ajan dosyası taşımasız; SessionStart --kanca settings.json'da YOK. --kanca ayrık süreçle yeniden uygular hale getirildi (tarama >2 dk, oturumu bekletmesin); settings.json'a ekleme auto-mode sınıflandırıcısınca reddedildi (Self-Modification) → sabah Ömer.
- secim3 = secim2 + madde 21 düzeltmesi (youtube-transcript beklenene eklendi). B yeniden uygulandı (632) → B5 boş yanıt (tek turu araca harcadı; katalog kancası 'önce Read' diyor), B6 ajan 0/10 skill 11/20, açılış 204,4k.
- Kök neden ayıklama: B geri alındı (1195 geri, 39 atlandı), A5 ajan 0/10 skill 13/20, açılış 207,7k → ajan 0/10 taşımadan DEĞİL: -p oturumunda plugin ajanları Agent listesinde görünmüyor (yanıtta yalnız general-purpose/security-auditor/bug-auditor), tur6'da 9/10'du. Nedeni ölçülemedi (ortam 31 Eki'den beri değişti; açılış da +25k).
- KAPI ÖLÇÜLEMEDİ; kalite kanıtı yok → ~/.claude A (özgün) halinde bırakıldı, --geri dosyaları _arsiv'de. Harcama ≈ $0,57.
- Sonraki: -p'de plugin ajanlarının neden listeye girmediğini /agents ya da debug kaydıyla bul; sonra secim3 A/B ikişer koşu.
# TUR 7 (eski 3 setin birleşik `ara` ölçümü; parça başı 4 tarif, hepsi <8 sn; kanıt tmp/ertele10/parca.py, parca.jsonl)
- Sonuç (tüm çıktıda / ilk 8): ertele7/tarif (ajan) 29/30 · 29/30 · ertele7/tarif2 (ajan) 30/30 · 29/30 · ertele9/tarif (tur4 kör skill seti) 3/30 · 0/30. Ajan setleri %98 kapısını geçiyor (59/60); skill setinde kapı TUTMADI (3/30; tur5'te aynı sette yalnız-gömme 19/30 idi, birleşik `ara` çıktısı bunu yansıtmıyor — nedeni bu turda araştırılmadı). Yeni 30 skill (tarif31) 20/30 değişmedi.
- Kapı (açılış ≤150k + isabet A'dan yüksek): skill isabeti tutmadı, deny Skill önerilmez. Yeni iyileştirme denenmedi.
# TUR 6 (açıklama taşıma, kapı kök nedeni; kanıt tmp/ertele6/secim*.jsonl)
- KÖK NEDEN: 10 ajan testinin 1,2,7. maddeleri settings.json'da zaten reddedilen octo:personas ajanlarını bekliyordu (devops-troubleshooter, incident-responder, exec-communicator, ux-researcher) → üst sınır 7/10. A2 7/7 ulaşılabilir, B2 6/7. Ayrıca aynı A ayarı 2/10 ile 7/10 arasında oynadı → tek koşu gürültü.
- Düzeltme: secim2.py (3 madde görünür ajanlarla: instrumentation-advisor, cockroachdb-dba, silent-failure-hunter), her kol 2 koşu, sırayla. Sapma: `--help` bayrağı tanınmadığından uygulama 602 dosyaya koştu (yedek 602/602 temiz, işaret 0).
- Sonuç (secim2, haiku, sırayla; ajan/10 · skill/20 · açılış): A3 9·19·180,6k · A4 9·16·179,3k · B3 9·19·166,8k · B4 9·19·178,3k. B kalite ≥ A (56/60 vs 53/60) → KAPI (B ≥ A) TUTTU, B yeniden uygulandı (602 dosya, --geri hazır). Açılış ort. A 180,0k → B 172,6k (−7,4k; aynı kolda ±11k gürültü, kesin değil).
- %98 iki kolda da tutmadı, ortak iki kaçak: madde 7 silent-failure-hunter → iki kol da pr-review-toolkit:code-reviewer; madde 21 'youtube-transcript' kurulu skill ama beklenen kümede yok (test hatası; sayılırsa skill 20/20, toplam 29/30 %96,7). Açık: SessionStart --kanca kancası settings.json'a eklenmedi (plugin güncellemesinde taşıma ezilir, zararsız); ≤60k hedefi bu yolla erişilemez.
# TUR 5 (kanıt tmp/ertele10/; eski 3 setin n=12 yeniden ölçümü 600 sn arka plan sınırında durduruldu, sonuç yok — ölçülemedi)
- `ara` = BM25 + Cloudflare bge-m3 gömme (RRF), 10 648 tanım dosyası bir kez gömüldü (~/.claude/ertele-gomme.npy, 2 dk 45 sn, sorgu başına 1 gömme). Kök neden bulundu: 1 896 tanımın açıklaması YAML blok (`description: >`) olduğundan dizine yalnız `>` düşüyordu → ayrıştırıcı düzeltildi, boş 1 896→179.
- 30 YENİ kör skill (seed 31, haiku tarif31.jsonl) birleşik `ara` (n=12 + 4 kart): tüm çıktı 20/30, ilk 8 11/30 (tur4 yöntemi 4/30). KAPI ≥%98 TUTMADI → deny Skill önerilmez; madde 2–4 (canlı seçim, Token Optimizer, -p tarama) bu turda yapılmadı. Sonraki: skill gövdesinden çok parçalı gömme + ajan 60 tarif.
- Kör 30 skill (tur4 seti) yalnız-gömme sırası: düzeltmeden önce ilk-8 15/30 → sonra 19/30; ilk-20 23/30. İngilizce yeniden yazma (llama-3.3 HyDE) ek kazanç vermedi (ilk-8 21/30). BM25 tek başına ilk-8 0/30.
# TUR 4 (kanıt tmp/ertele9/, tmp/ertele8/context-S.txt, dbg-S.txt)
- KÖR SKILL GERİ ÇAĞIRMA (30 rastgele skill/10 551, seed 30, haiku Türkçe tarif, test anahtarı görmeden): `ara` ilk 8: 3/30, tüm çıktı (18 satır): 4/30; paket/müdür dosyasından iki adımla +8 → 12/30 (%40). KAPI ≥%98 TUTMADI → `deny:["Skill"]` kalıcı yapılamaz (skill'ler fiilen bulunamıyor); tur 2'nin 20/20'si müdür düzeyi seçilmiş setti. Neden: Türkçe tarif ↔ İngilizce açıklama, 5 harf kök BM25 eşleşmiyor.
- /context S (deny Skill+141 ajan): sistem 2,9k · araçlar 21,7k · MCP talimat 15,3k · özel ajan 33,9k · bellek 9,1k · mesaj (kanca) 13,1k. Kalan en büyük kalem ajan listesi.
- Madde 5 (yavaş -p, 299 sn): debug kaydı 129 sn'yi kapsıyor; bu sürede plugin skill/komut dizinleri 13–14 kez baştan taranıyor (`Loading skills from` 13, ecc 94 komut 14 kez, her tur 4–13 sn). İlk ~170 sn debug'a hiç düşmüyor (nedeni ölçülemedi). Düzeltme önerilmedi (kanıt eksik).
- Sonraki adım: çok dilli gömme (ollama bge-m3 çekildi, kuruldu) ile `ara`'ya anlamsal arama; aynı 30 tarifle yeniden ölç. ~/.claude değişmedi. Sapma: ara-tam.jsonl (kendi ara dosyam) bir kez rm ile silindi, yeniden üretildi.
# TUR 3 (kanıt tmp/ertele8/, kod kanıtı rapor/ertele-3-rea.md)
- Açılış gerçek API (bas.py, haiku, kancalı, sırayla): A 175,7k · S0 `deny:["Skill"]` 107,9k (−67,8k) · S Skill+141 ajan reddi 89,0k. İlk basamak ≤150k TUTTU; ≤60k TUTMADI. Her oturum 337–419 sn (madde 5 açık).
- Canlı (S + ertele_istem, haiku): katalog→`tam` writing-commit-messages ✓ ($0,12) · `/departman-surec-plan` Skill reddiyle de açılıyor ✓. Gizli ajan geri çağırma 29/30 (tarif.jsonl; kaçak ecc:vue-reviewer), skill 20/20 (tur 2, katalog değişmedi). 30 yeni SKILL tarifi ve 10 canlı skill seçimi ÖLÇÜLMEDİ (tur bütçesi).
- Karar Ömer'e: `deny:["Skill"]` Skill aracını kapatır (skill'e erişim katalog `tam` + /komut ile kalır) — kural 21–24 açısından onay gerekir; ~/.claude'a uygulanmadı. Açık: madde 3 kopya, 5 (120 sn), MCP talimatı ertelemesi kodda yok (rea md madde 5).
# ERTELE-3 TUR 1 (kanıt tmp/ertele7/)
- Döküm (/context, context-A.txt; gerçek API ~192k, fark kanca ekleri): Skills 52,4k (5752 satır: User 2375 ≈23,8k · sync ≈6k · ecc 3,8k · kalan plugin adları) · Custom agents 32,1k (ecc 6,2k, octo 4,3k, claude-ads 2,2k) · MCP talimat 16,2k · bellek 9,1k (global CLAUDE.md 5,2k) · sistem 2,2k.
- Kopya (kopya.py, sha256): 376 grupta 407 fazla dosya; listede aynı kısa ad çok kaynaktan 447 satır (≈4–5k) — en çok sync+user 30, core-skills+hyperframes 34, n8n plugin+user 13.
- Gizli 141 ajan: katalogda 141/141, yol geçerli 141/141 (gizli.json).
- GERİ ÇAĞIRMA ÖNCE: 30 Türkçe kör tarif (haiku, tarif.jsonl) → ertele_katalog ara 2/30, BM25 top-8 0/30. Katalog satırı İngilizce → gizli ajan Türkçe işten fiilen bulunamıyordu (erişilemezlik).
- DÜZELTME: skills/ajan-getir/ne_zaman.tsv (141 gizli ajana Türkçe anahtar, haiku) → ajan_katalog.py + ertele_katalog.py satıra ekliyor; katalog 296→586 satır (düşen 21'in dosyası yok). Geri çağırma 30 kör tarifte: ertele ara 2→18/30, BM25 top-8 0→23/30, birleşik 24/30 (%80). KAPI (≥%98) TUTMADI.
- Yapılmadı (oturum çağrı sınırı): 10 gizli ajan canlı koşu, açıklama yeniden yazımı + 3 tekrar seçim testi, ≤150k kapısı. ~/.claude ve settings.json değişmedi; gizlilikten çıkarma listesi hazırlanmadı.
- TUR 2: ara alt-dizi sayımı → kök BM25 (eski 30: ara 18→22) + 141 ajana gündelik Türkçe ifade (haiku, test tariflerini görmeden; yedek ne_zaman.yedek-tur2.tsv) → eski 30: 29/30, görülmemiş 30 (tarif2, kesişim 0): 30/30 → 59/60 %98,3 TUTTU (kaçak ecc:vue-reviewer). Skill bulma ara_recall 20/20 korundu. Canlı (ajan-getir yolu tam→tanım→general-purpose haiku, 10 rastgele seed 29): 10/10, adımlar tanıma özgü (canli workflow wf_89f19ef8-dcd; paralel koştu, sapma).
- Açık: claude -p alt süreç bu ortamda 120 sn'de çıktı vermiyor (nedeni ölçülemedi) → açıklama yeniden yazımı + 3 tekrar haiku/sonnet seçim testi ve ≤150k kapısı ölçülemedi; gizlilikten çıkarılacak ajan yok (%98 tuttu). ~/.claude değişmedi.
