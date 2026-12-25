# Yön keşfi ve referans modu

## Üç yön (kullanıcı seçecekse; yeni proje ya da yeni ana ekran)
Kod değil karar üretir. Her yön tek dosya `.screens/yon/<n>.html`: yalnız hero + bir içerik bölümü, 1440 genişlik, sahte içerik; proje koduna dokunulmaz. Üç yön üç ayrı fikirdir: aynı font ailesi, zemin ya da yerleşim mantığı tekrarlanmaz.
Künye (7 satır): stil adı · 2 font · 4 hex · zemin kararı · ayırt edici hamle · anlatı konsepti (ürün değil hikâye) · hangi sektöre uyduğu.
Kontrol: her yön için `node <skill>/scripts/kontrol.mjs .screens/yon yon-<n> --sayfa <n>.html`; yarım sayfa olduğu için AUDIT'in footer/title eksikleri burada sayılmaz.
Kullanıcıya üç künye + üç PNG verilir ve DUR; "bence bu" yazılmaz. Seçimden sonra DESIGN.md o yönden yazılır, diğer iki HTML silinir, PNG'ler kalır.
Referans kaynakları: `tasarim-katalog`, 21st `get_inspiration`, awwwards.com, lapa.ninja, recent.design, dribbble.com, designprompts.dev. Ritim, kontrast ve boşluk mantığı alınır, düzen kopyalanmaz. Adım-araç eşlemesi `yon-hatti.md`, 21st kotaları `21st-akis.md`.

## REF modu (`reference/` klasörü varsa)
Hedef bire bir eşleme; referans her zaman kazanır. Yasak liste, yakınsama ve yön keşfi uygulanmaz. Referansta olmayan bölüm, özellik ya da metin eklenmez, referans "iyileştirilmez".
- Hex'ler `node <skill>/scripts/olc-renk.mjs <png>` ile ölçülür, gözle okunmaz; az renk çıkarsa tamamlanmaz.
- Tolerans: boşluk ±2px · yazı boyu ±1px · radius ±1px · hizalama ±2px · renk ve font birebir. Tur başına `genişlik | öğe | ölçülen | beklenen` tablosu; 4. turda sapma kalırsa DUR raporu.
- Hareketli referans tek PNG'den çıkmaz: kare dizisi ya da durum görüntüleri + "tetikleyici → ne olur" dökümü istenir.

## Mevcut sayfada değişiklik
Önce salt okuma: yapı, bileşenler, animasyonlar + dokunulmayacak alanların listesi. Hazır tasarım promptundan yalnız ilgili bölüm alınır.
