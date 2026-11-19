"""Hizli yargi: mevcut duz.glb uzerinde secili kareleri foto_video.py ile ayni ortamla render eder, uclu jpg yapar.
Kullanim: python tools/kare_dene.py <klasor_a(duz.glb iceren)> <cikis_klasoru> [ANAHTAR=DEGER ...]   (kareler 1,44,61)"""
import os, subprocess, sys
T = os.path.dirname(os.path.abspath(__file__))
BL = r"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
a, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]); os.makedirs(out, exist_ok=True)
glb = os.path.join(a, "duz.glb")
env = dict(EDGECOL="0.05", BKGAIN="2.2", SHEENW="0.3", SPECL="0.1", ROUGH="0.75", NOCUT="1", ZERO="1", SOL="0", EDGE="1", DEDUP="0", EXPO="0", TEXGAIN="1.0", VGAIN="0.57,0.98,2.09", FLOORK="0.002", WEAVESTR="0.9", WEAVESCALE="14",
           WEAVE=os.path.expanduser(r"~\Desktop\Claude ile yapılanlar\hiz-h3-t2\doku\Fabric030\Fabric030_1K-JPG_NormalGL.jpg"))
for kv in sys.argv[3:]:
    k, v = kv.split("=", 1); env[k] = v
full = {**os.environ, **env}
for f in (1, 44, 61):
    subprocess.run([BL, "-b", "-P", os.path.join(T, "blender_turntable5.py"), "--", glb, glb + ".tex.png", out, "240", "50", "1152", "2048", str(f), str(f), "EEVEE", "4"], env=full, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=300)
subprocess.run([sys.executable, os.path.join(T, "uclu_kare.py"), out, os.path.join(out, "uclu.jpg")], check=True)
