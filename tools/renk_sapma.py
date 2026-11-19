import sys, numpy as np
from PIL import Image
# renk_sapma.py foto kare : foto orta sutun seridi ile karedeki kravat (parlak zeminden ayrilan koyu serit) ortalama RGB sapmasi
f = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(float)
k = np.asarray(Image.open(sys.argv[2]).convert("RGB")).astype(float)
h, w, _ = f.shape
pf = f[int(h*.45):, int(w*.25):int(w*.75)].reshape(-1, 3)
H, W, _ = k.shape
band = k[int(H*.25):int(H*.75)]
# kravat: satir basina en koyu 40 px'lik orta bolge yerine genis esik: sutun ortalamasi en dusuk 60 px
col = band.mean(axis=(0, 2)); xs = np.argsort(col)[:60]
pk = band[:, xs].reshape(-1, 3)
mf, mk = pf.mean(0), pk.mean(0)
print("foto", mf.round(1), "kare", mk.round(1), "sapma %", (abs(mk.mean()-mf.mean())/mf.mean()*100).round(2), "parlak(p95) foto", np.percentile(pf.mean(1),95).round(0), "kare", np.percentile(pk.mean(1),95).round(0))
