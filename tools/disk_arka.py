"""DISK-ARKA-1: IDLE oncelikli, tek is parcacikli arka plan sikistirma iscisi (silme yok, geri alinabilir).
NTFS `compact /c /i /exe:lzx` ile yalniz soguk (30+ gun) klasorler ve ~/.claude/projects 15+ gunluk kayitlar.
Kapi: RAM>%80, CPU 30sn ort.>%40, oyun/tam ekran, oyun-modu bayragi -> 5 dk uyu. Dilim<=100 sn, ilerleme state.json'da.
Atlanan: .venv/venv/node_modules, model agirligi ve zaten sikisik uzantilar. Calistir: pythonw tools\\disk_arka.py"""
import os, sys, time, json, ctypes, subprocess, collections
import psutil

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAPOR = os.path.join(KOK, "rapor")
STATE = os.path.join(RAPOR, "disk-arka.state.json")
LOG = os.path.join(RAPOR, "disk-arka.log")
PIDF = os.path.join(RAPOR, "disk-arka.pid")
BAYRAK = os.path.join(KOK, ".kos", "kopru", "oyun-modu.bayrak")
YEREL = os.path.join(KOK, ".kos", "yerel-model")  # varsa yerel model calisiyor demek
HOME = os.path.expanduser("~")
DESK = os.path.join(HOME, "Desktop", "Claude ile yapılanlar", "araclar")

OYUNLAR = {"zenlesszonezero.exe", "genshinimpact.exe", "yuanshen.exe", "client-win64-shipping.exe"}
ATLA_DIR = {".laya-venv"}
ATLA_EXT = {".gguf", ".safetensors", ".pt", ".pth", ".zip", ".7z", ".rar", ".gz", ".xz", ".bz2", ".zst",
            ".mp4", ".mkv", ".mov", ".webm", ".mp3", ".png", ".jpg", ".jpeg", ".webp", ".gif"}
SLICE_S = 100          # dilim basi azami sn (<=2 dk)
UYKU_KAPI = 300        # kapi kapaliysa 5 dk
RAM_MAX, CPU_MAX = 90.0, 85.0       # 1011e: surec zaten IDLE oncelikte -> CPU esigi 85; RAM kullanici aktifken 90
GUN = 86400
BOS_ESIK_DK, RAM_BOS = 20.0, 95.0   # 1011c: bostalik>=20 dk -> oyun kapisi atlanir, RAM esigi 95


def log(*a):
    try:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + " ".join(str(x) for x in a) + "\n")
    except OSError:
        pass


def oncelik(p):
    try:
        p.nice(psutil.IDLE_PRIORITY_CLASS)
    except Exception as e:
        log("nice hata", e)
    try:
        p.ionice(psutil.IOPRIO_VERYLOW)
    except Exception as e:
        log("ionice hata", e)


# ---- kapi ----
class _LII(ctypes.Structure):
    _fields_ = [("cbSize", ctypes.c_uint), ("dwTime", ctypes.c_uint)]


def bostalik_dk():
    """Son kullanici girdisinden beri dakika (GetLastInputInfo + GetTickCount64)."""
    try:
        k = ctypes.windll.kernel32
        k.GetTickCount64.restype = ctypes.c_uint64
        li = _LII()
        li.cbSize = ctypes.sizeof(_LII)
        if not ctypes.windll.user32.GetLastInputInfo(ctypes.byref(li)):
            return 0.0
        simdi = k.GetTickCount64() & 0xFFFFFFFF  # dwTime 32 bit
        return ((simdi - li.dwTime) & 0xFFFFFFFF) / 60000.0
    except Exception:
        return 0.0

_cpu = collections.deque()
_son_cpu = [0.0]
_oyun = [0.0, False]
psutil.cpu_percent(None)


def tam_ekran_mi():
    try:
        u = ctypes.windll.user32
        hw = u.GetForegroundWindow()
        if not hw:
            return False
        from ctypes import wintypes
        r = wintypes.RECT()
        u.GetWindowRect(hw, ctypes.byref(r))
        w, h = u.GetSystemMetrics(0), u.GetSystemMetrics(1)
        if not (r.left <= 0 and r.top <= 0 and r.right >= w and r.bottom >= h):
            return False
        pid = wintypes.DWORD()
        u.GetWindowThreadProcessId(hw, ctypes.byref(pid))
        ad = psutil.Process(pid.value).name().lower()
        return ad not in {"explorer.exe", "searchhost.exe", "shellexperiencehost.exe", "applicationframehost.exe"}
    except Exception:
        return False


def oyun_var():
    simdi = time.time()
    if simdi - _oyun[0] < 10:
        return _oyun[1]
    _oyun[0] = simdi
    _oyun[1] = oyun_on_planda() or tam_ekran_mi()  # 1011e: arka planda/pencresiz oyun sureci kapiyi kapatmaz
    return _oyun[1]


def oyun_on_planda():
    try:
        from ctypes import wintypes
        u = ctypes.windll.user32
        hw = u.GetForegroundWindow()
        if not hw:
            return False
        pid = wintypes.DWORD()
        u.GetWindowThreadProcessId(hw, ctypes.byref(pid))
        return psutil.Process(pid.value).name().lower() in OYUNLAR
    except Exception:
        return False


def kapi():
    """None = gec, aksi halde neden metni."""
    try:
        if time.time() - os.path.getmtime(BAYRAK) < 60:
            return "oyun-modu bayragi"
    except OSError:
        pass
    if os.path.exists(YEREL):
        return "yerel-model"
    bos = bostalik_dk() >= BOS_ESIK_DK
    esik = RAM_BOS if bos else RAM_MAX
    if psutil.virtual_memory().percent > esik:
        return "RAM>%d" % esik
    simdi = time.time()
    if simdi - _son_cpu[0] >= 5:
        _son_cpu[0] = simdi
        _cpu.append((simdi, psutil.cpu_percent(None)))
    while _cpu and simdi - _cpu[0][0] > 30:
        _cpu.popleft()
    if len(_cpu) >= 3 and sum(v for _, v in _cpu) / len(_cpu) > CPU_MAX:
        return "CPU>%d" % CPU_MAX
    if not bos and oyun_var():
        return "oyun/tam ekran"
    return None


# ---- boyut ----
_gcfs = ctypes.windll.kernel32.GetCompressedFileSizeW
_gcfs.restype = ctypes.c_uint32
_gcfs.argtypes = [ctypes.c_wchar_p, ctypes.POINTER(ctypes.c_uint32)]


def disk_boyut(yol):
    hi = ctypes.c_uint32(0)
    lo = _gcfs("\\\\?\\" + yol, ctypes.byref(hi))
    if lo == 0xFFFFFFFF and ctypes.GetLastError() != 0:
        return 0
    return (hi.value << 32) | lo


# ---- yuruyus ----
def dizinler(kok):
    """Deterministik sirayla, atlananlar haric dizinler."""
    yigin = [kok]
    while yigin:
        d = yigin.pop()
        yield d
        try:
            alt = sorted((e.name for e in os.scandir(d) if e.is_dir(follow_symlinks=False)), reverse=True)
        except OSError:
            continue
        for ad in alt:
            if ad.lower() not in ATLA_DIR:
                yigin.append(os.path.join(d, ad))


def dosyalar(d):
    try:
        for e in os.scandir(d):
            try:
                if e.is_file(follow_symlinks=False):
                    st = e.stat(follow_symlinks=False)
                    yield e.path, st.st_size, st.st_mtime
            except OSError:
                continue
    except OSError:
        return


def uygun(yol, boyut, mtime, birim, simdi):
    if boyut < 8192 or os.path.splitext(yol)[1].lower() in ATLA_EXT:
        return False
    if birim["mod"] == "eski" and simdi - mtime < birim["gun"] * GUN:
        return False
    return True


def compact(dosya_listesi, cwd, bitis):
    """Dosyalari 40'ar toplu sikistir; kalan sure bitince keser. True = hepsi bitti."""
    for i in range(0, len(dosya_listesi), 40):
        kalan = bitis - time.time()
        if kalan < 3:
            return False
        grup = [os.path.basename(x) for x in dosya_listesi[i:i + 40]]
        pr = subprocess.Popen(["compact", "/c", "/i", "/exe:lzx"] + grup, cwd=cwd, stdout=subprocess.DEVNULL,
                              stderr=subprocess.DEVNULL, creationflags=0x08000000 | 0x40, env=dict(os.environ))
        try:
            oncelik(psutil.Process(pr.pid))
        except Exception:
            pass
        try:
            pr.wait(timeout=kalan)
        except subprocess.TimeoutExpired:
            pr.kill()
            return False
    return True


# ---- durum ----
def birimler():
    """(yol, mod, gun) listesi."""
    b = []
    if os.path.isdir(DESK):
        for ad in sorted(os.listdir(DESK)):
            if os.path.isdir(os.path.join(DESK, ad)):
                b.append((os.path.join(DESK, ad), "soguk", 30))
    kar = os.path.join(KOK, ".kos", "karantina")
    if os.path.isdir(kar):
        b.append((kar, "soguk", 30))
    rap = os.path.join(KOK, "rapor")
    if os.path.isdir(rap):
        for ad in sorted(os.listdir(rap)):
            if os.path.isdir(os.path.join(rap, ad)):
                b.append((os.path.join(rap, ad), "soguk", 30))
    kos = os.path.join(KOK, ".kos")
    if os.path.isdir(kos):
        for ad in sorted(os.listdir(kos)):
            if ad.startswith("2026-") and os.path.isdir(os.path.join(kos, ad)):
                b.append((os.path.join(kos, ad), "soguk", 30))
    ust = os.path.dirname(KOK)
    for ad in sorted(os.listdir(ust)):
        if ad.startswith(".tmp-") and os.path.isdir(os.path.join(ust, ad)):
            b.append((os.path.join(ust, ad), "soguk", 30))
    for k in (os.path.join(os.environ.get("APPDATA", ""), "npm", "node_modules"),
              os.path.join(os.environ.get("APPDATA", ""), "uv", "tools"),
              os.path.join(KOK, ".kos"), os.path.join(KOK, "araclar"),
              os.path.join(HOME, "Desktop", "Claude ile yapılanlar"),
              os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs", "Python", "Python312", "Lib", "site-packages")):
        if os.path.isdir(k):
            b.append((k, "soguk", 3))
    cp = os.path.join(HOME, ".claude", "projects")
    if os.path.isdir(cp):
        b.append((cp, "eski", 15))
    return b


def yukle():
    try:
        with open(STATE, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {"birimler": {}, "tur_bitti": 0}


def kaydet(s):
    t = STATE + ".tmp"
    with open(t, "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False)
    os.replace(t, STATE)


def senkron(s):
    for yol, mod, gun in birimler():
        s["birimler"].setdefault(yol, {"mod": mod, "gun": gun, "faz": "once", "idx": 0, "once": 0, "sonra": 0,
                                       "mtime": 0, "durum": "bekliyor"})


def dilim(s, yol, b):
    """Bir birimde en fazla SLICE_S sn calis. True = birim bu dilimde ilerledi/bitti."""
    bitis = time.time() + SLICE_S
    if not os.path.isdir(yol):
        b["durum"] = "yok"
        b["faz"] = "bitti"
        return True
    simdi = time.time()
    i = 0
    sk = [0, 0, False]  # once, sonra, sikistirma denendi

    def yaz():
        if sk[2]:
            log("SIKISTIRDI %s once=%d sonra=%d" % (yol, sk[0] // 2**20, sk[1] // 2**20))

    for d in dizinler(yol):
        if i < b["idx"]:
            i += 1
            continue
        if time.time() > bitis or kapi():
            kaydet(s)
            yaz()
            return True
        liste = [(p, z, m) for p, z, m in dosyalar(d)]
        if b["faz"] in ("once", "sonra"):
            toplam = sum(disk_boyut(p) for p, z, m in liste if uygun(p, z, m, b, simdi))
            b["once" if b["faz"] == "once" else "sonra"] += toplam
            if b["faz"] == "once":
                b["mtime"] = max([b["mtime"]] + [m for p, z, m in liste])
        else:
            hedef = [p for p, z, m in liste if uygun(p, z, m, b, simdi)]
            on = sum(disk_boyut(p) for p in hedef) if hedef else 0
            bitti = compact(hedef, d, bitis) if hedef else True
            if hedef:
                sk[0] += on
                sk[1] += sum(disk_boyut(p) for p in hedef)
                sk[2] = True
            if not bitti:
                kaydet(s)
                yaz()
                return True  # dizin yarim kaldi; idx ilerlemez, yeniden denenir (sikisik atlanir)
        i += 1
        b["idx"] = i
    # faz bitti
    yaz()
    b["idx"] = 0
    if b["faz"] == "once":
        if b["mod"] == "soguk" and simdi - b["mtime"] < b["gun"] * GUN:
            b["durum"] = "sicak-atlandi"
            b["faz"] = "bitti"
        else:
            b["faz"] = "sikistir"
    elif b["faz"] == "sikistir":
        b["faz"] = "sonra"
    else:
        b["faz"] = "bitti"
        b["durum"] = "tamam"
        log("BITTI %s once=%.2fGB sonra=%.2fGB kazanc=%.2fGB" % (yol, b["once"] / 2**30, b["sonra"] / 2**30,
                                                               (b["once"] - b["sonra"]) / 2**30))
    kaydet(s)
    return True


def tek_kopya():
    try:
        with open(PIDF) as f:
            eski = int(f.read().strip())
        if eski != os.getpid() and psutil.pid_exists(eski) and "disk_arka" in " ".join(psutil.Process(eski).cmdline()):
            return False
    except (OSError, ValueError, psutil.Error):
        pass
    with open(PIDF, "w") as f:
        f.write(str(os.getpid()))
    return True


def main():
    os.makedirs(RAPOR, exist_ok=True)
    if not tek_kopya():
        return
    me = psutil.Process()
    oncelik(me)
    log("BASLADI pid=%d" % me.pid)
    s = yukle()
    kaydet(s)  # 1011k: baslangicta state.json garanti
    son_bekle = ["", 0.0]
    while True:
        try:
            neden = kapi()
            if neden:
                ram = psutil.virtual_memory().percent
                if neden.startswith("RAM"):
                    sebep = "ram %%%d>esik%s (%s)" % (ram, neden[4:], "bosta" if bostalik_dk() >= BOS_ESIK_DK else "kullanici aktif")
                elif neden == "oyun/tam ekran":
                    sebep = "oyun on planda/tam ekran"
                else:
                    sebep = neden
                if neden != son_bekle[0] or time.time() - son_bekle[1] >= 600:  # ayni sebep 10 dk'da bir
                    son_bekle[0], son_bekle[1] = neden, time.time()
                    log("[%s] BEKLE sebep=<%s | oyun modu=%s | %s | bos=%d>" % (time.strftime("%H:%M"), sebep, "var" if os.path.exists(BAYRAK) else "yok", neden, bostalik_dk()))
                time.sleep(UYKU_KAPI)
                continue
            senkron(s)
            bekleyen = [(y, b) for y, b in s["birimler"].items() if b["faz"] != "bitti"]
            if not bekleyen:
                if time.time() - s.get("tur_bitti", 0) > 6 * 3600:
                    s["tur_bitti"] = time.time()
                    for b in s["birimler"].values():  # yeni tur: tamamlananlari yeniden tara
                        if b["durum"] in ("tamam", "yok"):
                            b.update(faz="once", idx=0, once=0, sonra=0, mtime=0, durum="bekliyor")
                    kaydet(s)
                time.sleep(1800)
                continue
            yol, b = bekleyen[0]
            dilim(s, yol, b)
            kaydet(s)  # 1011k: her dilim sonu
            if me.memory_info().rss > 150 * 2**20:
                log("RAM uyari rss=%dMB" % (me.memory_info().rss // 2**20))
            time.sleep(5)
        except Exception as e:
            log("HATA", repr(e))
            time.sleep(60)


if __name__ == "__main__":
    main()
