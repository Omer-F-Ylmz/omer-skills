"""Kravat zemin parlakligi ust/orta/alt (noktalar haric medyan). Kullanim: python bolge_olc.py <foto|kare.png> ..."""
import sys, numpy as np
from PIL import Image
for p in sys.argv[1:]:
    a = np.asarray(Image.open(p).convert("RGB"), float); g = a.mean(2)
    bg = np.median(np.concatenate([g[:, :30], g[:, -30:]], axis=1), axis=1, keepdims=True)
    m = np.abs(g - bg) > 20
    m[:, :int(a.shape[1] * .15)] = False; m[:, -int(a.shape[1] * .15):] = False
    ys = np.where(m.sum(1) > 20)[0]; y0, y1 = ys.min(), ys.max(); h = (y1 - y0) / 3
    out = []
    for k in range(3):
        mm = m.copy(); mm[:int(y0 + k * h)] = False; mm[int(y0 + (k + 1) * h):] = False
        v = g[mm]; v = v[v < 130]; out.append(round(float(np.median(v)), 1))
    print(p.split("/")[-1], "ust/orta/alt", out, "yukseklik", y1 - y0)
