"""ERTELE-3 tur8: düzeltilmiş `ara` uçtan uca, 4 set (120 tarif); argv: set dizini. Sonuç olc8b.jsonl."""
import json, sys, time
from pathlib import Path
B = Path(__file__).parent; KOK = B.parents[1]; sys.path.insert(0, str(KOK / "tools")); import ertele_katalog as ek
d = ek._dizin()
SETLER = ["tmp/ertele9/tarif.jsonl", "tmp/ertele10/tarif31.jsonl", "tmp/ertele7/tarif.jsonl", "tmp/ertele7/tarif2.jsonl"]
f = SETLER[int(sys.argv[1])]; t0 = time.time()
for i, x in enumerate(l for l in (KOK / f).read_text(encoding="utf-8").splitlines() if l.strip()):
    t = json.loads(x); o = ek.ara(t["tarif"])
    adlar = [y.split(" · ")[0].strip() for y in o.splitlines() if " · " in y and not y.startswith("  ")]
    hedef = d[t["ad"]]["yol"]
    sira = next((j + 1 for j, a in enumerate(adlar) if d.get(a, {}).get("yol") == hedef), None)
    with open(B / "olc8b.jsonl", "a", encoding="utf-8") as w:
        w.write(json.dumps(dict(f=f, i=i, ad=t["ad"], sira=sira, uyari="UYARI" in o), ensure_ascii=False) + "\n")
print(f, f"{time.time()-t0:.0f} sn")
