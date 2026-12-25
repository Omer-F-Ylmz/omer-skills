---
name: jev
description: "Jev (TypeSafe) tipli yargı. Kullanıcı birden çok öğeyi sınıflamak, etiketlemek ya da puanlamak istediğinde (yorum olumlu/olumsuz, commit biçimi uygun mu, yanıt 0-10), kalibre olasılık/güven, 'ikinci görüş', iki metin aynı şeyi mi söylüyor, toplu (batch) yargı ya da bool/choice/score/noul yargı sorusu yazma istendiğinde ÖNCE bunu yükle; elle sınıflama yapma. Tetik: sınıfla, etiketle, puanla, olasılık ver, ikinci görüş, aynı mı, toplu etiket, yargı sorusu, güven bandı, classify, label, score, judge, jev_evaluate, jev_batch."
---

# Jev: tipli yargı

`state` (yargılanan malzeme) + `questions` alır, metin üretmez; her soruya tipli cevap döner.

## Akış
1. Çok öğe, aynı sorular → `jev_batch` (≤200 state). Tek yargı → `jev_evaluate`. Dosya, log, tarama çıktısı → `jev` CLI.
2. Soruları yaz. Biçim:

```json
{
  "state": {"message": "..."},
  "questions": {
    "iade": {"type": "noul", "instructions": "Does `message` ask for a refund?", "criteria": {"true": "...", "false": "..."}},
    "konu": {"type": "choice", "instructions": "...", "criteria": {"fatura": "ödeme, iade", "teknik": null}},
    "ofke": {"type": "score", "instructions": "...", "criteria": ["Sakin", "Gergin", "Çok öfkeli"]}
  }
}
```

   - `state`: string, nesne ya da dizi; yalnız metin. `instructions` zorunlu.
   - `criteria`: noul'da isteğe bağlı; choice'ta ≤255 seçenek, açıklama ya da `null`; score'da 2-10 seviyelik sıralı dizi. Sınır durumları buraya yaz.
   - Soru yalnız `questions`'a yazılır; state'teki soru malzeme sayılır.
   - Her soru tek özelliği literal yargılar; state alanını backtick'le an. Geniş soruyu böl, birleştirmeyi kodda yap.
   - Bağımsız soruları tek istekte topla.
3. Cevabı `answers.<soru adı>` altından oku:

| Tip | Alanlar |
|---|---|
| `noul` | `noul`: evet olasılığı 0-1; ayrı `confidence` yok |
| `choice` | `choice`, `probabilities`, `confidence` |
| `score` | `score`, `legend`, `probabilities`, `confidence` |

   `score` ağırlıklı ortalamadır, kesirli çıkar (ör. 1.05) ve **0'dan** başlar: n seviye → 0..n-1. 1-5 ölçeği için 5 seviye yaz, sonuca 1 ekle; 0-10 için 6 seviye yaz, 2 ile çarp.
4. Güvene göre davran (choice/score `confidence`; noul'da max(p, 1-p)):
   - ≥0.85 Act: uygula.
   - 0.60-0.85 Flag: uygula, işaretle ya da ikinci soruyla doğrula.
   - <0.60 Escalate: kullanıcıya sor ya da gerekçeli karar ver.

   n=40 sentetik TR ölçümünde isabet: Act 1.00, Flag 0.86, Escalate 0.43. Yalnız en iyi seçenek lazımsa eşik koyma, `choice`'u al. CLI bantları `~/.config/jev/bantlar.json`'dan okur.

## CLI
- CC: `jev log <dosya> [--diff a,b]` (test/derleme hatası sınıfı), `jev ilgili "<soru>" <yol...>` (ilk-k satır aralığı), `jev triage <json>` (semgrep/gitleaks/SARIF/SkillSpector/axe).
- Desktop (cc-kopru `komut`): `jev kanit <rapor> <kanit...>` (iddia-kanıt), `jev tarama <aday.json>` (çift/izin/bakım); tek soru için `jev_evaluate`.
- Yalnız Escalate satırlarını ve ilk-k aralıkları aç; gerisi context'e girmesin.
- Tavanlar, anahtar sırası, diğer alt komutlar: `references/cli.md`.

## Tuzaklar
- Sır, anahtar, kişisel veri (KVKK) gönderme: state üçüncü tarafa gider; ZDR yalnız kurumsal planda.
- Sayma, aritmetik, yüzde, tarih hesabını kodla yap.
- Kod doğruluğu, final KABUL/DUR ve zaten context'teki malzeme için kullanma; Jev işaretler, karar sende.
- `jev_*` bağlı değilse kendin karar ver, Jev'i taklit etme.
- Aynı (soru, state) çiftini yeniden sorma: neredeyse deterministik, çoklu örnek ortalaması güvenilirlik katmaz.
- Türkçe soru ve state İngilizce kadar isabetli çıktı (yalnız 3 mesaj); kritik akışta eşiği kendi etiketli setinle ayarla.

## Koşullu
- Yanıt kalitesi yargıcı, eşdeğerlik (kosinüs + Jev), Opus'lu karma yargı ya da skill yönlendirme hook'u yapacaksan: `references/tam-metin.md` içinde `## Yargıç / eşdeğerlik (JEV-1 ölçümü, 2026-10-11)` bölümünü oku.
- Ham HTTP, model adı, token/hız sınırı, ücret, hata kodu: `references/api.md`.
- Fan-out, güvenle yönlendirme, bileşik puan, niyet yönlendirme: `references/kaliplar.md`.
- .NET: `references/dotnet.md`.
