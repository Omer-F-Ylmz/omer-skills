---
name: departman-frontend
description: "Frontend/UI müdürü: hangi tasarım aracı hangi sırayla. Arayüz, landing, bileşen, CSS/Tailwind/Razor işine başlarken önce oku."
---

# Departman: frontend

Tasarım araçlarının sırası ve geçiş kapıları. Ana hat `frontend-craft`: kararı o yazar; 21st, ui-ux-pro-max, design-dna, taste yalnız öneri verir. DESIGN.md her skill'den önce gelir. Çakışmada: frontend-craft > impeccable > ui-ux-pro-max > taste-* > diğerleri; alttakinin kuralı düşer.

## Sıra
Sorulan adımı uygula; ilgisiz adımları yanıta dökme.

1. **Tasarım kararı**: `DESIGN.md` yoksa önce o: mevcut ürün/site `create-design-md`, URL `design-extractor`/`taste`, görsel `design-dna`. Sonra `frontend-craft` (mod tespiti REF/FREE, yön keşfi → DESIGN.md → DUR). Yön keşfi görsel isterse tuval: `claude-design`/`figma`/`stitch`.
2. **Yığın**: Razor `dotnet-aspnetcore` + `frontend-craft`; React/Next `vercel-react-best-practices` + `vercel-composition-patterns`; Astro `frontend-craft`.
3. **Referans ve bileşen**: yalnız eksik kalan karar için; DESIGN.md'yi ezmez. `21st-ui` (get_inspiration, get_component, get_theme, search_logo), `ui-ux-pro-max` (palet, font çifti, UX kuralı), Figma varsa `figma`, kütüphane `omer-kutuphaneler`.
4. **Yapım (iki-pass)**: `frontend-craft` Bölüm 8: pass 1 iskelet + token, pass 2 detay.
   - Estetik yön gerekirse `impeccable`, o da yetmezse `taste-skill`; yasak liste frontend-craft'tan.
   - Premium landing/scroll yalnız brief isterse, frontend-craft altında: `web-sahne-desenleri`, `scroll-craft`.
   - Animasyon/efekt (giriş, scroll'la belirme, sayfa geçişi, parçacık, 3D exploded, intro video): önce `animasyon-atolyesi` tarifi (kopyala-uyarla + olc.py ölçümü), yetmezse GSAP/Theatre.js/Remotion skill'leri.
   - Kaydırmaya bağlı scrub/pin: doğrudan `gsap-scrolltrigger` (atölyede tarifi yok).
5. **Screenshot döngüsü**: frontend-craft screenshot.mjs, 390/768/1440; tur = screenshot → sapma tablosu → düzelt, sayıyla raporla. Min 2, **en fazla 4 tur**; 4. turda sapma sürüyorsa DUR raporu.
6. **Erişilebilirlik (axe)**: frontend-craft audit.mjs; bulguda `fixing-accessibility`; teslim öncesi `accessibility-review`. Kontrast, klavye, odak, alt metin 0 hata.
7. **Performans**: `fixing-motion-performance`, `performance-optimization`; React'te `vercel-react-best-practices`. Web Vitals/Lighthouse sayısı raporda.
8. **Görsel QA**: `pixeljury` (görsel regresyon), akış/etkileşim `playwright-cli`; tarayıcıda deneme ve e2e `departman-test-qa`.
9. **Güvenlik**: form, auth, dış istek, CSP/header varsa `departman-guvenlik` (frontend adımı).
10. **Kapanış**: `design-critique`, tur raporu (frontend-craft ÇEKİRDEK formatı), omer-kurallar:15 altı madde: fonksiyon, güvenlik, bağımlılık, ZAP, KVKK, SEO/A11y (SEO için `fixing-metadata`).

## Kapılar ve tuzaklar
- DESIGN.md olmadan kod yok; REF modunda referans kazanır.
- a11y 0 hata ve performans sayısı olmadan görsel QA'ya, görsel QA geçmeden kapanışa geçilmez.
- `accessibility-review` ve `design-critique` yalnız Desktop/claude.ai; CC'de kapalı.
- Kütüphane yalnız `omer-kutuphaneler` rafından, gerekçeyle. TS lint: oxlint + dmmulroy/anti-slop kural seti (MIT), proje devDependency'si, sürüm sabit; global kurulmaz.
- AI-slop yasak, jenerik site yok: beyaz zemin + mor geçiş, 3 kart ızgarası, varsayılan font, hareketsiz sayfa.
- `scroll-craft` görsel üretimi ücretli kie.ai çağırır: yalnız Ömer onayı + çağrı tavanı ("en fazla N").
- `design-dna`: referanstan yalnız stil/teknik alınır; görsel/font/3D model/video izinsiz kullanılmaz.
- Aynı işi yapan ikinci aracı yükleme; burada adı geçmeyen tasarım skill'i ancak `katalog.md`'deki "ne zaman" eşleşirse.
- Zor iş (≥2 alan, alan dışı ya da araç adı bilinmiyor): `<katalog>` eki geldiyse yalnız ondan seç, ek sorgu yok; gelmediyse TEK kez Skill `yetenek-getir`. Rutin tek alanlı işte katalog yok.
- Kombo adayları A/B ölçümünü geçmedi; önerme, yalnız ipucu: fe-referans-diff, fe-a11y-perf-kapisi, fe-sahne-animasyon, fe-desktop-referans-devri, fe-pixeljury-yargi.

## Koşullu (gerekince Read)
- Markaya özel malzeme/görsel üretimi: `references/markaya-ozel.md`
- Site/UI'ı başka ajana yaptırma (prompt şablonu), site + 3D sırası: `references/yapim-promptu-ve-notlar.md`
- Adımdaki araç yoksa ya da emin değilsen `katalog.md`; işe uymuyorsa `references/dizin.md`, listeden adla çağır; yeni aileler `references/yukle-1-aileler.md`
- Ölçülmüş karar ağacı, kombin zincirleri, denenmeyenler: `ogren.md`
- İş türü → slash komutu: `yetenek-getir/reference/slash-katalog.md`
- Departman kataloğu ve videodan teknikler: `docs/departmanlar/frontend.md` (`## Teknikler`); bekleyen/teknik-*.md önerileri onaysız eklenmez. Yaşam döngüsü: `docs/departmanlar/organizasyon.md`
- Ders kitabı: `docs/okul/web-s1.md` (temel), `docs/okul/web-s2.md` (animasyon/scroll), taslak `docs/okul/web-taslak.md`
- CC'de design-mastery, taste-skill ya da ui-ux-pro-max üyesi Skill aracıyla çağrılamıyorsa SKILL.md'sini Read ile aç; yollar için `references/tam-metin.md` içinde `## Profil dışı üyeler (yalnız CC)` bölümünü oku. claude.ai/Desktop'ta bu yollar geçersiz.
