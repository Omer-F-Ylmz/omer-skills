"""v2v 416x736 mp4 -> 1152x2048 mp4: ffmpeg kareler -> upscayl (x4, dizin modu, GPU) -> ffmpeg lanczos 1152x2048.
python tools/v2v_buyut2k.py <girdi.mp4> <cikti.mp4> [model=upscayl-lite-4x]. Sure/adim basar."""
import os, shutil, subprocess, sys, time

APP = r"C:\Users\pc\Desktop\Claude ile yapılanlar\araclar\link30eki\upscayl\app\resources"
FF = shutil.which("ffmpeg") or "ffmpeg"


def run(c):
    r = subprocess.run(c, capture_output=True, text=True, errors="replace", creationflags=0x08000000, env=dict(os.environ), timeout=1200)
    if r.returncode:
        sys.exit(f"rc {r.returncode}: {r.stderr[-400:]}")


def main(girdi, cikti, model="upscayl-lite-4x"):
    ad = os.path.splitext(os.path.basename(cikti))[0]
    d = os.path.join(os.path.dirname(os.path.abspath(cikti)), ad + "_kare")
    a, b = os.path.join(d, "in"), os.path.join(d, "out")
    os.makedirs(a, exist_ok=True); os.makedirs(b, exist_ok=True)
    t0 = time.time()
    run([FF, "-y", "-i", girdi, os.path.join(a, "%04d.png")]); t1 = time.time()
    run([os.path.join(APP, "bin", "upscayl-bin.exe"), "-i", a, "-o", b, "-m", os.path.join(APP, "models"), "-n", model, "-s", "4", "-f", "png"]); t2 = time.time()
    run([FF, "-y", "-framerate", "24", "-i", os.path.join(b, "%04d.png"), "-vf", "scale=1152:2048:flags=lanczos", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", cikti]); t3 = time.time()
    print(f"kare {t1-t0:.0f}s upscayl {t2-t1:.0f}s kodlama {t3-t2:.0f}s toplam {t3-t0:.0f}s -> {cikti}")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    main(*sys.argv[1:4])
