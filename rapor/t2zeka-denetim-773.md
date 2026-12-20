# T2Zeka 5 iş denetimi — tur773 (Ömer 20 Ara 18:01: "planlarda kalan her yeri bul, her tur 5 işin hepsini kapat")
Kaynak: t2zeka-kontrol.md (29 satır), t2zeka-plan-5.md, t2zeka-son-plan.md, t2zeka-plan-durum.md. Skill: departman-surec-plan (kabul kriteri yazılmadan yapım yok).
Kural: her tur aşağıdaki AÇIK maddelerin HEPSİNE somut adım + ölçü + gözle bakış; GPU kapalıysa o işin CPU adımı atılır.

## Kapanmış (kanıtlı, dokunulmaz)
1.1 · 3.2 · 3.4 · 4.1 · 4.2 (a11 kalır) · 5a · 5c1 · 5c2 (.006) · 5c3 · 5d (denendi-tutmadı) · 5f1 · 3.1 ASKIDA (açılma koşulu: saç şeridi üretimde çözülürse → 2.1 saç ayrı parça ile bağlı)

## AÇIK — iş başına
### İş 1 (benek / görünür kusur)
- 1.2 bacak-etek sınır çizgisi: tur623'ten beri izlenmedi (EKSİK). Kabul: h7 teslim cel 0/45/90'da sınırda çizgi yok, saç dE değişmez.
- 1.3 Yunli: tur733 Opus 29 "sınırda; 225/315° baldır arkasında gri çizgi kaldı" — sonrası yalnız md5 (EKSİK). Kabul: 225/315° renderda gri çizgi yok, gri_ic <.05, Göz kötüleşmez.
### İş 2 (hız + saç ayrı parça)
- 2.1a uçtan uca süre ≤10 dk: e2e25 1026.4 s (KARŞILANMADI; tur733'ten beri adım yok — EKSİK). Kırılım: 3 tohum 475.7 s + beyin onarımı 152.1 s + zincir 104.4 s. Kabul: boş makinede ≤600 s.
- 2.1b saç ayrı parça: maske v4 (ön tutamlar eksik) → saçsız gövde + ayrı saç üretimi → kol60 kapısı + görsel.
- 2.2 her tur bir bit-eşit Rust hızlanma: son adım tur727 (EKSİK). Kabul: profil → port → diff/gate → suite.
- §3 Bölgesel koşu 21 dk (>10 dk kapısı).
### İş 3 (gölge/cel)
- 3.3 etek lacivert/lavanta şerit (etek770, render maskesi).
- 4a KISMİ: cel shader malzemesi + retopo (plan-durum).
### İş 4 (LoRA — 4 oyunun tüm karakterleri, 341 karakter veride)
- plan-5 H4/L3: yapı (E3) ve doku (E4) LoRA hiç eğitilmedi (EKSİK); L1 geometri kapısı (Chamfer/F-score) karar yoluna bağlanmadı (EKSİK). Kabul: L1 kapısı kurulu; E3 yapı LoRA L2 tarifiyle (birikim 8, tek kosinüs) eğitilir, 6 test + h7'de L1 kapısıyla karar.
- §5 asıl engel notu: lisanslı veri — mevcut 341 karakterle devam.
### İş 5 (baş süsü + yüz)
- 5b yüz: şakak saç şeridi taşması, dudak pikseli, boyun dişli gölge.
- 5c4 Opus ≥70: baş süsü 52'de kaldı (EKSİK, kuyrukta yoktu).
- 5c5 h7 kafasına takma: tak773 ezilen 182 (>150), render bekliyor.
- 5e retopo/UV/bake: yalnız md5 izleniyor; kapılar geçti mi son durum yazılı değil → bir kez doğrula.
- 5f2 bekleyen skill 6 (blender-modeler, character-artist, cloth-sim, hair-groom, retopology, sculpting): her tur en az biri hatta denenir.
