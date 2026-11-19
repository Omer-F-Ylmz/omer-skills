"""PROMPT-1 (1): mp4 120. kare vs render k_0120.png kanal basina ort. mutlak fark + kravat bolgesi medyan farki.
Kullanim: python tools/t48_renk_olc.py <k_0120.png> <mp4> [<mp4>...]"""
import subprocess, sys, os, json
import numpy as np
from PIL import Image
ref = np.asarray(Image.open(sys.argv[1]).convert("RGB"), float)
for mp4 in sys.argv[2:]:
    pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=color_space,color_range,color_primaries,color_transfer,bit_rate", "-of", "json", mp4], capture_output=True, text=True).stdout)["streams"][0]
    png = mp4 + ".k120.png"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp4, "-vf", "select=eq(n\\,119),scale=in_color_matrix=bt709:in_range=tv,format=rgb24", "-frames:v", "1", png], check=True)
    a = np.asarray(Image.open(png).convert("RGB"), float)
    d = np.abs(a - ref)
    lum = ref.mean(2); m = (lum < 140) & (lum > 5)  # kravat bolgesi ~ zemin (koyu) pikseller
    ys, xs = np.nonzero(m); box = (ys.min(), ys.max(), xs.min(), xs.max())
    med_a = np.median(a[m], 0); med_r = np.median(ref[m], 0)
    print(os.path.basename(os.path.dirname(mp4)), "bytes", os.path.getsize(mp4), "bitrate", pr.get("bit_rate"), "tags", pr.get("color_space"), pr.get("color_primaries"), pr.get("color_transfer"), pr.get("color_range"))
    print("  MAE R,G,B", np.round(d.mean((0, 1)), 2), "| kravat-bolgesi medyan mp4", med_a, "ref", med_r, "fark", np.round(med_a - med_r, 1), "| maske px", int(m.sum()))
