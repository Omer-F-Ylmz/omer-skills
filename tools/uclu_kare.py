"""On / 45 / yan karelerini tek jpg'de birlestirir ve zemin medyanini (nokta haric) olcer.
Kullanim: python tools/uclu_kare.py <kare_klasoru> <cikis.jpg> [kare1 kare2 kare3]"""
import sys, os
import numpy as np
from PIL import Image
d, out = sys.argv[1], sys.argv[2]
ks = [int(x) for x in sys.argv[3:6]] or [1, 44, 61]
ims = [Image.open(os.path.join(d, "k_%04d.png" % k)).convert("RGB") for k in ks]
for k, im in zip(ks, ims):
    a = np.asarray(im, float).mean(2); m = (a > 25) & (a < 140)  # kravat zemini ~ koyu; fon/nokta disarida
    print("kare", k, "orta bolge medyan lum %.1f" % np.median(a[a.shape[0] // 3: 2 * a.shape[0] // 3, a.shape[1] // 3: 2 * a.shape[1] // 3]))
w = 560; ims = [im.resize((w, int(im.height * w / im.width))) for im in ims]
c = Image.new("RGB", (w * len(ims), ims[0].height))
for i, im in enumerate(ims): c.paste(im, (i * w, 0))
c.save(out, quality=88)
