"""1011c kuru deneme: 4 kalem (ikisi bilerek zaman asimina duser) -> asili surec 0 kaniti.
Kullanim: python tools/kurulum_d2_kuru_1011c.py [modul_yolu]   (varsayilan tools/kurulum_d2.py; .bak-1011c ile kirmizi kontrol)
Gercek SONUC dosyasina yazmaz (tmp'e yonlendirilir)."""
import importlib.util, subprocess, sys, tempfile, time
from pathlib import Path

yol = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent / "kurulum_d2.py").resolve()
sys.argv = [str(yol)]  # modul bayrak okur
sys.path.insert(0, str(yol.parent))
from importlib.machinery import SourceFileLoader
spec = importlib.util.spec_from_loader("kd2", SourceFileLoader("kd2", str(yol)))
M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
M.SONUC = Path(tempfile.mkdtemp()) / "sonuc.tsv"
M.ram_bekle = lambda: True
M.agir_mi = lambda r: False
M.duman = lambda *a: (True, "kuru")
M.duman_log = lambda *a: None
YENI = hasattr(M, "HAFIF_SURE")
if YENI: M.HAFIF_SURE, M.SURE_PAY = 12, 4
MARK = "KURU1011C_ASILI"
ASILI = f"import subprocess,sys,time;subprocess.Popen([sys.executable,'-c','#{MARK}\\nimport time;time.sleep(600)']);time.sleep(600)"


def say():
    ps = ("Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | Where-Object {$_.CommandLine -match '" + MARK + "'} | Measure-Object | % Count")
    return int(subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True).stdout.strip() or 0)


def ic(r):
    if r["kalem"] == "ASILI-DIS":
        M.DL.son = None  # ic sinir devre disi: dis sinir + agac oldurme yolu sinanir
        return M.run([sys.executable, "-c", ASILI], 600)
    if r["kalem"] == "ASILI":
        return M.run([sys.executable, "-c", ASILI], 600)  # dis sinirdan uzun: dis sinir tetiklenmeli / ic sinir kisa olmali
    return M.yaz(r["kalem"], r["sinif"], r["kaynak"], "KURULDU", "", "hizli")


M._isle_ic = ic
satir = [{"kalem": k, "sinif": "CLI", "kaynak": "gh:x/" + k} for k in ("HIZLI1", "ASILI", "ASILI-DIS", "HIZLI2")]
t0 = time.time()
if YENI:
    for r in satir: M._isle0(r)
else:  # eski surum: dogrudan run() ile 3 sn sinir, agac oldurme var mi
    M.run([sys.executable, "-c", ASILI], 3)
sure = time.time() - t0
time.sleep(2)
n = say()
print(f"surum={'YENI' if YENI else 'ESKI'} sure={sure:.1f}s asili_surec={n}")
print("sonuc:", M.SON.get("ASILI-DIS"))
subprocess.run(["powershell", "-NoProfile", "-Command", "Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | Where-Object {$_.CommandLine -match '" + MARK + "'} | % { Stop-Process -Id $_.ProcessId -Force }"], capture_output=True)
sys.exit(0 if n == 0 else 1)
