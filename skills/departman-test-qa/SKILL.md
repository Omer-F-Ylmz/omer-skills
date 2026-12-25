---
name: departman-test-qa
description: "Test/QA müdürü: test yazma, koşma, uygulamayı tarayıcıda deneme ve görsel QA sırası. Test, e2e, QA ya da 'çalışıyor mu' işinde oku."
---

# test-qa: araç sırası ve kapanış kapıları

Bu ortamda hangi test aracının hangi sırayla kullanılacağını ve işin ne zaman kapanacağını belirler. Frontend işinde `departman-frontend` adım 5-6'dan çağrılır.

## Sıra
1. **Kırmızı-önce:** `test-driven-development`; hatada önce `systematic-debugging` ile kök neden.
2. **Yazım:** .NET `code-testing-agent` · `writing-mstest-tests`; diğer diller proje çatısı. Boşluk: `test-gap-analysis` · `find-untested-sources`.
3. **Koşma:** .NET `run-tests` (`rtk dotnet test`; kapsam `--collect "Code Coverage;Format=Cobertura"`); JS/Python kendi runner'ı. Büyük log alt ajana. omer-skills tam suit → `suite-kosucu` ajanı.
4. **Uygulamada uçtan uca:** `playwright-cli` > `webapp-testing` > puppeteer; aynı işte yalnız biri. Oturum gerekiyorsa `browse` / `setup-browser-cookies`. Akış QA `qa`, yalnız rapor `qa-only`.
5. **Görsel QA:** önce a11y 0 hata (frontend); sonra headless playwright screenshot 390/768/1440 + PIL fark. Performans gerekirse `benchmark`.
6. **Doğrulama:** `verification-before-completion`; test sayısı ve çıktı rapora.

## Kapılar
- Kırmızı görülmeden yeşil kod yok; mutasyonla en az bir test kırmızıya düşmeli.
- Kapanış: suite yeşil + gerçek uygulamada deneme. ≤10 satır değişiklikte test koşusu yeter.

## Tuzaklar
- VSTest kipinde `-- --coverage` dosya üretmez.
- `pixeljury` piksel karşılaştırmaz; yalnız tasarım kalitesi yorumu.
- `test-anti-patterns`, `assertion-quality` yalnız istendiğinde.
- Araç kartında komut/sınırı kaynaktan birebir al; kaynakta uyarı varken "belirsiz" yazma. `careful` komutu: `/careful` ya da `check-careful.sh`.
- tq-kirmizi-once, tq-desktop-kombin kombolarını önerme (A/B'yi geçmedi).

## Koşullu
- Zor iş (≥2 alan, alan dışı, araç adı bilinmiyor): `<katalog>` eki geldiyse yalnız ondan seç; gelmediyse TEK kez Skill `yetenek-getir`. Rutin tek alanlı işte ikisi de yok.
- Araç yok ya da emin değilsen `katalog.md`; araç işe uymuyorsa `references/dizin.md` (alt ajanlar dahil).
- `dotnet-test` skill'i Skill aracıyla açılmıyorsa (CC) `references/tam-metin.md` içinde `## Profil dışı üyeler (yalnız CC)` bölümünü oku.
- Site kapanışı (Lighthouse, axe, Playwright sırası): `docs/atlas/guvenlik-test.md`; kararlar `docs/atlas/kart.jsonl`.
- Olay/postmortem/on-call → incident-io ailesi (belge değil); diğer yeni aileler `references/yukle-1-aileler.md`.
- Departman kataloğu: `docs/departmanlar/test-qa.md`. Slash komutları: `yetenek-getir/reference/slash-katalog.md`.
