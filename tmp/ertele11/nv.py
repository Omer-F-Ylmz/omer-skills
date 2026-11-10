import os,json,urllib.request,numpy as np
print({k:(k in os.environ) for k in ["NVIDIA_API_KEY","NVIDIA_NIM_API_KEY"]})
k=os.environ.get("NVIDIA_API_KEY") or os.environ.get("NVIDIA_NIM_API_KEY")
o=json.loads(open("tmp/ertele11/sorgu-gomme.json",encoding="utf-8").read()); ts=list(o)[:3]
r=urllib.request.Request("https://integrate.api.nvidia.com/v1/embeddings",data=json.dumps({"model":"baai/bge-m3","input":ts,"encoding_format":"float"}).encode(),
  headers={"Authorization":"Bearer "+k,"Content-Type":"application/json","User-Agent":"ertele-katalog/1"})
v=[x["embedding"] for x in json.load(urllib.request.urlopen(r,timeout=60))["data"]]
for t,e in zip(ts,v): a,b=np.array(o[t]),np.array(e); print(len(e),round(float(a@b/np.linalg.norm(a)/np.linalg.norm(b)),4))
