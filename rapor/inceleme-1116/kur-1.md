# KUR-1 (16 Kas) — 915 inceleme turu 1, doğrulanmış (yüksek/orta güven) kurulumlar
Kurallar: her kalem önce "zaten kurulu mu" kontrol (claude mcp list, claude plugin list, ~/.claude/skills, npm ls -g, pip show, where). Kuruluysa ATLA yaz.
Repo klonları: C:\AI\araclar\<ad> altına. Skill'ler: ~/.claude/skills/<ad>. Kurulum hata verirse 1 kez düzeltmeyi dene, olmazsa ENGEL yaz, sıradakine geç.
RAM: aynı anda tek ağır kurulum (torch gibi); bilgisayarı zorlama. npm için npm.cmd kullan.
Her kalem sonunda C:\Projeler\omer-skills\rapor\inceleme-1116\kur-1-sonuc.tsv dosyasına satır ekle: ad<TAB>KURULDU|ATLA(zaten)|ENGEL<TAB>kısa not.
Bitince yeni kurulan skill/plugin/MCP'leri "her şeyimiz" dizinine işlemek için tools/katalog_yenile.py çalıştır.

1. Agent SDK — C:\AI\araclar\agent-sdk içinde npm.cmd init -y && npm.cmd i @anthropic-ai/claude-agent-sdk
2. Augustus (LLM güvenlik tarayıcısı) — go varsa: go install github.com/praetorian-inc/augustus/cmd/augustus@latest ; yoksa GitHub release binary'si (github.com/praetorian-inc/augustus)
3. Chrome DevTools MCP — claude mcp add chrome-devtools --scope user -- npx -y chrome-devtools-mcp@latest (varsa atla)
4. Competitor Content Skill — git clone https://github.com/haoanyan/competitor-content-skill ~/.claude/skills/competitor-content-skill
5. Cortex Suite — git clone https://github.com/Artistsyn/cortex_suite C:\AI\araclar\cortex_suite ; README'deki MCP kurulumunu uygula
6. Craft MCP — claude mcp add --transport http --scope user craft https://mcp.craft.do/my/mcp
7. Hexfield Deck — code --install-extension ile (marketplace id README'den: github.com/jimblom/Hexfield-Deck); code yoksa klonla
8. HumanAtlas — git clone https://github.com/ashemag/human-atlas C:\AI\araclar\human-atlas ; npm.cmd ci
9. Lemo OpusCar plugin — claude plugin marketplace add lemomo-ai/lemo-opuscar ; claude plugin install lemo-opuscar@lemolab
10. MetaTrader5 — pip install MetaTrader5
11. MinGW (WinLibs) — winget install BrechtSanders.WinLibs.POSIX.UCRT --accept-package-agreements --accept-source-agreements
12. Mintlify CLI — npm.cmd i -g @mintlify/cli
13. OpenCode — npm.cmd i -g opencode-ai
14. OpenRider — git clone https://github.com/openrider-game/openrider C:\AI\araclar\openrider
15. PyTorch — pip show torch; yoksa pip install torch (CPU değil CUDA sürümü: pytorch.org komutuna bak; nvidia-smi ile CUDA sürümünü kontrol et)
16. pnpm — npm.cmd i -g pnpm
17. PinterestDownloader — git clone https://github.com/x7007x/PinterestDownloader C:\AI\araclar\PinterestDownloader
18. gstack — zaten kurulu olmalı (~/.claude/skills/gstack); değilse git clone https://github.com/garrytan/gstack ~/.claude/skills/gstack && setup
19. Spline MCP — claude mcp add --transport http --scope user spline https://mcp.spline.design/mcp
20. Vercel plugin — claude plugin install vercel-plugin (ya da npx plugins add vercel/vercel-plugin); hafızada CC'ye kurulacağı yazılıydı
21. VideoSOS — git clone https://github.com/timoncool/videosos C:\AI\araclar\videosos ; npm.cmd install
22. allstar — git clone https://github.com/ossf/allstar C:\AI\araclar\allstar (GitHub App; yalnız klon)
23. animated-website skill — git clone https://github.com/ANIS151993/Animated-Website-skill ~/.claude/skills/animated-website
24. Supabase MCP — claude mcp list'te supabase yoksa: claude mcp add --transport http --scope user supabase https://mcp.supabase.com/mcp
25. camel-ai — pip install camel-ai
26. Blender Cell Fracture — blender --command extension install --enable cell_fracture (Blender yolu: where blender / Program Files)
27. house-rules plugin — npx claudepluginhub laicluse/agent-fieldkit --plugin house-rules
28. web-security skill — npx -y skills add academind/ai-config --skill web-security --agent claude-code
29. zoom-out skill — npx skills add https://github.com/mattpocock/skills --skill zoom-out

KURMA (bilerek atlandı, Ömer'e rapor edilecek): RTX 4090 Ada unlock (GPU firmware değişikliği, kart bozulma riski), WSL Ubuntu-24.04 (Ömer 29 Eki: ayrı Linux kurulmayacak), Astra/Classic Editor (WordPress siteye ait), Cloud SQL MCP (GCP projesi gerekir → hesap), Tiled (uygulama), Brave (zaten kurulu).
