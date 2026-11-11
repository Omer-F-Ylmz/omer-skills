"""coz8.pid'deki surec bitene kadar 60 sn arayla bekler, sonra coz8.py'yi bakim86 girdisiyle calistirir."""
import subprocess, sys, time
from pathlib import Path
import psutil
R = Path(__file__).resolve().parent.parent
try:
    pid = int((R / "rapor/coz8.pid").read_text().strip())
except Exception:
    pid = 0
while pid and psutil.pid_exists(pid) and psutil.Process(pid).status() != psutil.STATUS_ZOMBIE:
    time.sleep(60)
subprocess.run([sys.executable, "-I", str(R / "tools/coz8.py"), "--girdi", str(R / "rapor/bakim86-girdi.tsv"),
                "--cikti", str(R / "docs/video-tarama/kurulum-coz-8b.tsv")], cwd=str(R))
