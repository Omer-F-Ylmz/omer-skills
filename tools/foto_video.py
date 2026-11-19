"""TEK KOMUT: foto -> duz urun GLB (duz_urun_model.py) -> 240 kare 2K turntable (DEDUP=1) -> mp4 (10 sn, 24 fps).
Kullanim: python tools/foto_video.py <foto.png> <cikis_klasoru> [ornek=4]"""
import os, subprocess, sys, time
T = os.path.dirname(os.path.abspath(__file__))
BL = r"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
foto, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
samp = sys.argv[3] if len(sys.argv) > 3 else "4"
os.makedirs(out, exist_ok=True)
glb = os.path.join(out, "duz.glb")
t0 = time.time()
subprocess.run([sys.executable, os.path.join(T, "duz_urun_model.py"), foto, glb], check=True, env={**dict(SIMETRIK="1", WAVEA="0.001"), **os.environ})  # TUR 35: simetrik siluet + kumas dalgasi; TUR 39: yan karede yilan gibi kivrildigi icin 0.003 -> 0.001 (kapatmak: SIMETRIK=0 WAVEA=0)
dotk = float(os.environ.get("DOTK", "0.4"))  # TUR 33: beyaz nokta solgunlugu; parlak piksellere (v>110) ek kazanc, zemin degismez
if dotk > 0:
    import numpy as np; from PIL import Image
    tp = glb + ".tex.png"; a = np.asarray(Image.open(tp).convert("RGB"), float)
    Image.fromarray(np.clip(a + dotk * np.maximum(a - 110, 0), 0, 255).astype("uint8")).save(tp)
t1 = time.time()
env = dict(dict(CYCEMIT="2", EDGECOL="0.15",BKGAIN="2.2", SHEENW="0.3", SPECL="0.1", ROUGH="0.75", NOCUT="1", ZERO="1", SOL="0", EDGE="1", DEDUP="1", EXPO="0", TEXGAIN="1.0", VGAIN="0.57,0.98,2.09", FLOORK="0.002", WEAVESTR="0.9", WEAVESCALE="14", WEAVE=os.path.expanduser(r"~\Desktop\Claude ile yapılanlar\hiz-h3-t2\doku\Fabric030\Fabric030_1K-JPG_NormalGL.jpg")), **os.environ)  # TUR 29: ambientCG Fabric030 (CC0) dokuma normal  # TUR 28: renk sapmasi <%5 + temas golgesi
kare = os.path.join(out, "kare"); os.makedirs(kare, exist_ok=True)
subprocess.run([BL, "-b", "-P", os.path.join(T, "blender_turntable5.py"), "--", glb, glb + ".tex.png", kare,
                "240", "50", "1152", "2048", "1", "240", "EEVEE", samp], env=env, check=True, stdout=subprocess.DEVNULL)
t2 = time.time()
mp4 = os.path.join(out, "turntable.mp4")
ff = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", "24", "-i", os.path.join(kare, "k_%04d.png"),
      "-vf", "scale=out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p",
      "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-movflags", "+faststart"]  # PROMPT-1: RGB->YUV BT.601 varsayilan + etiketsiz = oynaticida renk kaymasi
try:  # NVENC 2.6 s, libx264 17 s; -b:v 0 olmadan -cq bit hizi tavanina takilir (2K'da bloklanma)
    subprocess.run(ff + ["-c:v", "h264_nvenc", "-preset", "p5", "-tune", "hq", "-rc", "vbr", "-cq", "18", "-b:v", "0", "-spatial-aq", "1", "-temporal-aq", "1", "-bf", "3", mp4], check=True, env=env, timeout=300)
except subprocess.CalledProcessError:
    subprocess.run(ff + ["-c:v", "libx264", "-preset", "slow", "-tune", "film", "-crf", "18", mp4], check=True, env=env, timeout=300)
t3 = time.time()
print(f"model {t1-t0:.1f}s render {t2-t1:.1f}s ffmpeg {t3-t2:.1f}s TOPLAM {t3-t0:.1f}s -> {mp4}")
