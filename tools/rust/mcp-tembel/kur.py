"""mcp-tembel'i Desktop ve CC yapılandırmasındaki MCP'lerin önüne koyar. python kur.py (yalnız listeler) · --uygula · --geri <yedek>  [--yalniz desktop|cc|gercek]"""
import json, os, shutil, sys, time
from pathlib import Path

D = Path(__file__).resolve().parent
KAYNAK = D.parents[2] / ".kos/is-sec-target/release/mcp-tembel.exe"
KOK = Path(os.environ["LOCALAPPDATA"]) / "mcp-tembel"
EXE = KOK / "mcp-tembel.exe"
AYAR = {"desktop": Path(os.environ["APPDATA"]) / "Claude/claude_desktop_config.json", "cc": Path.home() / ".claude.json",
        "gercek": Path(os.environ["LOCALAPPDATA"]) / "Claude-Data/claude_pzs8sxrjxfjjc/claude_desktop_config.json"}
BOS = {  # boşta kapanma (sn); 0 = açıldıktan sonra oturum boyunca açık (durum tutan sunucular)
    "mcp-json-yaml-toml": 900, "zip": 900, "image-resize": 900, "shadertoy": 900, "threejs": 900, "coop-anything": 900, "google-analytics": 900,
    "forma": 0, "code-mode": 0, "chrome-devtools": 0, "threejs-devtools-mcp": 0, "rea": 0, "opengame": 0, "ruflo": 0, "token-savior": 0, "playproof": 0,
}


def sar(ad, t):
    return {**t, "command": str(EXE), "args": ["--ad", ad, "--bos", str(BOS[ad]), "--", t["command"], *t.get("args", [])]}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    a = sys.argv[1:]
    hedef = [a[a.index("--yalniz") + 1]] if "--yalniz" in a else list(AYAR)
    if "--geri" in a:
        y = KOK / "yedek" / a[a.index("--geri") + 1]
        for h in hedef:
            eski = y / f"{h}.json"
            if eski.exists():
                c = json.loads(AYAR[h].read_text(encoding="utf-8"))
                c["mcpServers"].update(json.loads(eski.read_text(encoding="utf-8")))
                yaz(AYAR[h], c)
                print("geri alındı", h)
        return
    y = KOK / "yedek" / time.strftime("%Y%m%d-%H%M%S")
    if "--uygula" in a:
        y.mkdir(parents=True)
        if not EXE.exists() or EXE.read_bytes() != KAYNAK.read_bytes():
            shutil.copy2(KAYNAK, EXE)
    for h in hedef:
        c = json.loads(AYAR[h].read_text(encoding="utf-8"))
        s = c.get("mcpServers", {})
        is_ = {k: v for k, v in s.items() if k in BOS and v.get("command") and "mcp-tembel" not in v["command"]}
        print(h, len(is_), "sunucu:", " ".join(is_))
        if "--uygula" in a and is_:
            (y / f"{h}.json").write_text(json.dumps(is_, ensure_ascii=False, indent=1), encoding="utf-8")
            c["mcpServers"] = {k: sar(k, v) if k in is_ else v for k, v in s.items()}
            yaz(AYAR[h], c)
            print("  uygulandı, yedek", y.name)


def yaz(yol, c):
    g = yol.with_name(yol.name + ".tembel-tmp")
    g.write_text(json.dumps(c, ensure_ascii=False, indent=2), encoding="utf-8")
    json.loads(g.read_text(encoding="utf-8"))
    os.replace(g, yol)


if __name__ == "__main__":
    main()
