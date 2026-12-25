import json, os, subprocess, sys, tempfile, time
from pathlib import Path
from parite import EXE, Istemci, agac_mb

SAHTE = r'''
import json, sys, time, threading, os
k = threading.Lock()
def y(m):
    with k:
        sys.stdout.write(json.dumps(m) + "\n"); sys.stdout.flush()
SAY = os.environ["SAYAC"]
open(SAY, "a").write("x")
def cagri(m):
    a = m["params"]["arguments"]; ad = m["params"]["name"]
    if ad == "bekle":
        time.sleep(a["sn"])
    if ad == "cok":
        os._exit(3)
    y({"jsonrpc": "2.0", "id": m["id"], "result": {"content": [{"type": "text", "text": a.get("m", "") * a.get("kat", 1)}]}})
print("gürültü satırı", flush=True)
for s in sys.stdin:
    m = json.loads(s); q = m.get("method")
    if q == "initialize":
        y({"jsonrpc": "2.0", "id": m["id"], "result": {"protocolVersion": m["params"]["protocolVersion"], "capabilities": {"tools": {"listChanged": True}}, "serverInfo": {"name": "sahte", "version": "1"}}})
    elif q == "tools/list":
        c = m["params"].get("cursor")
        ek = [{"name": "yeni", "inputSchema": {"type": "object"}}] if os.path.exists(SAY + ".yeni") else []
        y({"jsonrpc": "2.0", "id": m["id"], "result": {"tools": [{"name": n, "inputSchema": {"type": "object", "x": 1.0}} for n in ("bekle", "cok", "yaz")] + ek}})
    elif q == "tools/call":
        threading.Thread(target=cagri, args=(m,)).start()
    elif "id" in m and q:
        y({"jsonrpc": "2.0", "id": m["id"], "error": {"code": -32601, "message": "yok"}})
'''


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        f, say = Path(t) / "sahte.py", Path(t) / "sayac"
        f.write_text(SAHTE, encoding="utf-8")
        env = {**os.environ, "MCP_TEMBEL_DIZIN": str(Path(t) / "ş dizin"), "SAYAC": str(say), "PYTHONIOENCODING": "utf-8"}
        kac = lambda: len(say.read_text()) if say.exists() else 0
        ac = lambda bos: Istemci([EXE, "--ad", "sahte", "--bos", str(bos), "--", sys.executable, str(f)], env)
        cagir = lambda i, ad, **a: i.iste("tools/call", {"name": ad, "arguments": a}, 30)
        sonuc = []
        def bak(ad, ok, ek=""):
            sonuc.append(ok); print("GEÇTİ" if ok else "KALDI", ad, ek, flush=True)
        a = ac(0); a.ac(); a.bitir()
        bak("ilk açılış sunucuyu 1 kez başlatır", kac() == 1)
        b = ac(2); i, l, s = b.ac()
        bak("ikinci açılış önbellekten, sunucu başlamaz", kac() == 1 and len(l["tools"]) == 3, f"{s:.3f} sn")
        bak("önbellekte 1.0 birebir", '"x":1.0' in (Path(t) / "ş dizin/sahte.json").read_text(encoding="utf-8").replace(" ", ""))
        bak("ping sunucuyu başlatmaz", b.iste("ping") == {} and kac() == 1)
        r = cagir(b, "yaz", m="ğüşıöç🎉")
        bak("ilk çağrı sunucuyu açar, Türkçe bozulmaz", r["content"][0]["text"] == "ğüşıöç🎉" and kac() == 2)
        r = cagir(b, "yaz", m="ş", kat=3_000_000)
        bak("6 MB yanıt", len(r["content"][0]["text"]) == 3_000_000)
        r = cagir(b, "yaz", m="a" * 4_000_000)
        bak("4 MB istek", len(r["content"][0]["text"]) == 4_000_000)
        cagir(b, "bekle", sn=4, m="t")
        bak("süren çağrıda boşta sayılmaz", kac() == 2)
        time.sleep(5)
        n = agac_mb(b.p.pid)[1]
        bak("boşta kapanır", n <= 2, f"süreç {n}")
        r = cagir(b, "yaz", m="geri")
        bak("sonraki çağrıda yeniden açılır", r["content"][0]["text"] == "geri" and kac() == 3)
        r = cagir(b, "cok")
        bak("sunucu çökerse hata döner", "HATA" in r, json.dumps(r, ensure_ascii=False)[:120])
        r = cagir(b, "yaz", m="yine")
        bak("çökmeden sonra çalışır", r["content"][0]["text"] == "yine" and kac() == 4)
        time.sleep(5)
        for k in range(20):
            b.yaz({"jsonrpc": "2.0", "id": f"e{k}", "method": "tools/call", "params": {"name": "bekle", "arguments": {"sn": 0.2, "m": str(k)}}})
        gelen = {}
        while len(gelen) < 20:
            m = b.q.get(timeout=20)
            if str(m.get("id", "")).startswith("e"):
                gelen[m["id"]] = m["result"]["content"][0]["text"]
        bak("kapalıyken 20 eşzamanlı çağrı, tek başlatma", all(gelen[f"e{k}"] == str(k) for k in range(20)) and kac() == 5)
        b.yaz({"jsonrpc": "2.0", "id": 9001, "method": "tools/call", "params": {"name": "bekle", "arguments": {"sn": 60}}})
        b.yaz({"jsonrpc": "2.0", "method": "notifications/cancelled", "params": {"requestId": 9001}})
        time.sleep(7)
        n = agac_mb(b.p.pid)[1]
        bak("iptal edilen çağrı boşta kapanmayı engellemez", n <= 2, f"süreç {n}")
        Path(str(say) + ".yeni").write_text("1")
        cagir(b, "yaz", m="x"); time.sleep(1)
        bildirim = []
        while not b.q.empty():
            bildirim.append(b.q.get().get("method"))
        l = b.iste("tools/list")
        bak("araç listesi değişince bildirir ve yeniler", "notifications/tools/list_changed" in bildirim and len(l["tools"]) == 4)
        b.bitir()
        for tur in (1, 2):
            n0 = kac(); e = ac(0)
            r = e.iste("server/discover")
            i, l, s = e.ac()
            r2 = e.iste("prompts/list")
            bak(f"initialize öncesi yoklama tur {tur}", r.get("HATA", {}).get("code") == -32601 and r2.get("HATA", {}).get("code") == -32601 and len(l["tools"]) == 4 and kac() == n0 + (1 if tur == 1 else 0), f"başlatma {kac() - n0}")
            e.bitir()
        time.sleep(0.5)
        k = subprocess.run(["powershell", "-NoProfile", "-Command", f"(Get-CimInstance Win32_Process | Where-Object {{$_.CommandLine -like '*sahte.py*' -and $_.Name -eq 'python.exe'}}).Count"], capture_output=True, text=True).stdout.strip()
        bak("istemci kapanınca artık süreç kalmaz", k in ("", "0"), k)
        c = Istemci([EXE, "--ad", "yok", "--", "boyle-bir-komut-yok"], env)
        r = c.iste("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "x", "version": "1"}}, 20)
        bak("olmayan komut anlaşılır hata", "HATA" in r, json.dumps(r, ensure_ascii=False)[:140]); c.bitir()
        print(sum(sonuc), "/", len(sonuc))


if __name__ == "__main__":
    main()
