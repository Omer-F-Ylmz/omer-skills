# Prod ve ek teslim kapıları

## Prod ("yayın" denince)
Tailwind CDN kaldırılır: `npx @tailwindcss/cli -i src/input.css -o wwwroot/css/site.css --minify`; `kontrol.mjs … --mod prod` PASS.
Sayfa başına `title` + meta description · favicon · manifest · `robots.txt` · `sitemap.xml` · footer'da KVKK/gizlilik + çerez onayı · hesaplı sitede footer'da "hesabımı sil". REF'te referansta yoksa eklenmez, eksik diye raporlanır.

## Design incelemesi
Eklenti açıksa `design:design-critique` + `design:accessibility-review` koşar; kapalıysa raporda "design incelemesi yok" yazılır. claude.ai/Desktop tesliminde Design ya da Design System artifact türü kullanılır.

## ASP.NET
`*.csproj` + `Views/` ya da `Pages/`: Razor view/partial + `wwwroot/css/*.css`, inline `<style>` yok, değişkenler site.css'te. Sunucu `dotnet run --project <web csproj>`; kontrol `kontrol.mjs . tur --url <launchSettings adresi>`.

## Görsel malzeme ve 3D
Üretim tek yerden: `python tools/uret_malzeme.py gorsel|video|3d --kuru` (önce maliyet), ücretli üretimde `--tavan USD`; envanter docs/malzeme-envanter.md. Biçimler: özel görsel + imza etkileşim · gerçek zamanlı 3D (GLB ≤3 MB, ≤60k yüz, doku ≤1024) · kaydırmaya bağlı kare dizisi. Ağır medyada yükleme durumu, video için mobil/masaüstü ayrı dosya. Pahalı video modelinden önce ucuz taslak.

## UI incelemesi
Kontrol listesi `vercel-web-interface.md`. Vitrin mekanizmaları `vitrin-teknikleri.md`: yalnız ajans, portfolyo ya da SaaS yönünde, seçilen desen `grep -n -A5 "^## N\."` ile.
