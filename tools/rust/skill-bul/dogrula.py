import json, sys, tempfile
from pathlib import Path
K = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(K / ".kos/skill-dongu"))
from dongu import calistir, ortam  # noqa: E402
sys.stdout.reconfigure(encoding="utf-8")
for p, istek, bek in (("ccp-pazarlama-seo-1", "Odoo'da e-ticaret sitemin ödeme ve kargo ayarlarını kuracağım", "odoo"), ("ccp-genel-2", "Ekiple haftalık birebir görüşmeye hazırlanmam lazım", "one-on-one"), ("ccp-video-ses-3", "Stripe webhook'larını güvenli karşılayan kod", "stripe")):
    with tempfile.TemporaryDirectory(prefix="yuk-", ignore_cleanup_errors=True) as t:
        o, rc, e = calistir(["claude", "-p", f"{p} skill'ini çağır ve şu iş için uygun alt skill'i bulup oku: {istek}. Yalnız seçtiğin alt skill'in adını yaz.", "--model", "claude-haiku-5-5", "--strict-mcp-config", "--mcp-config", '{"mcpServers":{}}', "--output-format", "stream-json", "--verbose", "--no-session-persistence",
                             "--permission-mode", "dontAsk", "--allowedTools", "Skill,Read,Bash(skill-bul *)"], ortam(), t, 240)
        d = [json.loads(x) for x in o.splitlines() if x.startswith("{")]
        c = [f"{b['name']}:{str(b['input'])[:110]}" for x in d if x.get("type") == "assistant" for b in x["message"]["content"] if b.get("type") == "tool_use"]
        ilk = next(x["message"]["usage"] for x in d if x.get("type") == "assistant")
        print("GEÇTİ" if bek in str(c[1:]) and any("skill-arsiv" in x for x in c) else "KALDI", c, "|", str(d[-1].get("result"))[:120], round(d[-1]["total_cost_usd"], 4), "ilk tur", sum(ilk.get(k, 0) for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")))
