"""PROMPT-1 (3): kumas/kenar A/B. Her varyant: model (BEV*) + on(1)/yan(61)/45(31) kare; sure; uclu jpg -> rapor/hiz-h3/t48_e/<ad>_uclu.jpg
Kullanim: python tools/t48_kumas_ab.py"""
import os, re, subprocess, sys, time
import numpy as np
from PIL import Image
T = os.path.dirname(os.path.abspath(__file__)); R = r"C:\Projeler\omer-skills\rapor\hiz-h3"
BL = r"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
src = open(os.path.join(T, "foto_video.py"), encoding="utf-8").read()
base = eval(re.search(r"^env = (dict\(dict\(.*\*\*os\.environ\))", src, re.M).group(1), {"os": os, "dict": dict})
base = {**base, "SIMETRIK": "1", "WAVEA": "0.001", "DEDUP": "0"}
FOTO = os.path.join(R, "kravat_crop.png"); out = os.path.join(R, "t48_e"); os.makedirs(out, exist_ok=True)
VARS = {  # ad: (model env, render env)
    "a_taban": ({}, {}),
    "b_bevel": ({"BEVW": "0.006", "BEVSEG": "4"}, {}),
    "c_bevel_dokuma": ({"BEVW": "0.006", "BEVSEG": "4"}, {"WEAVESTR": "0.3"}),
    "d_ipek": ({"BEVW": "0.006", "BEVSEG": "4"}, {"WEAVESTR": "0.3", "ROUGH": "0.45", "SHEENW": "0.5"}),
}
for ad, (me, re_) in VARS.items():
    d = os.path.join(out, ad); os.makedirs(d, exist_ok=True); glb = os.path.join(d, "duz.glb"); t0 = time.time()
    subprocess.run([sys.executable, os.path.join(T, "duz_urun_model.py"), FOTO, glb], check=True, env={**os.environ, "SIMETRIK": "1", "WAVEA": "0.001", **me}, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=600)
    t1 = time.time(); fr = []
    for f in (1, 31, 61):
        subprocess.run([BL, "-b", "-P", os.path.join(T, "blender_turntable5.py"), "--", glb, os.path.join(R, "t48_a", "duz.glb.tex.png"), d, "240", "50", "1152", "2048", str(f), str(f), "EEVEE", "4"],
                       env={**base, **os.environ, **re_}, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=600)
        fr.append(np.asarray(Image.open(os.path.join(d, "k_%04d.png" % f)).convert("RGB")))
    print(ad, f"model {t1 - t0:.0f} s, 3 kare {time.time() - t1:.0f} s")
    Image.fromarray(np.hstack([x[250:1050, 380:780] for x in fr])).save(os.path.join(out, ad + "_uclu.jpg"), quality=90)
