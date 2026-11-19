"""TUR 49: Khronos + fon (BGLIFT/FLOORK) A/B, TAM KARE (kravat + fon) foto yaninda.
Kullanim: python tools/t49_fon_ab.py <duz.glb> <foto.png> <cikis> [VIEW] [BGLIFT:FLOORK;...]"""
import os, re, subprocess, sys
import numpy as np
from PIL import Image
T = os.path.dirname(os.path.abspath(__file__))
BL = r"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
glb, foto, out = [os.path.abspath(p) for p in sys.argv[1:4]]
view = sys.argv[4] if len(sys.argv) > 4 else "Khronos PBR Neutral"
combos = (sys.argv[5] if len(sys.argv) > 5 else "1:0.002;2:0.002;3:0.002;4:0.002").split(";")
src = open(os.path.join(T, "foto_video.py"), encoding="utf-8").read()
base = eval(re.search(r"^env = (dict\(dict\(.*\*\*os\.environ\))", src, re.M).group(1), {"os": os, "dict": dict})
TEX = glb + ".tex.png"
os.makedirs(out, exist_ok=True)
ph = Image.open(foto).convert("RGB")
rows, tiles = [], []
for c in combos:
    bgl, fk = c.split(":"); d = os.path.join(out, "em%s_f%s" % (bgl, fk)); os.makedirs(d, exist_ok=True)  # bgl = CYCEMIT
    fr = []
    for f in (1, 61):
        subprocess.run([BL, "-b", "-P", os.path.join(T, "blender_turntable5.py"), "--", glb, TEX, d, "240", "50", "1152", "2048", str(f), str(f), "EEVEE", "4"],
                       env={**base, **os.environ, "VIEW": view, "DEDUP": "0", "CYCEMIT": bgl, "FLOORK": fk}, check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=600)
        fr.append(np.asarray(Image.open(os.path.join(d, "k_%04d.png" % f)).convert("RGB"), float))
    a = fr[0]; bgm = np.median(np.vstack([a[100:300, 50:300].reshape(-1, 3), a[1700:1950, 800:1100].reshape(-1, 3)]), 0)
    print(f"BGLIFT {bgl} FLOORK {fk}: fon medyan {np.round(bgm, 1)} kravat bant medyan {np.round(np.median(a[200:1000, 520:640].reshape(-1, 3), 0), 1)}")
    tiles.append(fr)
pa = np.asarray(ph, float); fb = np.vstack([pa[:12, :12].reshape(-1, 3), pa[-12:, -12:].reshape(-1, 3)])
print("foto kose (fon) medyan", np.round(np.median(fb, 0), 1), "foto shape", pa.shape)
H = 900; sc = lambda im: np.asarray(Image.fromarray(im.astype("uint8")).resize((int(im.shape[1] * H / im.shape[0]), H)), float)
for k, f in enumerate((1, 61)):
    row = np.hstack([sc(pa)] + [sc(t[k]) for t in tiles])
    Image.fromarray(row.astype("uint8")).save(os.path.join(out, "tam_kare_%s.jpg" % ("on" if f == 1 else "yan")), quality=88)
print("yazildi", out)
