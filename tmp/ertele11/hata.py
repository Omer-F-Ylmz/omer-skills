import sys,traceback,json,urllib.request,time
sys.path.insert(0,"tools"); import ertele_katalog as ek
for i in range(3):
    t=time.time()
    try:
        r=urllib.request.Request("http://localhost:11434/api/embed",data=json.dumps({"model":"bge-m3","input":[f"deneme sorgu {i}"]}).encode())
        json.load(urllib.request.urlopen(r,timeout=120)); print("ok",round(time.time()-t,1))
    except Exception as e: print("HATA",type(e).__name__,str(e)[:200],round(time.time()-t,1))
