---
name: yetenek-getir
description: Searches the capability catalog (3.3k skills, agents, MCP, CLI, libraries, repo tools) by task to pick the right tool. Use when starting work, unsure which tool fits, or on out-of-domain work; most skills show only names. Not for running the tool itself.
---

# yetenek-getir

Skill listesinin çoğu yalnız ad gösterir; aracı tahmin etme, katalogda ara. Betik geniş aday listesi verir, seçimi sen yaparsın.

## Akış
1. İstemde `<katalog>` eki varsa yalnız ondan seç, arama yapma. Rutin tek alanlı işte de arama. Diğer durumda TEK komut (tüm sorgular içinde, ek sorgu yok):
   `python <klasör>/katalog_ara.py "<iş tarifi TR/EN>" [--aday N] [--tur skill|ajan|mcp|cli|kutuphane|arac|plugin]`
   Klasör: CC `~/.claude/skills/yetenek-getir`, claude.ai `/mnt/skills/user/yetenek-getir`. Varsayılan N=80 + her türden en az 10; dar işte `--aday 40`. `a, b · …` satırı aynı açıklamalı kopyalardır.
2. Listeyi baştan sona oku; işin herhangi bir adımında (hazırlık, yapma, doğrulama, hata ayıklama, belgeleme) doğrudan kullanılacak HER kaydı seç. Alternatifler ve kopyalar da ilgilidir.
3. Öz denetim: atlananlarda "bir adımda kullanılır mı?", seçilenlerde "işle ilgisiz mi?".
   - Sık kaçan: `departman-*` müdürü; dosya türü için "MANDATORY/any … task" diyen skill; işi içeren tam akış skill'i; seçilen genel aracın kardeşleri.
   - Sık fazla: komşu ama başka iş (sürüm artırma ≠ sürüm notu yazma).
4. Seçilenleri türe göre plana koy, her birinin adımını yaz. Çağrı: Skill adı · Agent tipi (listede yoksa Skill `ajan-getir`) · MCP için ToolSearch · CLI için Bash.

## Tuzaklar
- Çıktıda `compressed … hash=…` ya da `lines omitted` varsa önce `headroom_retrieve` ile tam listeyi al; kısaltılmış listeden seçme.
- `durum` "kapalı(override off)" ise önermeden önce kullanıcıya söyle; kurulu olmayanı kurma.
- Aday listesini kullanıcıya yapıştırma, yalnız seçilenleri adıyla an.
- "(taslak, doğrulanmamış)" kartı kullanmadan önce aracın SKILL.md'sini oku.

## Koşullu ayrıntı
`references/tam-metin.md` içinde yalnız ilgili bölümü oku:
- "X kategorisindeki her şeyi kullan" istenirse (`katalog_kategori.py`, partiler, bitiş kanıtı): `## Toplu kullanım — "X kategorisindeki / şu katalogdaki her şeyi kullan"`
- claude.ai'da betik çalışmazsa (`yetenek.tsv` + grep): `## Nasıl (iki aşama: betik geniş aday listesi verir, seçimi sen yaparsın)`
- Ön-enjeksiyon kancası ya da kelime tetiği ayarlarsan: `## Kurallar`

İş türü → /komut eşlemesi için `reference/slash-katalog.md` oku; "ölçülen kazanç" boş ya da "denenmedi" ise kazanç iddia etme.
