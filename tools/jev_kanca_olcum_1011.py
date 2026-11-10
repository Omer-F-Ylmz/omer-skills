"""jev_kanca.py hizli yol olcumu: N kez (varsayilan 20) tam sureci baslat->cik suresi, p50/p95. Arka isci gercekten baslar."""
import json, subprocess, sys, time, statistics
from pathlib import Path

N = int(sys.argv[1]) if len(sys.argv) > 1 else 20
kanca = Path(__file__).parent / "jev_kanca.py"
ms = []
for i in range(N):
    girdi = json.dumps({"session_id": f"olcum1011-{i}", "prompt": "olcum istemi: bu bir hiz testi"})
    t0 = time.perf_counter()
    r = subprocess.run([sys.executable, str(kanca)], input=girdi, capture_output=True, text=True, timeout=30)
    ms.append((time.perf_counter() - t0) * 1000)
    assert r.returncode == 0, r.returncode
    time.sleep(0.3)
ms.sort()
p = lambda q: ms[min(len(ms) - 1, int(round(q * (len(ms) - 1))))]
print(f"n={N} min={ms[0]:.0f} p50={statistics.median(ms):.0f} p95={p(0.95):.0f} max={ms[-1]:.0f} ms")
