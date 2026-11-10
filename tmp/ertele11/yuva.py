"""ERTELE-3 tur8: kolları bir kez hesapla (kollar.json), yuva/RRF varyantlarını önbellekten ölç."""
import json, sys, collections, runpy
from pathlib import Path
B = Path(__file__).parent; KOK = B.parents[1]
sys.path.insert(0, str(KOK / "tools")); import ertele_katalog as ek
import numpy as np
d = ek._dizin(); KF = B / "kollar.json"
SETLER = ["tmp/ertele9/tarif.jsonl", "tmp/ertele10/tarif31.jsonl", "tmp/ertele7/tarif.jsonl", "tmp/ertele7/tarif2.jsonl"]
if not KF.exists():
    onb = json.loads((B / "sorgu-gomme.json").read_text(encoding="utf-8"))
    yollar = json.loads((ek.EV / "ertele-gomme.json").read_text(encoding="utf-8")); G = np.load(ek.GOMME).astype(np.float32)
    K = {}
    for f in SETLER:
        for x in (KOK / f).read_text(encoding="utf-8").splitlines():
            if not x.strip(): continue
            t = json.loads(x)["tarif"]
            bm = [a for p, a in sorted(((p, a) for a, p in ek._bm25(t, d).items() if p > 0), reverse=True)][:300]
            q = np.asarray(onb[t], np.float32); an = dict(zip(yollar, (G @ (q / np.linalg.norm(q))).tolist()))
            K[t] = [bm, [a for _, a in sorted(((an[d[a]["yol"]], a) for a in d), reverse=True)][:300]]
    KF.write_text(json.dumps(K, ensure_ascii=False), encoding="utf-8")
K = json.loads(KF.read_text(encoding="utf-8"))
TR = {a for a in d if " · ne zaman: " in d[a]["acik"]}
def tekil(l):
    o, g = [], set()
    for a in l:
        if d[a]["yol"] not in g: g.add(d[a]["yol"]); o.append(a)
    return o
def sira(l, h):
    y = d[h]["yol"]; return next((i + 1 for i, a in enumerate(tekil(l)) if d[a]["yol"] == y), 9999)
def yuva(b, g, n): bt = tekil([a for a in b if a in TR])[:n]; return bt + [a for a in g if a not in bt]
V = {"gm": lambda b, g: g, "yuva2": lambda b, g: yuva(b, g, 2), "yuva3": lambda b, g: yuva(b, g, 3), "yuva4": lambda b, g: yuva(b, g, 4)}
for f in SETLER:
    s = collections.defaultdict(list)
    for x in (KOK / f).read_text(encoding="utf-8").splitlines():
        if x.strip():
            t = json.loads(x); b, g = K[t["tarif"]]
            for v, fn in V.items(): s[v].append(sira(fn(b, g), t["ad"]))
    print(f, " ".join(f"{v}:{sum(r<=8 for r in rs)}/{sum(r<=12 for r in rs)}/{sum(r<=20 for r in rs)}" for v, rs in s.items()))
