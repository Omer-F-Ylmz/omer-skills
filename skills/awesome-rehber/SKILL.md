---
name: awesome-rehber
description: Use when the user wants an outside tool, library, plugin/addon or learning resource that is not already on our shelves (omer-kutuphaneler, installed plugins/skills/MCP, ajan-getir agents). Turkish triggers include "X için iyi bir araç/kütüphane/eklenti var mı", "en iyi X ne/hangisi", "X için aday öner", "açık kaynak bir araç arıyorum", "alternatif bul", "awesome listesinde bak", "dış kaynak tara", /awesome-rehber KONU. Covers our domains (.NET, Python, JS/React, CSS, WebGL, Godot/Roblox addons, security, test, Postgres, DevOps, ffmpeg, LLM, CLI) via the sindresorhus/awesome catalog (671 lists) plus cached sub-lists; returns at most 5 vetted candidates with a KUR/UYARLA/REF/RED verdict. Do NOT use when the item is already on the shelf (named shelf library → omer-kutuphaneler, agents → ajan-getir), for installing anything, for plain coding questions, or for general web search on news/docs.
---

# awesome-rehber

sindresorhus/awesome kataloğundan ve önbellekli alt listelerden en çok 5 elenmiş aday çıkarır. Rafta (`omer-kutuphaneler`, `ajan-getir`, `departman-*`) karşılığı varsa raf kazanır, burada dur.

TSV'ler: claude.ai paketinde `references/`, omer-skills reposunda `docs/kaynak/awesome/`. Tamamını okuma, Grep'le.
- `katalog.tsv`: bolum · alt_bolum · liste_adi · repo · aciklama · yildiz · son_push
- `<repo-adı>.tsv` (küçük harf): ad · url · aciklama · bolum

## Akış
1. İhtiyaçtan 1–3 İngilizce anahtar çıkar; katalogdan 1–3 liste seç. Son push > 1 yıl: düşük öncelik.
2. Listenin TSV'si varsa Grep'le. Yoksa README'nin yalnız ilgili bölümü: `gh api repos/OWNER/NAME/readme -H "Accept: application/vnd.github.raw"` çıktısını Grep'le; claude.ai'de WebFetch ile raw README, istemde bölüm adı.
3. ≤5 aday: `gh api repos/OWNER/NAME --jq "[.stargazers_count,.pushed_at,.license.spdx_id,.archived]"` (claude.ai: repo sayfası). Arşivli → ele.
4. Tart: bakım · kurulu araç/skill/MCP ile çift mi · izin (ağ, dosya, gizli anahtar) · context maliyeti (MCP şeması/skill boyu; CLI ≈ 0). Lisans yok/NOASSERTION → en çok REF.
5. Aday başına tek satır:
   `aday | ne kazandırır | jeton | lisans | bakım | KUR/UYARLA/REF/RED + gerekçe`
   - KUR: kurma; satırı `docs/kurulumlar/` KAYNAK-TARAMA kaydına ve onay betiğine yaz, Ömer onaylar.
   - UYARLA: benzeri bizde var; hangi skill/rafa ne ekleneceğini yaz.
   - REF: yalnız okunur. RED: gerekçe zorunlu.

## Tuzaklar
- Katalogda Blender, Three.js, Unity, TypeScript, MCP, n8n, PowerShell listesi yok: üst listeyi (WebGL, Game Development, Self Hosted, Shell) kullan, liste adı uydurma.
- Alt liste metnini kopyalama.
- Klonlamadan ön bakış: `gitreverse.com/<o>/<r>` (prompt), `gitdiagram.com/<o>/<r>` (mimari). Dış servis: yalnız public repo, gizli repo URL'si verme.

## Koşullu
- Alanın önbellekli listesini bulamadıysan `references/tam-metin.md` içinde `## Akış (az jeton: dosyaların tamamını okuma)` bölümünü oku (alan → dosya eşlemesi, 4. adım).
- Katalog eskiyse omer-skills reposunda `python tools/awesome_katalog.py --yenile`; claude.ai paketi: `python tools/awesome_rehber_zip.py`.
