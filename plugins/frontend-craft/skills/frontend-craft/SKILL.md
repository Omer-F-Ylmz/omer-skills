---
name: frontend-craft
description: Web arayüzü (landing, vitrin, panel) tasarım-uygulama disiplini — marka kararı, imza öğe, tek komutla 3 genişlik kontrolü, yasak liste, a11y/perf kabulü. HTML/CSS/Tailwind/Razor işinde önce yükle.
allowed-tools: Bash(node *) Bash(npm *) Bash(npx *)
---
# frontend-craft

İyi görünen sayfayı zaten yaparsın. Bu skill iki şeyi ekler: sayfayı başka bir markaya taşınamaz yapan **karar** ve gördüğünü ölçen **tek komutluk kontrol**. `<skill>` bu dosyanın klasörüdür (`${CLAUDE_SKILL_DIR}`).

Yalnız duruma göre oku: `reference/` klasörü var, mevcut sayfa değişecek ya da kullanıcı yön seçecek → `references/yon-kesfi.md` · prod, ASP.NET, 3D/video, UI incelemesi → `references/teslim.md`. Projede `DESIGN.md` varsa karar odur, 1. adım atlanır.

## 1. Karar: DESIGN.md (koddan önce)
Önce `node <skill>/scripts/yakinsama.mjs --gecmis`: son 5 projenin fontları ve zemin sınıfı bu projede kullanılmaz.
Sonra brief'ten somut bir nesne ya da malzeme seç (öğütücünün dökme demiri, pedalın reflektörü); font, zemin ve imza öğe ondan türer. **İmza öğe** sayfanın tek unutulmaz parçasıdır ve bir iş görür: bilgiyi taşır ya da seçimi yaptırır, süs değildir. Bir başka firmanın adı yazılınca da çalışıyorsa yeterince özgün değildir.

`DESIGN.md` tam 6 başlık, 40 satırı geçmez:
1. **Stil adı** ve imza öğe
2. **Token'lar** 3-6 adet `ad: değer`; ölçek 8/16/24/32/48/64/96 (4 yalnız ince ayar)
3. **Renk** 4-6 isimli hex (`kavrulmuş-bakır`, `brand-500` değil); ana renk mor/indigo olamaz
4. **Tipografi** yüklenen iki web fontu + ölçek; satır: `font ← <sözcük> · zemin ← <sözcük>`
5. **Hareket** en çok 3 kural: tetikleyici, süre, easing; kütüphane varsa ad + sürüm + gerekçe
6. **Yasak listesi** aşağıdaki varsayılan, stille çelişen madde çıkarılmış

Varsayılan yasaklar: mor/indigo→mavi gradyan · emoji ikon · cam kart yığını · birebir h1+p+2 düğme hero · özellik bölümünde eş kart üçlüsü (ürün ızgarası hariç) · her bölümde aynı boşluk · merkezli tek kolon · her yerde ikon · aşırı glow, yuvarlatma, gölge · lorem ipsum · Inter, Roboto, Arial, Space Grotesk, Poppins, sistem fontları · refleks seçimler: Georgia, Palatino, Fraunces, krem zemin.

Kullanıcı yön seçmek istiyorsa ya da iş yeni bir marka ise üç yön gösterilip durulur (`yon-kesfi.md`); "karar sende" dediyse durma, kararı yaz ve devam et.

## 2. İnşa
Planı yasak listesine karşı bir kez eleştir, sonra dosyaları tek seferde yaz.
- İçerik gerçek: uydurma sayı, yorum, logo yok; senin yazdığın metin raporda `[ÖNERİ]`. Başlık markaya özel iddia, bölüm başına tek mesaj.
- 1440×900 ve 390 ilk ekranda h1 + değer cümlesi + eylem birlikte. Tek dev öğe; bölüm başlıkları ≤ `clamp(2rem, 5vw, 4.5rem)`.
- En az bir bölüm asimetrik ya da taşan; bölüm geçişleri (sert kesim, gradyan, boşluk) bilinçli. Fotoğraf yoksa çizim, doku ya da tipografiyle zenginleştir; boş alan gerekçesiz kalmaz.
- Doku/grain opaklığı ≤0.06 · gölge marka renginden · `::selection` markadan · yalnız `transform`/`opacity` animasyonu, `cubic-bezier(.22,1,.36,1)`, `prefers-reduced-motion`.
- Düğmeler tek bileşenden türer; hover, focus-visible, active ve dokunmatik karşılığı olur. Hedefler ≥44px (mobil), form yazısı ≥16px, uygun `autocomplete`, gönderim sürerken düğme kilitli, yakınlaştırma engellenmez.
- `html[lang]`, tek h1, header/main/footer, görselde alt+en+boy, kontrast ≥4.5:1, font ≤2 aile ≤4 dosya `swap`.
- Kütüphane `omer-kutuphaneler` rafından; gerekçesiz kütüphane yok.

## 3. Kontrol: tek komut
```
node <skill>/scripts/kontrol.mjs <site klasörü> <tur etiketi> [--url <çalışan adres>] [--senaryo test.mjs]
```
Eksik bağımlılığı ilk koşuda kendisi kurar, sunucuyu kendisi açıp kapatır; ayrıca sunucu başlatma, `serve`, `screenshot`, `audit`, `slop` çağırma, betik kaynağını okuma. Çıktı: tek özet görsel (1440 + 390), taşma, konsol hatası, kırık kaynak, küçük hedef, audit, slop. Etkileşim varsa `--senaryo`: `export default async (sayfa, {ekran}) => ({...})` puppeteer ile tıklar, sonucu döndürür.

Tur: komutu koş → özet görseli Read ile aç → kusurları sayıyla listele ("kart içi 16px, 24 olmalı") → hepsini tek seferde düzelt → yeniden koş. İlk turda ayrıca sor: imza öğe ilk bakışta okunuyor mu, hangi bölüm hâlâ şablon? En az 2, en çok 4 tur; temiz çıkınca dur.

Kabul: ÖLÇÜM temiz · AUDIT PASS · SLOP ≤1 bayrak (kalan DESIGN.md'de gerekçeli) · etkileşim davranış cümlesiyle doğrulanmış.

## 4. Rapor (en çok 8 satır)
Yön ve imza öğe · dosyalar · özet görselin yolu · kontrol sonucu · `[ÖNERİ]` metinler · bilinen eksik. Çakışmada sıra: frontend-craft > impeccable > ui-ux-pro-max > taste.
