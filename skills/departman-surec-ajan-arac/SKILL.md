---
name: departman-surec-ajan-arac
description: "Ajan araçları müdürü: skill, plugin, hook, MCP ve Claude API geliştirme sırası. Skill/plugin/hook/MCP yazarken oku."
---

# Departman: surec-ajan-arac

İş türünü doğru araca ve sıraya bağlar; ev kurallarını ve ajan sınırlarını verir.

| iş | araç |
|---|---|
| Tür seçimi (skill/hook/MCP) | `plugin-structure` |
| Otomatik davranış = hook | `hook-development`; kural `hookify` |
| Skill | `skill-creator` (taslak + eval), yazım `writing-skills`; plugin içinde `skill-development` |
| MCP | sunucu `mcp-builder`, plugin'e bağlama `mcp-integration` |
| Claude API | `claude-api`; SDK uygulaması `agent-sdk-dev`; tipli yargı `jev` |
| Çok adımlı akış | `subagent-driven-development` (implementer'lar paralel değil) |
| Bağımsız ≥3 iş | `dispatching-parallel-agents` |

Bitişte: plugin'de `plugin-dev` doğrulayıcısı, sonra `departman-surec-inceleme`.

Zor iş (≥2 alan, alan dışı, araç adı belirsiz): `<katalog>` eki geldiyse yalnız ondan seç; gelmediyse TEK kez `yetenek-getir`. Rutin tek alanlı işte katalog yok.

## Çoklu ajan
- Denetim ayrı kör alt ajanda: tohum başı 2 hakem, kartı yazmayan.
- Model: betik/ücretsiz → Haiku → Sonnet → Opus (yalnız ayrışma kararı).
- Ücretsiz alt adım: OmniRoute :free, 2 FARKLI aile; 429/404'te model değiştirme, tek yeniden deneme. Claude aboneliği OmniRoute'tan geçmez.
- Reddedilen Agent çağrısını istemi değiştirmeden bir kez yinele.

## Kapılar
- Dış repo kodu/kuralından önce lisans; MIT/Apache değilse koşul rapora.
- Skill description ≤200 karakter, 3. tekil kişi, ne yapar + ne zaman; gövde ≤500 satır, fazlası `references/`.
- Kombo adaylarını (`ao-*`) önerme: A/B ölçümü geçmedi.

## Gerekirse oku
- Araç yok/uymuyor: `katalog.md`, `references/dizin.md` (`ajanlar/` dahil); yeni aileler `references/yukle-1-aileler.md`.
- Üye Skill aracıyla açılmıyorsa (yalnız CC): `references/tam-metin.md` içinde `## Profil dışı üyeler (yalnız CC)` bölümündeki yoldan Read.
- Slash komut: `yetenek-getir/reference/slash-katalog.md`.
- Orkestrasyon ayrıntısı (yalnız CC): `docs/ogren/ajan-orkestrasyon.md`.
- Departman kataloğu `docs/departmanlar/surec-ajan-arac.md`, yaşam döngüsü `docs/departmanlar/organizasyon.md`.
