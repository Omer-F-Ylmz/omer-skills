
# yetenek-getir — işe uygun aracı katalogdan bul

ajan-getir'in kardeşi. Skill listesinin çoğu yalnız ad gösterir; doğru aracı tahmin etme, ara.

## Ne zaman
- İşe başlarken uygun skill/ajan/MCP/CLI'dan emin değilsen.
- Alan dışı iş (departman-* kapsamında yok) ya da adından anlamı belli olmayan araçlar.
- Koşullu: zor iş (≥2 alan, alan dışı ya da aracın adını bilmiyorsan) → istemde `<katalog>` eki geldiyse yalnız ondan seç, bu skill'i çağırma; gelmediyse TEK çağrı (tüm sorgular tek komutta, ek sorgu yok). Rutin tek alanlı işte çağırma (kazanç 0, her ek tur ~100k önbellek okuma).

## Nasıl (iki aşama: betik geniş aday listesi verir, seçimi sen yaparsın)
1. Aday listesi: `python <bu skill klasörü>/katalog_ara.py "<iş tarifi TR/EN>" [--aday N] [--tur …]`
   (klasör — CC: `~/.claude/skills/yetenek-getir`, claude.ai: `/mnt/skills/user/yetenek-getir`)
   (katalog yanında: `yetenek.jsonl`) → ~80–95 aday, türe göre gruplu, satır başına `ad · ne işe yarar` (+ `nasıl çağrılır` yalnız grup başlığındaki kalıptan farklıysa).
   `a, b · …` satırı aynı açıklamalı kopyalardır (ilgiliyse hepsi seçilir). Varsayılan N=80 + her türden en az 10; dar iş için `--aday 40`. Eski kısa eşik listesi: `--esik` (geri çağırması düşük).
   Çıktıda kısaltma notu (`compressed … hash=…`, `lines omitted`) varsa önce `headroom_retrieve` ile tam listeyi al; kısaltılmış listeden seçme.
2. İlgili = bu işin herhangi bir adımında (hazırlık, yapma, doğrulama, hata ayıklama, belgeleme) doğrudan kullanılacak kayıt;
   aynı işi yapan alternatifler ve kopyalar da ilgilidir ("başka araç zaten var" bırakma gerekçesi değildir). İki geçiş:
   a) Listeyi baştan sona oku, ilgili HER kaydı seç.
   b) Öz denetim: atlanan her adayda "bu işin bir adımında kullanılır mı?" → evetse ekle; seçilen her birinde "işle ilgisiz mi?" → evetse çıkar.
   Sık kaçan: işe uyan `departman-*` müdür skill'i; işin dosya türü için "MANDATORY/any … task" diyen skill; adımları bu işi içeren
   tam akış skill'i; seçtiğin genel aracın kardeşleri (bir hata ayıklama skill'i seçildiyse diğerleri de). Sık fazla: komşu ama başka iş
   (sürüm artırma ≠ sürüm notu yazma, palet kurma ≠ tema ekleme, genel araç değerlendirme ≠ lisans okuma, işten önce yedekleme).
3. Seçilenleri türe göre plana koy (skill · ajan · mcp · plugin · cli · kütüphane · bizim betik), her biri hangi adımda;
   `cagri` yolu: Skill adı · Agent tipi (listede yoksa Skill ajan-getir) · ToolSearch ile MCP aracı · Bash CLI.
- claude.ai (betik çalışmazsa) aynı mantık: bu klasördeki `yetenek.tsv` içinde iş sözcüklerini (ASCII: karanlik, cakisma)
  ve İngilizce karşılıklarını geniş ara (`grep -i -E "deadlock|kilitlen|postgres|lock" yetenek.tsv | head -100`),
  aday listesini oluştur, sonra 2–3. adımlar. Sütunlar: ad · tür · kaynak · is · tetik (TR+EN) · cagri · durum.

## Toplu kullanım — "X kategorisindeki / şu katalogdaki her şeyi kullan"
Açılış listesinde yalnız çekirdek skill'ler var; geri kalan her şey (skills-katalog, plugin, MCP, CLI, ajan) çağrıldığında yüklenir. Toplu istek eksiksiz yürütülür, ağır okuma alt ajanlarda yapılır:
1. Liste: `python <bu skill klasörü>/katalog_kategori.py liste <kategori> [--tur skill|mcp|plugin|cli|ajan|arac] --parti 12`
   (kategoriler: `... katalog_kategori.py ozet`; 23 sabit kategori, `ikincil` eşleşmeler dahil). Satır: `ad<TAB>tur<TAB>cagri`.
2. ≤12 kayıt: ana oturumda, her kaydın `cagri` yoluyla: `Skill ad` · `Read ~/.claude/skills-katalog/<ad>/SKILL.md ve uygula` · `ToolSearch '<mcp>'` · `Bash <cli> --help` · `Agent <ajan>` (listede yoksa `Skill ajan-getir`).
3. >12 kayıt: her parti bir alt ajan (Agent, model sonnet; aynı anda ≤4). Alt ajan istemi: iş tarifi + partinin satırları + "her kaydın SKILL.md/şema/--help'ini kendi bağlamında oku, işe uygulanabileni uygula, uygulanamayanı tek cümle gerekçeyle yaz; ana oturuma yalnız sonuç + `ad · KULLANILDI|UYGULANAMADI · gerekçe` tablosu dön".
4. Bitiş kanıtı: listedeki her kayıt için bir satır (tam küme; atlanan yok). Eksik satır varsa o parti yeniden.
Jeton: açılış yükü değişmez; maliyet yalnız kullanılan kayıtlar kadar ve ana bağlama yalnız özet girer.

## Kurallar
- `durum` "kapalı(override off)" olanı önermeden önce kullanıcıya söyle; kurulu olmayanı kurma.
- Arama başına tek komut; aday listesini kullanıcıya yapıştırma, yalnız seçilenleri adıyla an.
- Ön-enjeksiyon kancası (UserPromptSubmit additionalContext) <10k kalmalı: 10k üstü dosyaya düşer + ek Read turu (KATALOG-KANCA-1: jeton +%20.7).
- Kelime tetiği aynı kümeye bakarak ayarlanırsa bekletilmiş kümede çöker (1/30 · 0/22 → 4/10 · 3/10): her tetik bekletilmiş kümeyle ölçülür.
- "(taslak, doğrulanmamış)" etiketli kılavuz kartını kullanmadan önce kaynağı (aracın SKILL.md'si) oku.

Slash katalog (iş türü → /komut·skill): `yetenek-getir/reference/slash-katalog.md` — Read; oturuma yüklenmez. Kullanım: satırı bul → `Skill <ad>` ile çağır (alt ajanda tanımında `Skill` araçta olmalı); "ölçülen kazanç" boşsa/denenmedi ise kazanç iddia etme.
