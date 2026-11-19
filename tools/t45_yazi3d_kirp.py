import subprocess, sys, time, os
R = r"C:\Projeler\omer-skills"
PY = sys.executable
D = os.path.join(R, "rapor", "hiz-h3", "t45_yazi3d")
os.makedirs(D, exist_ok=True)
log = open(os.path.join(D, "hat.log"), "w", encoding="utf-8")
ENV = dict(os.environ)


def run(c, ad):
    t = time.time()
    r = subprocess.run(c, stdout=log, stderr=subprocess.STDOUT, cwd=R, env=ENV, timeout=1500)
    log.write(f"\n== {ad} {time.time()-t:.1f}s rc={r.returncode}\n"); log.flush()
    return time.time() - t


t0 = time.time()
ac = run([PY, ".kos/kopru/t2_ac.py"], "t2_ac")
gy = run([PY, "tools/gorsel_yazi_3d.py", "yalniz", "polished 18k gold cufflink, vivid saturated gold, single object",
          "--ad", "t45_altin_kirp", "--kirp", "0.85",
          "--t2", "--sicak --cascade 1024 --adim 5 --texadim 5 --texsize 2048 --faces 40000"], "gorsel_yazi_3d")
open(os.path.join(D, "ozet.txt"), "w").write(f"t2_ac {ac:.1f}\nhat(FLUX+kirp+T2, sicak sunucu) {gy:.1f}\ntoplam {time.time()-t0:.1f}\n")
