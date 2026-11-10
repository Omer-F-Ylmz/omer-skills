"""ERTELE-3 tur8: kol bazında sıra (BM25 / gömme / RRF) ve füzyon varyantları; sorgu gömmesi önbellekten (yoksa CF)."""
import json, sys, collections
from pathlib import Path
import numpy as np
KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK / "tools"))
import ertele_katalog as ek

SETLER = ["tmp/ertele9/tarif.jsonl", "tmp/ertele10/tarif31.jsonl", "tmp/ertele7/tarif.jsonl", "tmp/ertele7/tarif2.jsonl"]
ONB = Path(__file__).with_name("sorgu-gomme.json")
onb = json.loads(ONB.read_text(encoding="utf-8")) if ONB.exists() else json.loads((KOK / "tmp/ertele10/sorgu-gomme.json").read_text(encoding="utf-8"))
d = ek._dizin()
yollar = json.loads((ek.EV / "ertele-gomme.json").read_text(encoding="utf-8"))
G = np.load(ek.GOMME).astype(np.float32)
eksik = [json.loads(x)["tarif"] for f in SETLER for x in (KOK / f).read_text(encoding="utf-8").splitlines() if x.strip()]
eksik = [t for t in dict.fromkeys(eksik) if t not in onb]
for i in range(0, len(eksik), 50):
    for t, v in zip(eksik[i:i + 50], ek._gom(eksik[i:i + 50])):
        onb[t] = v
ONB.write_text(json.dumps(onb, ensure_ascii=False), encoding="utf-8")

def kollar(t):
    bm = sorted(((p, ad) for ad, p in ek._bm25(t, d).items() if p > 0), reverse=True)
    q = np.asarray(onb[t], dtype=np.float32); an = dict(zip(yollar, (G @ (q / np.linalg.norm(q))).tolist()))
    gm = sorted(((an[d[ad]["yol"]], ad) for ad in d), reverse=True)
    return [a for _, a in bm], [a for _, a in gm]

def tekil(liste):
    o, gor = [], set()
    for a in liste:
        if d[a]["yol"] not in gor:
            gor.add(d[a]["yol"]); o.append(a)
    return o

def rrf(bm, gm, wb, wg, k=60, derin=200):
    c = collections.Counter()
    for l, w in ((bm, wb), (gm, wg)):
        for i, a in enumerate(l[:derin]):
            c[a] += w / (k + i)
    return [a for a, _ in c.most_common()]

def sira(liste, hedef):
    y = d[hedef]["yol"]
    return next((i + 1 for i, a in enumerate(tekil(liste)) if d[a]["yol"] == y), 9999)

VAR = {"bm": lambda b, g: b, "gm": lambda b, g: g, "rrf11": lambda b, g: rrf(b, g, 1, 1),
       "rrf12": lambda b, g: rrf(b, g, 1, 2), "rrf13": lambda b, g: rrf(b, g, 1, 3),
       "rrf11k10": lambda b, g: rrf(b, g, 1, 1, 10), "rrf12k10": lambda b, g: rrf(b, g, 1, 2, 10)}
sonuc = {}
for f in SETLER:
    s = collections.defaultdict(list)
    for x in (KOK / f).read_text(encoding="utf-8").splitlines():
        if not x.strip(): continue
        t = json.loads(x); b, g = kollar(t["tarif"])
        for v, fn in VAR.items():
            s[v].append(sira(fn(b, g), t["ad"]))
    sonuc[f] = s
    print(f, " ".join(f"{v}:{sum(r<=8 for r in rs)}/{sum(r<=12 for r in rs)}/{sum(r<=20 for r in rs)}" for v, rs in s.items()))
Path(__file__).with_name("fuzyon.json").write_text(json.dumps(sonuc), encoding="utf-8")

# tur8 ek: BM25 yalnız Türkçe 'ne zaman' satırı olan tanımlarda (İngilizce açıklamada Türkçe tarif gürültü üretir) + sırayla birleştirme
TR = {a for a in d if " · ne zaman: " in d[a]["acik"]}
def serpistir(b, g, nb=1, ng=1):
    o, ib, ig = [], iter(b), iter(g)
    while True:
        al = [x for _ in range(nb) for x in [next(ib, None)]] + [x for _ in range(ng) for x in [next(ig, None)]]
        if all(x is None for x in al): return o
        o += [x for x in al if x is not None]
VAR2 = {"trrrf11": lambda b, g: rrf([a for a in b if a in TR], g, 1, 1), "trrrf11k10": lambda b, g: rrf([a for a in b if a in TR], g, 1, 1, 10),
        "ser11": lambda b, g: serpistir(b[:200], g), "trser11": lambda b, g: serpistir([a for a in b if a in TR][:200], g)}
print("TR", len(TR))
for f in SETLER:
    s = collections.defaultdict(list)
    for x in (KOK / f).read_text(encoding="utf-8").splitlines():
        if not x.strip(): continue
        t = json.loads(x); b, g = kollar(t["tarif"])
        for v, fn in VAR2.items():
            s[v].append(sira(fn(b, g), t["ad"]))
    print(f, " ".join(f"{v}:{sum(r<=8 for r in rs)}/{sum(r<=12 for r in rs)}/{sum(r<=20 for r in rs)}" for v, rs in s.items()))

# tur8 ek2: ilk K yuva Türkçe-anahtarlı BM25'e, kalanı gömme sırası
def yuva(b, g, K):
    bt = [a for a in b if a in TR][:K]
    return bt + [a for a in g if a not in bt]
SON = {}
for f in SETLER:
    s = collections.defaultdict(list)
    for x in (KOK / f).read_text(encoding="utf-8").splitlines():
        if not x.strip(): continue
        t = json.loads(x); b, g = kollar(t["tarif"])
        for K in (2, 3, 4):
            s[f"yuva{K}"].append(sira(yuva(b, g, K), t["ad"]))
        s["gm"].append(sira(g, t["ad"]))
    SON[f] = s
    print(f, " ".join(f"{v}:{sum(r<=8 for r in rs)}/{sum(r<=12 for r in rs)}/{sum(r<=20 for r in rs)}/{sum(r<=50 for r in rs)}" for v, rs in s.items()))
Path(__file__).with_name("yuva.json").write_text(json.dumps(SON), encoding="utf-8")
