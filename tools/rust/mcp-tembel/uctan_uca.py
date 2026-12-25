import json, os, sys, tempfile, time
from pathlib import Path
K = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(K / ".kos/skill-dongu"))
from dongu import calistir, ortam  # noqa: E402
EXE = str(K / ".kos/is-sec-target/release/mcp-tembel.exe")
sys.stdout.reconfigure(encoding="utf-8")
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
    (Path(t) / "ayar.yaml").write_text("sunucu:\n  liman: 8443\n  ad: çiğdem\n", encoding="utf-8")
    c = {a: {"command": EXE, "args": ["--ad", a, "--bos", "60", "--", *k], "env": {"MCP_TEMBEL_DIZIN": str(Path(t) / "onbellek")}} for a, k in
         {"zip": ["cmd", "/c", "zip-mcp"], "mcp-json-yaml-toml": ["uvx", "mcp-json-yaml-toml"]}.items()}
    for tur in (1, 2):
        s = time.monotonic()
        o, rc, e = calistir(["claude", "-p", "mcp-json-yaml-toml data_query aracıyla ayar.yaml içinden .sunucu değerini, zip echo aracıyla 'ğüş' metnini oku. İki sonucu tek satırda yaz.", "--model", "claude-haiku-5-5",
                             "--setting-sources", "project", "--strict-mcp-config", "--mcp-config", json.dumps({"mcpServers": c}), "--output-format", "stream-json", "--verbose", "--no-session-persistence",
                             "--permission-mode", "dontAsk", "--allowedTools", "mcp__zip,mcp__mcp-json-yaml-toml,ToolSearch"], ortam(), t, 240)
        d = [json.loads(x) for x in o.splitlines() if x.startswith("{")]
        i = next(x for x in d if x.get("subtype") == "init")
        print(tur, [(m["name"], m["status"]) for m in i["mcp_servers"]], sum(x.startswith("mcp__") for x in i["tools"]), "araç |", d[-1].get("result", "")[:200], "|", d[-1].get("total_cost_usd"), f"{time.monotonic() - s:.0f} sn")
    print((Path(t) / "onbellek/gunluk.log").read_text(encoding="utf-8"))
