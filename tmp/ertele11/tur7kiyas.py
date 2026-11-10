import json,sys
from pathlib import Path
B=Path(__file__).parent; sys.path.insert(0,"tools"); import ertele_katalog as ek
d=ek._dizin(); K=json.loads((B/"kollar.json").read_text(encoding="utf-8"))
def tekil(l):
    o,g=[],set()
    for a in l:
        if d[a]["yol"] not in g: g.add(d[a]["yol"]); o.append(a)
    return o
es=top=0
T={}
for f in ["tmp/ertele9/tarif.jsonl","tmp/ertele7/tarif.jsonl"]:
    for i,x in enumerate(l for l in open(f,encoding="utf-8") if l.strip()): T[(f,i)]=json.loads(x)
for x in open("tmp/ertele10/parca.jsonl",encoding="utf-8"):
    p=json.loads(x); t=T.get((p["f"],p["i"]))
    if not t: continue
    bm=tekil([a for a in K[t["tarif"]][0]])[:14]
    y=d[t["ad"]]["yol"]; r=next((j+1 for j,a in enumerate(bm) if d[a]["yol"]==y),None)
    top+=1; es+= (r is None)==(p["sira"] is None)
print("tur7 bulundu/bulunmadi BM25-yalniz ile ayni:",es,"/",top)
