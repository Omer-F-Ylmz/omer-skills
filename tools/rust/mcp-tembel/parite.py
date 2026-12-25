import json, os, queue, subprocess, sys, threading, time
from pathlib import Path

EXE = str(Path(__file__).resolve().parents[3] / ".kos/is-sec-target/release/mcp-tembel.exe")
CFG = Path(os.environ.get("MCP_CFG") or Path(os.environ["APPDATA"]) / "Claude/claude_desktop_config.json")
INIT = {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "parite", "version": "1"}}


class Istemci:
    def __init__(self, komut, env):
        self.p = subprocess.Popen(komut, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env=env, creationflags=0x08000000)
        self.q, self.n = queue.Queue(), 0
        threading.Thread(target=self.oku, daemon=True).start()

    def oku(self):
        for s in self.p.stdout:
            if s.strip().startswith(b"{"):
                self.q.put(json.loads(s))
        self.q.put(None)

    def yaz(self, m):
        self.p.stdin.write(json.dumps(m).encode() + b"\n")
        self.p.stdin.flush()

    def iste(self, y, p=None, sure=180):
        self.n += 1
        self.yaz({"jsonrpc": "2.0", "id": self.n, "method": y, "params": p or {}})
        son = time.monotonic() + sure
        while True:
            m = self.q.get(timeout=max(0.1, son - time.monotonic()))
            if m is None:
                raise RuntimeError("kapandı")
            if m.get("id") == self.n and "method" not in m:
                return m.get("result", {"HATA": m.get("error")})

    def ac(self):
        t = time.monotonic()
        i = self.iste("initialize", INIT)
        self.yaz({"jsonrpc": "2.0", "method": "notifications/initialized"})
        a = self.iste("tools/list")
        return i, a, time.monotonic() - t

    def bitir(self):
        self.p.stdin.close()
        try:
            self.p.wait(6)
        except subprocess.TimeoutExpired:
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(self.p.pid)], capture_output=True)


def agac_mb(pid):
    k = subprocess.run(["powershell", "-NoProfile", "-Command", "Get-CimInstance Win32_Process | Select-Object ProcessId,ParentProcessId,PrivatePageCount | ConvertTo-Json -Compress"], capture_output=True, creationflags=0x08000000).stdout
    P = json.loads(k)
    aile, eklendi = {pid}, True
    while eklendi:
        eklendi = False
        for p in P:
            if p["ParentProcessId"] in aile and p["ProcessId"] not in aile:
                aile.add(p["ProcessId"])
                eklendi = True
    return sum(int(p["PrivatePageCount"] or 0) for p in P if p["ProcessId"] in aile) / 2**20, len(aile)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    c = json.loads(CFG.read_text(encoding="utf-8"))["mcpServers"]
    cagri = json.loads((Path(__file__).parent / "parite-cagri.json").read_text(encoding="utf-8"))
    top = [0, 0]
    for ad in sys.argv[1:] or cagri:
        t = c[ad]
        env = {**os.environ, **{k: str(v) for k, v in (t.get("env") or {}).items()}, "MCP_TEMBEL_DIZIN": str(Path(EXE).parent / "tembel-test")}
        ham = [t["command"], *t.get("args", [])]
        arac, arg = cagri.get(ad) or (None, None)
        try:
            d = Istemci(ham, env)
            i1, a1, s1 = d.ac()
            m1, n1 = agac_mb(d.p.pid)
            r1 = d.iste("tools/call", {"name": arac, "arguments": arg}) if arac else None
            d.bitir()
            sar = [EXE, "--ad", ad, "--bos", "0", "--", *ham]
            x = Istemci(sar, env); x.ac(); x.bitir()
            b = Istemci(sar, env)
            i2, a2, s2 = b.ac()
            m2, n2 = agac_mb(b.p.pid)
            r2 = b.iste("tools/call", {"name": arac, "arguments": arg}) if arac else None
            m3, n3 = agac_mb(b.p.pid)
            b.bitir()
            time.sleep(0.5)
            kalan = agac_mb(b.p.pid)[1]
            top[0] += m1; top[1] += m2
            print(f"{ad:22} init {'=' if i1 == i2 else 'FARK'} araç {len(a1.get('tools', []))} {'=' if a1 == a2 else 'FARK'} çağrı {arac} {'-' if not arac else '=' if r1 == r2 else 'FARK'} | açılış {s1:.2f} → {s2:.3f} sn | {m1:.0f} MB/{n1} → {m2:.1f} MB/{n2} (çağrıdan sonra {m3:.0f}/{n3}) kalan {kalan}", flush=True)
            if arac and r1 != r2:
                print("   ", json.dumps(r1, ensure_ascii=False)[:300], "\n   ", json.dumps(r2, ensure_ascii=False)[:300])
        except Exception as e:
            print(f"{ad:22} HATA {type(e).__name__} {str(e)[:200]}", flush=True)
    print(f"toplam {top[0]:.0f} MB → {top[1]:.0f} MB")


if __name__ == "__main__":
    main()
