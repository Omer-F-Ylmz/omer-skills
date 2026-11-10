"""UserPromptSubmit jev ipucu: hızlı yol (hedef p95 < 500 ms) + ağır iş arka planda.
Hızlı yol: kapı kontrolü → bekleyen öneri varsa bas (önceki istemin arka plan sonucu) → ağır işçiyi ayrık süreç olarak başlat → çık.
İşçi (--arka): jev hook'u tam bütçeyle (LLM çağrısı dahil) koşar, çıktıyı ~/.config/jev/bekleyen-<oturum>.json'a yazar.
Fail-open: her durumda exit 0. Kapı/tavan/bütçe jev.skill.hook içinde."""
import io
import json
import os
import runpy
import subprocess
import sys
import time

BEKLE_OMUR = 600  # sn: bekleyen öneri bu süreden eskiyse basılmaz
CFG = os.path.join(os.path.expanduser("~"), ".config", "jev")


def _oturum(g):
    try:
        s = json.loads(g or "{}").get("session_id") or "x"
    except ValueError:
        s = "x"
    return "".join(ch for ch in s if ch.isalnum() or ch in "-_")[:64] or "x"


def _jev_kos(girdi, kapi):
    """jev hook'unu (tam bütçe) koşar, stdout'u döndürür."""
    os.environ["JEV_SKILL_HOOK"] = kapi
    jev = os.path.join(os.path.dirname(os.path.abspath(__file__)), "jev")
    os.chdir(jev)
    sys.path.insert(0, jev)
    sys.argv = ["jev", "hook"]
    import jev.skill
    jev.skill.HOOK_SN = 8.0  # arka işçi: hızlı yolun 2 sn sınırı yok, LLM çağrısına gerçek bütçe
    ham = io.BytesIO()  # jev cli sys.stdout.reconfigure çağırır: StringIO yetmez, TextIOWrapper gerekir
    sys.stdin = io.TextIOWrapper(io.BytesIO(girdi.encode("utf-8")), encoding="utf-8")
    eski = sys.stdout
    sys.stdout = cik = io.TextIOWrapper(ham, encoding="utf-8", write_through=True)
    try:
        runpy.run_module("jev", run_name="__main__")
    except SystemExit:
        pass
    finally:
        sys.stdout = eski
    cik.flush()
    return ham.getvalue().decode("utf-8")


try:
    if os.environ.get("CC_PROFIL"):
        sys.exit(0)
    import winreg
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as k:  # kapı kullanıcı ortamında (PS sarmalayıcıyla aynı kaynak)
        kapi = winreg.QueryValueEx(k, "JEV_SKILL_HOOK")[0]
    if kapi != "1":
        sys.exit(0)
    if len(sys.argv) > 2 and sys.argv[1] == "--arka":  # ağır işçi: önceki hızlı süreç girdiyi dosyaya bıraktı
        with open(sys.argv[2], encoding="utf-8") as f:
            girdi = f.read()
        os.remove(sys.argv[2])
        cikti = _jev_kos(girdi, kapi).strip()
        if cikti:
            hedef = os.path.join(CFG, f"bekleyen-{_oturum(girdi)}.json")
            with open(hedef + ".tmp", "w", encoding="utf-8") as f:
                json.dump({"t": time.time(), "cikti": cikti}, f, ensure_ascii=False)
            os.replace(hedef + ".tmp", hedef)
        sys.stdout.flush()
        os._exit(0)
    girdi = sys.stdin.read()
    os.makedirs(CFG, exist_ok=True)
    bek = os.path.join(CFG, f"bekleyen-{_oturum(girdi)}.json")
    if os.path.exists(bek):  # önceki istemin arka plan önerisi: eskimediyse bas, sil
        try:
            with open(bek, encoding="utf-8") as f:
                b = json.load(f)
            os.remove(bek)
            if time.time() - b["t"] < BEKLE_OMUR and b.get("cikti"):
                sys.stdout.write(b["cikti"])
        except (OSError, ValueError, KeyError):
            pass
    gecici = os.path.join(CFG, f"girdi-{os.getpid()}.json")
    with open(gecici, "w", encoding="utf-8") as f:
        f.write(girdi)
    # 0x08000000 CREATE_NO_WINDOW | 0x00000008 DETACHED_PROCESS | 0x00000200 CREATE_NEW_PROCESS_GROUP
    subprocess.Popen([sys.executable, os.path.abspath(__file__), "--arka", gecici], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                     stderr=subprocess.DEVNULL, creationflags=0x08000208, close_fds=True)
except BaseException:
    pass
sys.stdout.flush()
os._exit(0)
