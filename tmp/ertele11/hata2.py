import sys,json,traceback
sys.path.insert(0,"tools"); import ertele_katalog as ek, numpy as np
t=[json.loads(x)["tarif"] for x in open("tmp/ertele9/tarif.jsonl",encoding="utf-8") if x.strip()][25]
onb=json.loads((ek.EV/"ertele-sorgu-gomme.json").read_text(encoding="utf-8")); print("onbellekte",t in onb, len(onb))
try:
    yollar=json.loads((ek.EV/"ertele-gomme.json").read_text(encoding="utf-8")); print("yollar",len(yollar))
    G=np.load(ek.GOMME); print("G",G.shape,G.dtype)
    q=ek._gom([t]); print("q",len(q[0]))
except Exception: traceback.print_exc(limit=3)
