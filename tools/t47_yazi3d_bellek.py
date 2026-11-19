"""TUR 47: yazi->3D hat + bellek/GPU sayaclari (typeperf Pages/sec, Committed Bytes; nvidia-smi). Yalniz kendi surecleri."""
import subprocess, sys, time, os, threading
R = r"C:\Projeler\omer-skills"
PY = sys.executable
D = os.path.join(R, "rapor", "hiz-h3", "t47_bellek")
os.makedirs(D, exist_ok=True)
logp = os.path.join(D, "hat.log")
log = open(logp, "w", encoding="utf-8")

import psutil
_stop = []


def ornekle():
    f = open(os.path.join(D, "bellek.csv"), "w")
    f.write("epoch,ram_pct,avail_mb,swap_used_mb,py_adet\n")
    while not _stop:
        v, s = psutil.virtual_memory(), psutil.swap_memory()
        n = sum(1 for p in psutil.process_iter(["name"]) if (p.info["name"] or "").lower().startswith("python"))
        f.write(f"{time.time():.0f},{v.percent},{v.available>>20},{s.used>>20},{n}\n"); f.flush()
        time.sleep(5)


threading.Thread(target=ornekle, daemon=True).start()
tp = type("P", (), {"terminate": lambda self: _stop.append(1)})()
ns =subprocess.Popen(["nvidia-smi", "--query-gpu=timestamp,memory.used,utilization.gpu", "--format=csv,noheader", "-l", "5"],
                      stdout=open(os.path.join(D, "gpu.csv"), "w"), stderr=subprocess.DEVNULL)
marks = {}


def izle():
    while "bitti" not in marks:
        try:
            t = open(logp, encoding="utf-8", errors="replace").read()
        except OSError:
            t = ""
        if "FLUX tamam" in t and "flux_bitti" not in marks:
            marks["flux_bitti"] = time.time()
        time.sleep(2)


threading.Thread(target=izle, daemon=True).start()


def run(c, ad):
    t = time.time()
    r = subprocess.run(c, stdout=log, stderr=subprocess.STDOUT, cwd=R, env=dict(os.environ), timeout=1500)
    log.write(f"\n== {ad} {time.time()-t:.1f}s rc={r.returncode}\n"); log.flush()
    return time.time() - t


t0 = time.time()
try:
    ac = run([PY, ".kos/kopru/t2_ac.py"], "t2_ac")
    t1 = time.time()
    gy = run([PY, "tools/gorsel_yazi_3d.py", "yalniz", "polished 18k gold cufflink, vivid saturated gold, single object",
              "--ad", "t47_altin_bellek3", "--seed", "777", "--kirp", "0.85",
              "--t2", "--sicak --cascade 1024 --adim 5 --texadim 5 --texsize 2048 --faces 40000"], "gorsel_yazi_3d")
finally:
    marks["bitti"] = 1
    for p in (tp, ns):
        p.terminate()
fb = marks.get("flux_bitti")
open(os.path.join(D, "ozet.txt"), "w").write(
    f"t2_ac {ac:.1f}\nhat {gy:.1f}\nflux_bitis_sn(hat basindan) {(fb - t1) if fb else -1:.0f}\n"
    f"t2_asamasi_sn {(t1 + gy - fb) if fb else -1:.0f}\nt1_epoch {t1:.0f}\nflux_epoch {fb or 0:.0f}\nson_epoch {t1+gy:.0f}\n")

