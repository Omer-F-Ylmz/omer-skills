# KUR-2 (16 Kas) — 915 inceleme derin tur (d2+r2+t2), doğrulanmış kurulumlar
Kurallar (KUR-1 ile aynı): her kalemde önce "zaten kurulu mu" kontrol (claude mcp list, claude plugin list, ~/.claude/skills, npm ls -g, pip show, uv tool list, where). Kuruluysa ATLA(zaten).
Repo klonları: C:\AI\araclar\<ad>. Skill'ler: ~/.claude/skills/<ad>. Hata: 1 kez düzelt, olmazsa ENGEL, sıradakine geç.
Kalem "doğrula" diyorsa: README/SKILL.md'yi aç, açıklama kalemle uyuşmuyorsa ENGEL(eşleşmedi) yaz.
RAM: aynı anda tek ağır kurulum; her ağır adımdan önce tools\gecici\ajan_bak.py; boş RAM 4 GB altındaysa bekle. npm için npm.cmd. Arka planda sürekli çalışan servis bırakma (PostgreSQL servisi Manual başlatma).
Install-script izni isteyen paketlerde izin verme, not düş.
Her kalem sonunda C:\Projeler\omer-skills\rapor\inceleme-1116\kur-2-sonuc.tsv'ye satır ekle: ad<TAB>KURULDU|ATLA(zaten)|ENGEL<TAB>kısa not.
Bitince tools/katalog_yenile.py çalıştır.

## Skill'ler
1. instagram-carousel — npx -y skills add marcolang/marketing-skills --skill instagram-carousel --agent claude-code
2. proposal-architect — npx -y skills add https://github.com/peterbamuhigire/business-plan-skills --skill proposal-architect --agent claude-code
3. patina — npx -y skills add devswha/patina --agent claude-code
4. book2skills — npx -y skills add simbajigege/book2skills --agent claude-code
5. auto-loop — npx -y skills add https://github.com/claude-world/director-mode-lite --skill auto-loop --agent claude-code
6. viral-replicator — npx -y skills add https://github.com/thecraighewitt/higgsfield-skills --skill viral-replicator --agent claude-code
7. court-skill — git clone https://github.com/alexyc9381/court-skill %USERPROFILE%\.claude\skills\court
8. Dr. Plus — git clone https://github.com/robonuggets/doctor-plus C:\AI\araclar\doctor-plus ; .claude\skills\doctor-plus klasörünü ~/.claude/skills altına kopyala
9. copywriting-cta — npx -y skills add https://github.com/samber/cc-skills --skill copywriting-cta --agent claude-code
10. github-trending — git clone https://github.com/hoodini/ai-agents-skills C:\AI\araclar\ai-agents-skills ; github-trending skill klasörünü ~/.claude/skills'e kopyala
11. gitlab-ci-skill — git clone https://gitlab.com/gitlab-org/ci-cd/gitlab-ci-skill.git %USERPROFILE%\.claude\skills\gitlab-ci-skill
12. scenario grease pencil — npx -y skills add scenario-labs/skills --agent claude-code (yalnız grease-pencil skill'i yeterse onu)
13. claude-code-onboard — git clone https://github.com/tommcfarlin/claude-code-onboard %USERPROFILE%\.claude\skills\onboard
14. claude-trading-skills — git clone https://github.com/tradermonty/claude-trading-skills C:\AI\araclar\claude-trading-skills ; skills\us-stock-analysis'i ~/.claude/skills'e kopyala
15. UGC-Factory (doğrula) — github.com/charlesdove977/UGC-Factory README'ye göre kur
16. remotion-dev/skills — npx -y skills add remotion-dev/skills --agent claude-code (varsa atla)

## Plugin'ler
17. codex-plugin-cc — README'ye göre: claude plugin marketplace add openai/codex-plugin-cc ; claude plugin install (README'deki ad)
18. llm-wiki — claude plugin marketplace add nvk/llm-wiki ; claude plugin install wiki@llm-wiki
19. all-agents — claude plugin marketplace add davepoon/buildwithclaude ; claude plugin install all-agents@buildwithclaude
20. mattpocock-skills — claude plugin install mattpocock-skills@claude-plugins-official (grill-me, to-spec vb.)
21. hookify — claude plugin install hookify@claude-plugins-official
22. pr-review-toolkit — claude plugin install pr-review-toolkit@claude-plugins-official
23. shopify-ai-toolkit — claude plugin install shopify-ai-toolkit@claude-plugins-official
24. hostinger — claude plugin install hostinger@claude-plugins-official (Hostinger MCP zaten bağlı; plugin yoksa)
25. cloudflare skills — claude plugin marketplace add cloudflare/skills ; claude plugin install cloudflare@cloudflare
26. financial-services — claude plugin marketplace add anthropics/financial-services ; claude plugin install financial-analysis@(marketplace adı)
27. claude-ads — claude plugin marketplace add agricidaniel/claude-ads ; claude plugin install claude-ads@ai-marketing-hub-claude-ads
28. nmg-sdlc — claude plugin marketplace add Nunley-Media-Group/nmg-plugins ; claude plugin install nmg-sdlc@nmg-plugins
29. headcount — claude plugin marketplace add cbrock84/headcount ; marketplace'teki bütün departman plugin'lerini kur (claude plugin list ile doğrula)
30. claude-builder (hook-generator) — claude plugin marketplace add squirrelsoft-dev/squirrelsoft-marketplace ; claude plugin install claude-builder@squirrelsoft-marketplace

## MCP
31. image-resize — claude mcp add --scope user image-resize -- npx -y @boomlinkai/image-resize-mcp
32. mcp-json-yaml-toml — claude mcp add --scope user mcp-json-yaml-toml -- uvx mcp-json-yaml-toml
33. zip-mcp — npm.cmd i -g zip-mcp ; claude mcp add --scope user zip -- zip-mcp (README'deki komutla)
34. Soundbox MCP — github.com/HamSanders/soundbox/releases/latest setup.exe'yi sessiz kur (/S dene), sonra claude mcp add --scope user --transport http soundbox http://127.0.0.1:17494/mcp
35. apple-maps-mcp (doğrula; Windows'ta API anahtarsız çalışıyorsa) — pip install apple-maps-mcp
36. Notion MCP — claude mcp list'te notion yoksa: claude mcp add --scope user notion -e NOTION_TOKEN=%NOTION_TOKEN% -- npx -y @notionhq/notion-mcp-server (token ortamda yoksa ENGEL(hesap))
37. google-analytics-mcp — pipx/uv: uv tool install analytics-mcp (Google girişi Ömer'de; MCP kaydını yap, auth yoksa notla)

## CLI / kütüphane / araç
38. Compozy CLI — npm.cmd i -g @compozy/cli@beta
39. cannon-es — C:\AI\araclar\kutuphaneler içinde npm.cmd i cannon-es
40. cc-cleaner — uv tool install cc-cleaner
41. ccusage — npx -y ccusage@latest --help ile çalıştığını doğrula (global gerekmez)
42. monocle-apptrace — pip install monocle-apptrace
43. stashai (doğrula) — pip install stashai
44. langflow — uv tool install langflow (ağır; RAM kontrolü)
45. clasp — npm.cmd i -g @google/clasp
46. Google Workspace CLI — npm.cmd i -g @googleworkspace/cli (varsa atla)
47. trivy — winget install -e --id AquaSecurity.Trivy --accept-package-agreements --accept-source-agreements
48. ngrok — winget install -e --id Ngrok.Ngrok (authtoken Ömer'de)
49. Azure CLI — winget install -e --id Microsoft.AzureCLI
50. PostgreSQL 17 — winget install -e --id PostgreSQL.PostgreSQL.17 ; servisi Manual'e çek (sürekli RAM yemesin)
51. yt-dlp + ffmpeg — where ile kontrol, yoksa winget install yt-dlp.yt-dlp / Gyan.FFmpeg
52. optic-fx — pip install optic-fx
53. FreeMoCap — C:\AI\araclar\freemocap venv içinde pip install freemocap (CUDA'lı torch'u bozma; ayrı venv)
54. Fluid-1 Mini — where ollama varsa: ollama pull hf.co/altic-dev/fluid-1-mini:Q6_K ; yoksa ENGEL(ollama yok)
55. TradeNote — docker pull eleventrading/tradenote (yalnız imaj; konteyner başlatma)

## Repo klonları (C:\AI\araclar)
56. OpenSFX — git clone https://github.com/OpenTTD/OpenSFX.git
57. RealtimeVoiceChat — git clone https://github.com/KoljaB/RealtimeVoiceChat.git (bağımlılık kurma)
58. VeoStudio — git clone https://github.com/sihuangtech/veo-studio ; uv sync
59. Lea (doğrula) — git clone https://github.com/bobby33400/Lea.git ; npm.cmd install
60. agency-agents — git clone https://github.com/msitarzewski/agency-agents (masaüstü .exe uygulama listesinde)
61. thunderbolt — git clone https://github.com/thunderbird/thunderbolt (make/docker kurulumu yapma)
62. Unreal MCP — git clone https://github.com/ChiR24/Unreal_mcp
63. Blend_My_NFTs — git clone https://github.com/torrinworx/Blend_My_NFTs (Blender addon zip'i olarak bırak)
64. CloudRig — Blender 5.2: blender --command extension install --enable cloudrig (bulunamazsa extensions.blender.org'dan zip)
65. minions — git clone https://github.com/agent37-platform/minions (npx minionsai çalıştırma; Hermes gerekir)
66. claude-code-proxy — git clone https://github.com/1rgs/claude-code-proxy
67. auto-researchtrading — git clone https://github.com/Nunchi-trade/auto-researchtrading
68. Cortex Suite setup.ps1 — C:\AI\araclar\cortex_suite içinde setup.ps1'i oku; .cortex/.vscode'u C:\AI\araclar\cortex_suite altına yazacak şekilde çalıştır (lisans engel değil); Rust yoksa ENGEL(rust)

KURMA (bilerek): NVIDIA Ising-Calibration 31B ve GLM-5.3-Flash 320B (GPU yetmez, API ile kullanılır), Kako Code / Kimodo / Momentum (Linux/WSL), UxPlay (MSYS2 derleme), AnimeGANv2 (TF1.15), WordPress eklentileri, eightctl/whoop/apple voice memo (cihaz yok), düşük güvenli eşleşmeler (Radiant, Jive, Magma, F2, Flare, Telemachus, SolEngine, Excalidraw tahmini, ngrok dışı tahminler).
