import os, subprocess, sys
BL = r"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
base = os.path.abspath("rapor/hiz-h3/t31"); W = os.path.expanduser(r"~\Desktop\Claude ile yapılanlar\hiz-h3-t2\doku\Fabric030\Fabric030_1K-JPG_NormalGL.jpg")
for tag, extra in [("g3", dict(VGAIN="0.60,0.96,2.09"))]:
    out = os.path.abspath(f"rapor/hiz-h3/t32/{tag}"); os.makedirs(out, exist_ok=True)
    env = dict(os.environ, NOCUT="1", ZERO="1", SOL="0", EDGE="1", DEDUP="0", EXPO="0", TEXGAIN="1.0", FLOORK="0.002", WEAVESTR="0.9", WEAVESCALE="14", WEAVE=W, **extra)
    subprocess.run([BL, "-b", "-P", "tools/blender_turntable5.py", "--", base + "/duz.glb", base + "/duz.glb.tex.png", out, "240", "50", "576", "1024", "1", "1", "EEVEE", "4"], env=env, stdout=subprocess.DEVNULL, check=True)
    print(tag, os.listdir(out))
