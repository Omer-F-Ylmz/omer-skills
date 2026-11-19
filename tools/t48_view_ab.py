"""PROMPT-1 (2): VIEW A/B. Ayni GLB, on (f1) + yan (f61) kare; her VIEW icin kravat zemin medyani, vurgu kirpma orani, uclu jpg.
Kullanim: python tools/t48_view_ab.py <duz.glb> <foto.png> <cikis> [VIEW1;VIEW2;...]  (ALTIN=1 DEDUP=2 icin env ver; altin modunda foto gerekmez ama yine de verilir)"""
import os, re, subprocess, sys, time
import numpy as np
from PIL import Image
T = os.path.dirname(os.path.abspath(__file__))
BL = r"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
glb, foto, out = [os.path.abspath(p) for p in sys.argv[1:4]]
views = sys.argv[4].split(";") if len(sys.argv) > 4 else ["Standard", "Khronos PBR Neutral", "AgX"]
src = open(os.path.join(T, "foto_video.py"), encoding="utf-8").read()
envline = re.search(r"^env = (dict\(dict\(.*\*\*os\.environ\))", src, re.M).group(1)
base = {} if os.environ.get("ALTIN") == "1" else eval(envline, {"os": os, "dict": dict})  # foto_video varsayilan ortami (tek kaynak); altin modunda kravat ayarlari karismasin
TEX = os.environ.get("TEXARG") or glb + ".tex.png"
os.makedirs(out, exist_ok=True)
def band(a):  # kravat orta seridi (render 1152x2048: x 520..640, y 200..1000)
    return a[200:1000, 520:640].reshape(-1, 3)
def stats(a):
    b = band(a); lum = b.mean(1); zem = b[lum < np.percentile(lum, 70)]
    return np.median(zem, 0), float((b.max(1) >= 250).mean() * 100)
ph = np.asarray(Image.open(foto).convert("RGB"), float); h, w = ph.shape[:2]
pb = ph[int(h * .2):int(h * .8), int(w * .35):int(w * .65)].reshape(-1, 3); pl = pb.mean(1)
pm = np.median(pb[pl < np.percentile(pl, 70)], 0); print("foto zemin medyan", pm, "shape", ph.shape)
for v in views:
    tag = re.sub(r"\W", "", v); d = os.path.join(out, tag); os.makedirs(d, exist_ok=True)
    t0 = time.time(); fr = {}
    for f in (1, 61):
        subprocess.run([BL, "-b", "-P", os.path.join(T, "blender_turntable5.py"), "--", glb, TEX, d, "240", "50", "1152", "2048", str(f), str(f), "EEVEE", "4"],
                       env={**base, **os.environ, "VIEW": v, "DEDUP": "0"}, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=600)
        fr[f] = np.asarray(Image.open(os.path.join(d, "k_%04d.png" % f)).convert("RGB"), float)
    for f in (1, 61):
        m, c = stats(fr[f]); print(f"{v:22s} kare {f:2d} zemin {np.round(m)} foto'ya fark %{np.round((m - pm) / pm * 100, 1)} kirpma>=250 %{c:.2f}")
    print(f"  {v} {time.time() - t0:.0f} s")
    Image.fromarray(np.hstack([fr[1][150:1100], fr[61][150:1100]]).astype("uint8")).resize((1152, 950)).save(os.path.join(out, tag + "_on_yan.jpg"), quality=88)
