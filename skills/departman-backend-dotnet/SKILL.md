---
name: departman-backend-dotnet
description: ".NET/backend müdürü: ASP.NET Core API, EF, MSBuild, NuGet. C#, .csproj, Web API ya da derleme sorununda oku."
---
# .NET backend: ne zaman hangi araç

Uç nokta, CRUD, doğrulama, test gibi rutin işi doğrudan yaz; bunun için başka skill açma. Aşağıdaki skill'i yalnız sol sütundaki durum varsa, bir kez aç.

| Durum | Aç |
|---|---|
| API ya da sürüm davranışından emin değilsin (.NET 9+ yenilikleri) | `mslearn` |
| Dışa açık, sonra değişemeyecek API sözleşmesi | `api-and-interface-design`, `dotnet-webapi` |
| EF modeli, migration, yavaş sorgu | `departman-veri-db` |
| Razor/Blazor/MVC ekranını hazır iskeletten üretme | `create-datadriven-aspnetcore` |
| Büyük dosya yükleme · Blazor Server → Web App | `minimal-api-file-upload` · `convert-blazor-server-to-webapp` |
| İz, metrik, OTLP | `configuring-opentelemetry-dotnet` |
| Konsoldan anlaşılmayan derleme hatası | `binlog-generation` → `binlog-failure-analysis` |
| Yavaş derleme | `build-perf-baseline` → `build-perf-diagnostics` |
| `.csproj` / `.props` düzenlemesi · paket sürümlerini merkeze alma | `msbuild-antipatterns` · `convert-to-cpm` |
| WPF XAML | `wpf-rule-mvvm-constraints` |

Skill aracı bir adı bulamazsa yolu `references/dizin.md`'de. Alan dışı işte `katalog.md` ya da tek kez `yetenek-getir`.

## Bu makinede
- `test`, `restore`, `format` `rtk dotnet …` ile koşar; `rtk` yoksa düz `dotnet`. `--nologo` ekleme.
- İskelet tek komut dizisi: `dotnet new sln`, `dotnet new web -o X`, `dotnet new xunit -o X.Tests`, `dotnet sln add X X.Tests`, `dotnet add X.Tests reference X`.
- Framework paketini hedef sürüme sabitle, yoksa daha yeni ana sürüm gelir ve geri yükleme düşer: `dotnet add X.Tests package Microsoft.AspNetCore.Mvc.Testing --version "10.0.*"`.
- Boş ya da yalnız boşluk olan başlık değeri uç noktaya boş (null) gelir: "boş `Idempotency-Key` → 400" gibi bir test yazma, anahtar yok say.
- Çalışan uygulama DLL'i kilitler: testten ya da derlemeden önce durdur, `dotnet run`'ı ön planda bırakma.

## Bitti sayılması için
Testler yeşil; hata yanıtları tek biçim (`application/problem+json`, bozuk gövde ve olmayan rota dahil); toplam, stok, bakiye gibi sınırlar eşzamanlı istekle denenmiş.
