---
name: rem-reach
description: Rakip/ürün pazarlamasını reverse-engineer-marketing + Agent-Reach ile tersine çöz, kitlenin tepki verdiği hamleleri "bu ay ship edilebilir"e göre sırala, playbook-N.md üret; borsa botu varyantı rakip bot/sinyal kanalı analizi + sembol duyarlılık özeti çıkarır.
---

# rem-reach — pazarlamayı tersine çöz, playbook'a çevir

Kaynak: IG reel DgSeWFpNI_H (28 Kas 2026). Üç parça: `marketing-skills@marketingskills` içindeki **reverse-engineer-marketing** (hamle ↔ trafik tarihçesi) + **agent-reach** (postlar, yorumlar, Reddit, X/Threads, YouTube okuma) + bu birleştirme akışı.

## Girdi
- Hedef(ler): şirket/ürün adı + site, varsa sosyal hesaplar.
- Kendi bağlam: `.agents/product-marketing.md` ya da `.claude/product-marketing.md` (yoksa 5 maddelik kısa bağlam çıkar, sorma; varsay ve "Varsayımlar" bloğuna yaz).
- Mod: `pazarlama` (varsayılan) ya da `borsa`.

## Akış
1. **Tarihçe** — reverse-engineer-marketing skill'ini aç ve tam uygula: büyüme ayları, o aylardaki hamleler, kendi verimizle kıyas, zayıf noktalar. Çıktı: `rem/<hedef>/tarihce.md`.
2. **Kitle tepkisi** — agent-reach skill'iyle her hamle için kanıt topla:
   - YouTube: `yt-dlp` başlık/izlenme/yorum + altyazı.
   - Reddit / X / Instagram / LinkedIn / Facebook: OpenCLI ve twitter-cli kanalları (giriş yoksa o kanalı atla, raporda "giriş yok" yaz).
   - Web/arşiv: Jina Reader, Exa arama, RSS.
   Her hamleye: erişim, etkileşim oranı, yorum duygusu (olumlu/olumsuz/karışık), 2 kanıt linki.
3. **Eleme** — kitlenin tepki vermediği hamleleri at. Kalanları puanla (0–5): tepki gücü · bize uyum · maliyet (ters) · **bu ay ship edilebilirlik** (ağırlık ×2). Puan sert verilir; şişik puan yok.
4. **Playbook** — ilk 5 play için `rem/<hedef>/playbook-N.md`:
   - INSIGHT: ne işe yaradı, neden.
   - PROOF: tarih + metrik + kanıt linkleri.
   - BUILD TASK: CC'nin doğrudan uygulayacağı adımlar, ilgili marketing-skills skill'i (ör. seo-audit, paid-ads, email-sequence), kabul kriteri.
5. **Özet** — `rem/<hedef>/SIRA.md`: sıralı tablo (play · puan · bu ay mı · sorumlu skill).

## Borsa modu (`borsa`)
- Hedef = rakip trading botları, sinyal/Telegram kanalları, bot ürünleri, finfluencer hesapları.
- 1–4 aynı; playbook'lar botun **pazarlaması ve ürün özellikleri** için.
- Ek adım **Duyarlılık**: verilen semboller için Reddit (r/wallstreetbets, r/stocks, r/CryptoCurrency, r/Borsa), X, YouTube ve Xueqiu'dan son 7 gün; sembol başına: bahsedilme sayısı, olumlu/olumsuz oranı, öne çıkan 3 tez, kaynak linkleri. Çıktı: `rem/borsa/duyarlilik-<tarih>.md` + makine okunur `duyarlilik-<tarih>.json` (`{sembol, bahsedilme, olumlu, olumsuz, tezler[], kaynaklar[]}`).
- Bu skill emir/işlem açmaz, sinyal üretmez; çıktı yalnız botun araştırma girdisidir.

## Kurallar
- Ucuz araç önce: veri toplama agent-reach/CLI ile; özetleme ücretsiz modellerle yapılabilir, sıralama ve playbook Sonnet.
- Ham sayfa/yorum dökümü context'e alınmaz; dosyaya yazılır, özet okunur.
- Her iddia kanıt linkine bağlı; kanıt yoksa "doğrulanmadı".
- Bitiş: SIRA.md açılıp kontrol edilir, 5 playbook'un üç bölümü de dolu mu bakılır.

## Kurulum durumu
- marketing-skills 2.14.29 (commit 2bf95ed) kurulu.
- agent-reach skill'i `~/.claude/skills/agent-reach`; twitter-cli + OpenCLI kurulu.
- X: cookie girildi (28 Kas), `TWITTER_AUTH_TOKEN`/`TWITTER_CT0` kullanıcı ortamında. Çalışan: `twitter -c user-posts <hesap> --max N`, `twitter -c user <hesap>`, `twitter -c tweet <id>`, `twitter -c feed`. BOZUK: `twitter search` (0.8.5, HTTP 404, ClientTransaction) — X araması için Exa (`site:x.com <sorgu>`) ya da hedef hesapların `user-posts`'u kullanılır; twitter-cli yeni sürüm çıkınca `pipx upgrade twitter-cli` + search tekrar denenir.
- Reddit/Instagram/LinkedIn/Facebook için: Chrome'a OpenCLI uzantısı + o sitelerde giriş.
