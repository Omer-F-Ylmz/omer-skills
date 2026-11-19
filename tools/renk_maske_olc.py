"""Kravat bolgesi renk sapmasi: girdi kare dizisi (k_%04d.png) vs v2v 2K mp4. Maske = girdide satir arka planindan (kenar sutunlari) farkli piksel.
Kullanim: python renk_maske_olc.py <girdi_klasor> <v2v_2k.mp4> [kare_sayisi=120] [adim=12]"""
import subprocess, sys, numpy as np, tempfile, os
from PIL import Image
d, mp4 = sys.argv[1], sys.argv[2]
n = int(sys.argv[3]) if len(sys.argv) > 3 else 120
st = int(sys.argv[4]) if len(sys.argv) > 4 else 12
tmp = tempfile.mkdtemp()
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp4, "-vf", "scale=576:1024", os.path.join(tmp, "o_%04d.png")], check=True)
res = []
for i in range(1, n + 1, st):
    a = np.asarray(Image.open(os.path.join(d, "k_%04d.png" % i)).convert("RGB").resize((576, 1024)), float)
    b = np.asarray(Image.open(os.path.join(tmp, "o_%04d.png" % i)).convert("RGB"), float)
    bg = np.median(np.concatenate([a[:, :40], a[:, -40:]], axis=1), axis=1, keepdims=True)  # satir arka plani
    m = (np.abs(a - bg).sum(axis=2) > 40)
    m[:, :150] = False; m[:, -150:] = False  # yalniz merkez seridi
    m[:100] = False; m[-120:] = False
    if m.sum() < 500: continue
    ra, rb = a[m].mean(0), b[m].mean(0)
    res.append((i, int(m.sum()), ra, rb, 100 * np.abs(ra - rb).mean() / 255, 100 * np.abs(ra - rb).max() / max(ra.max(), 1)))
    print("kare %3d piksel %6d girdi %s cikti %s sapma(ort) %.2f%% kanal-max %.1f%%" % (i, m.sum(), ra.round(1), rb.round(1), res[-1][4], res[-1][5]))
print("ORT sapma %.2f%%  EN KOTU kanal %.1f%%" % (np.mean([r[4] for r in res]), max(r[5] for r in res)))
