import json,urllib.request,numpy as np
o=json.loads(open("tmp/ertele11/sorgu-gomme.json",encoding="utf-8").read())
ts=list(o)[:5]
r=json.load(urllib.request.urlopen(urllib.request.Request("http://localhost:11434/api/embed",data=json.dumps({"model":"bge-m3","input":ts}).encode()),timeout=120))["embeddings"]
for t,v in zip(ts,r):
    a,b=np.array(o[t]),np.array(v); print(round(float(a@b/np.linalg.norm(a)/np.linalg.norm(b)),4))
