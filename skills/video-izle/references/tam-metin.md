
# video-izle — videoyu tümüyle okumadan izle

## 0. Önce vgoz (Rust, ajan yok — 9 Ara 2026)

```text
vgoz izle <url|id|yerel-dosya> [--soru "..."]   # → C:\Projeler\.video-cache\<id>\vgoz\MANIFEST.md
vgoz kare <id> --t 04:39,10:30 [--genislik 1280]  # net tek kare (net\ klasörü)
```

- YouTube (uzun + shorts) ve Instagram reel. Akışı 16 paralel aralık isteğiyle indirir (AV1 öncelikli, en küçük bayt), CPU + CUDA işçileri ortak kuyruktan çözer, parçalar kare ızgarasına hizalı (boşluk yok).
- Seçim: sahne (dHash) + tek karakterlik yazı değişimi (384×216 piksel farkı) + taban aralık; tavanı aşınca zaman kovası + puan.
- Konuşma: özgün dildeki altyazı (otomatik dublajı atlar, "original" ses izi) doğrudan çekilir; yoksa faster-whisper (cuda).
- yt-dlp ve whisper modeli yerel sunucuda sıcak kalır (30 dk boşta kapanır): meta ~2 sn, ASR saniyeler.
- Yorumlar: sabit + kanal sahibi tam, diğerlerinden yalnız bağlantı/komut satırları (prompt linkleri çoğu zaman burada).
- Çıktı: MANIFEST.md (künye · bölümler · açıklama · yorumlar · bağlantılar · ekran metni · ızgaralar · konuşma), konusma.md, kareler.tsv, izgara_NNN.jpg (3×3, zaman damgalı).
- Okuma sırası: MANIFEST.md → ilgili izgara_*.jpg (Read) → gerekirse `vgoz kare` ile net kare. Tam kareleri toplu okuma.
- Bayraklar: `--yeniden` (önbelleği yok say) · `--asr zorla|yok` · `--ocr yok` · `--yorum 0` · `--gpu yok` · `--net` (B-kare atlama kapalı) · `--sakla` (video.tmp kalsın) · `--cerez chrome` (yalnız CC).
- Desktop: köprüde `komut(arac="vgoz", args=["izle","<url>"], cwd="C:/Projeler/omer-skills")` (cc-kopru yeniden başlayınca listede görünür); o zamana dek `python C:/Projeler/omer-skills/tools/vgoz-arac/kos.py C:/Projeler vgoz izle <url>`; 140 sn'yi aşabilecek işler `tools/vgoz-arac/arka.py <log> vgoz izle <url>` ile arka planda.
- Kaynak: C:\Projeler\omer-skills\tools\vgoz (Rust). Aşağıdaki eski `video` kademeleri yalnız Jev süzgeci/soru gerektiğinde.

`video` CLI'si ham altyazıyı ve kareleri önbelleğe (`C:\Projeler\.video-cache\<id>\`, repo dışı) yazar;
ajana yalnız kompakt çıktı döner. Her kademe bir öncekinin önbelleğini kullanır, önbellek varsa ağa çıkılmaz.

- Tarif/keşif öncesi: `jev ilgili "<konu>" C:/Projeler/omer-skills/bilgi` → ilk 3 kart (bayatsa `video bilgi --bayat`, yeniden doğrula).

## Kademeler (sırayla, gerektiği kadar)

```text
video izle <url|id> "<soru>" [-k 3]      # tek çağrı: ozet (önbellekli) + sor + görüntü gerekirse tek kare yolu; Jev ≤2, suz yok
video ozet <url|id|playlist>          # ≤6 satır: başlık, süre, segment, ~token; playlist tavanı 8
video suz <id> [--istek-tavan N]      # segment başına 1 Jev isteği; kesin "araç yok" atlanır, belirsiz okunur
video sor <id> "<soru>" [-k 5]        # tam 2 Jev isteği; ilgili k segment (≤2500 token) + görüntü gerekli mi
video kare <id> --t 12:30,14:05       # yalnız istenen anlar; --pencere 8 (sn, ±), 0 = tek kare
video kare <id> --suzgecten --en-fazla 3   # suz'un ekran olasılığı en yüksek anlar
video temizle [--gun 14]              # eski önbellek klasörlerini siler
```

Karar sırası:

0. Tek bir soru varsa (özellikle Desktop'ta) `izle` yeter: ozet satırları, ilgili segmentler ve gerekiyorsa tek kare yolu tek çıktıda.
1. Kademeli gidilecekse `ozet` ile başla. Altyazı yoksa çıktı `video --whisper <id>` önerir (yalnız CC, CPU, dakika tavanlı).
2. Belirli bir soru varsa `sor`; genel tarama gerekiyorsa `suz`. İkisi de Jev ister (TYPESAFE_API_KEY).
3. `sor` "görüntü gerekli" derse ya da `suz` ekran adayı listelerse, yalnız o zamanlar için `kare`.
4. Kareleri `Read` ile aç (görsel başına ~442 token, 768 px genişlik tavanı).

## kare nasıl çalışır

- `yt-dlp -g` ile doğrudan akış URL'si alınır; URL'deki `expire` süresine dek önbellekte tutulur.
- ffmpeg girişte atlar (`-ss` `-i`'den önce): yalnız istenen pencere okunur. Ölçüm: 16 sn pencere ~1 MB,
  tek kare ~0.3 MB. Video dosyası hiç yazılmaz.
- Pencere içinde ilk kare + sahne değişimleri (en çok 3); aHash ile tekrar kareler atılır, `--en-fazla` tavanı.
- Akış URL'si hiçbir çıktıya, hata mesajına ya da loga yazılmaz; hatada `<akış-url>` görünür.

## Desktop'ta cc-kopru koprusu ile

```text
komut(arac="video", args=["izle", "<url|id>", "<soru>"], cwd="C:/Projeler/omer-skills")
komut(arac="video", args=["ozet", "<id>"], cwd="C:/Projeler/omer-skills")
komut(arac="video", args=["kare", "<id>", "--t", "05:00", "--pencere", "0"], cwd="C:/Projeler/omer-skills")
```

- İzinli alt komutlar: `izle`, `ozet`, `suz`, `sor`, `kare`, `temizle`, `oku`, `paket`, `adlar`, `rapor-denetle`. `whisper` köprüde kapalı (uzun CPU işi).
- Jev anahtarları yalnız `jev` ve `video`'ya geçer (envGecir); öteki araçlardan silinir.
- Kare yolunu `oku` ya da dosya aracıyla aç; köprü yoksa kullanıcıdan CC'de koşturup çıktıyı yapıştırmasını iste.

## Yapma

- Tam altyazıyı ya da tüm segmentleri bağlama dökme; `sor`/`suz` çıktısıyla yetin.
- `kare`'yi zaman listesi olmadan tüm videoya yayma; önce `sor`/`suz` ile an seç.
- `--istek-tavan` olmadan uzun videoda `suz` koşarken tavanı (segment+10) kontrol et; ücretli istektir.
- Akış URL'sini ya da `akis.url` dosyasını okuyup yazdırma.

## Çıkış kodları

`0` tamam · `1` hata (mesaj tek satır) · `2` whisper kurulu değil (kurulum komutu basılır) · `3` altyazı yok.