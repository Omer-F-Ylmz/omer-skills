---
name: video-tarama
description: "1-8 YouTube linkini toplu tarar: link başına alt ajan segmentleri okur, aday raporu yazar; adaylar tekillenip işaretlenir, eleme yok. /video-tarama url... Toplu tarama yalnız CC'de."
---

Ham altyazı ana ajana girmez: paket.md, altyazı, `segmentler.jsonl` ve rapor gövdesi açma; alt ajandan yalnız rapor yolu + ≤5 satır al. Aday elenmez, işaretlenir.

## Yol seç

- **Kuyruk (birincil, Opus'suz):**
  1. `video parti kuyruk [--en-fazla N] [--short|--uzun] [--usd-tavan X]` → tarama → akil → panelde durur.
  2. Ömer, `docs/kurulumlar/parti/<pid>/panel.md` içindeki "Ömer" sütununu doldurur (AL · RED · ERTELE · DENE · ÖĞREN · UYARLA · ZATEN VAR; boş satıra dokunulmaz).
  3. `video panel uygula docs/kurulumlar/parti/<pid>/panel.md`
  4. `video parti kapat <pid>` (denetim + gitleaks + commit + kuyruk işleme + push).
  - Kesinti: `video parti devam <pid> [--form-red-yeniden] [--cagri-ek N --usd-ek X]`; biten çağrı tekrarlanmaz. Durum: `video parti durum <pid>`.
- **Reel · YT short · carousel:** `video kisa <id…> [--cikti DİZİN]`, ≤8 id/oturum. Ön koşul: `<cache>/<id>/meta.json` + paket.md. Çıktı: `<cikti>/<id>.md` + `oturum.json`.
- **Verilen URL'ler ya da motor yedeği:** aşağıdaki akış.
- **claude.ai:** sandbox'ta `video` yok; tek video için Desktop'ta cc-kopru `komut` ile `video ozet/suz/oku/kare`. Toplu tarama yalnız CC'de.

## Alt ajanlı akış

1. `video kayit <url...> [--yeniden]` → "tara: …" · "atlandı: N" · "dalga i: ≤3 id". Kayıttaki id atlanır, `--yeniden` zorlar; dalgalar yalnız kalan id'lerden kurulur.
2. `video ozet <id...>`: tek komutta tüm id'ler, ≤4 eşzamanlı; önbellek `C:\Projeler\.video-cache\<id>\`. Exit 4 = YouTube hız sınırı: o video "ertelendi", diğerleriyle devam.
3. `video paket <id> --kare 6`: komut tek id alır, her id için ayrı koş. Süre <2 dk (short) ise `--kare 3`. Çıktı: paket.md yolu · kare yolları · ~token · Jev istek.
4. Her dalgada id başına bir Agent çağrısı, hepsi aynı mesajda, `subagent_type: video-tarayici`; aynı anda ≤3, dalga bitince sonraki. Prompt yalnız bu satır (görev, kurallar ve şablon ajan tanımında; tekrar yazma, ortak önbellek bozulur):
   `id: <id> · paket: <yol> · kareler: <yollar> · rapor: docs/video-tarama/<tarih>-<id>.md`
   Tanım yüklü değilse general-purpose'a düşme: DUR, yeni oturum.
5. Tüm dalgalar bitince tek kez, bütün rapor yollarıyla: `video toplu <rapor1.md> <rapor2.md> … [--istek-tavan M]` → `<tarih>-toplu.md` (aynı gün `-2`, `-3`; ezmez) + kayit.jsonl.
6. Sohbete: toplu çıktısı (≤25 satır: video başına 1 satır + işaretli adaylar) + "atlandı: N" + "ertelendi: id…" + tahmini maliyet (rapora da yaz).
7. Videolar kuyruktan geldiyse commit sonrası `video kuyruk --isle id,… --commit <sha>`; yalnız durum sütununu yazar.

## İşaretler

- **ÇİFT:** skill/plugin/MCP/yerleşik sözlük eşleşmesi, Jev çift p≥0.5 ya da ipucu/iş akışının mevcut kuralla eşleşmesi (`ÇİFT (kural: omer-kurallar:N)`; araç türleri kurala karşı sınanmaz).
- **ÖNCEDEN-GÖRÜLDÜ:** kayıt eşleşmesi.
- **KUR-sonra:** eski ELE eşleşmesi. Ret değil, varsayılan KUR; kalıcı ret yalnız güvenlik, kanıtlı birebir eş ya da kanıtlı kurulamaz.
- **BEKLE:** izin riski ≥2 ya da Jev yanıtı yok.
- **UYGULA:** kalan.

## Süzgeç: varsayılan kapalı

`video oku` ve `video paket` tüm segmentleri okur (paket yalnız dolgu sözcüklerini ve ardışık tekrarları atar); `video oku --suzgecli` süzgeci açar. Neden kapalı:
- 2 videoluk ölçümde (12b) süzgeçli okuma, tam okumadaki adayların gevşek ad eşleşmesiyle %74'ünü, katı eşleşmeyle yalnız %55'ini buldu; kabul eşiği %90.
- Kazanç da küçük: segmentlerin yalnız ~%10'u atlanıyor.

Yeniden ölçmeden varsayılanı değiştirme.

## Tuzaklar

- `toplu`, `video rapor-denetle <rapor>`'dan geçmeyen raporun videosunu kayda yazmaz; çıktının sonunda "kayda yazılmadı" diye listeler.
- Tavanlar: Jev video başına ≤ segment+10 (paket yalnız ekran sorusu sorar; p önbellekteyse 0); `toplu` varsayılanı 2·aday+2+2·ipucu (`jev tarama` ≤2 batch); kare ≤6/video.
- Kuyrukta "aynı konu" notlu short'lar tek raporda olabilir: `videolar: id1, id2` satırı + `## Karşılaştırma`.
- Ekranda ya da anlatımda görünen site/UI yapım promptu `tur: prompt` adayıdır (m:ss ile); metni kopyalanmaz, anatomisi video-uygula'da çıkar.
- Token tasarrufu vaat eden adaya hedef türü yazılır (skill · talimat · araç ayarı); video-uygula bunu `hedef_tur:` alanına taşır.
- Motorun ikinci gözü betikte varsayılan `yok`; `docs/motor-kullanim.md` luna der, betik geçerli (`--ikinci-goz luna` açar).
- Uzun toplu işi kendin başlatma (ajan bitince ölür): `.kos/kopru/arka-istek/<ad>.json` yaz: `{"komut":["tools/x.py",...],"gunluk":"...","cwd":"..."}`. ajan_sira başlatır, pid'i dosyaya yazar.

## Koşullu ayrıntı

Yukarısı olağan koşuya yeter. Yalnız şu durumlarda `references/tam-metin.md` içinde ilgili bölümü oku:
- `rapor-denetle` hatası çözecek ya da rapor biçimini, kural karşılaştırmasını, `--ice-al`'ı inceleyeceksen: `## Denetim ve tavanlar`
- `parti baslat` ya da `parti akil`'i elle koşacaksan: `## Motor (Opus'suz parti · MOTOR-M2a/M2b)`; hata, tavan ve kısmi kabul durumları: `docs/motor-kullanim.md`
- `video kisa` iç işleyişi (Gemini, katalog, IG medyası) gerekiyorsa: `## Kısa video yolu (VİDEO-KISA-TOKEN-1)`
