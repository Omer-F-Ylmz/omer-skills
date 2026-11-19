import os, subprocess, sys, time
R = r"C:\Projeler\omer-skills"
f = os.path.join(R, r"rapor\hiz-h3\kravat_crop.png")
for ad, extra in (("a_wave", {}), ("b_wave0", {"WAVEA": "0"}), ("a2_wave", {})):
    d = os.path.join(R, "rapor", "hiz-h3", "t37", ad); os.makedirs(d, exist_ok=True)
    t = time.time()
    p = subprocess.run([sys.executable, os.path.join(R, "tools", "foto_video.py"), f, d],
                       env={**os.environ, **extra}, capture_output=True, text=True, timeout=900, cwd=R)
    s = "%s %.1fs exit=%d | %s\n" % (ad, time.time() - t, p.returncode, p.stdout.strip().splitlines()[-1:] or p.stderr[-200:])
    open(os.path.join(R, r"rapor\hiz-h3\t37\sonuc.txt"), "a").write(s)
