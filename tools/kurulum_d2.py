"""D2-KUR-1: kurulum-coz.tsv -> kapılar (ADAY eşleşme, güvenlik) -> kurulum -> kurulum-d2-sonuc.tsv (kaldığı yerden sürer).
Kullanım: python tools/kurulum_d2.py --faz tohum|kur|model|ikinci|kapsam [--coz tsv] [--n N] [--sinif SKILL,CLI,PAKET,MODEL] [--is 6]"""
import csv, io, json, os, re, shutil, subprocess, sys, tempfile, threading, time, urllib.error, urllib.request, urllib.parse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from difflib import SequenceMatcher
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import kurulum_gh_uygula as G

R = Path(__file__).resolve().parents[1]
KOK = R / "docs/video-tarama"
SONUC, ONAY = KOK / "kurulum-d2-sonuc.tsv", R / "dist/paket-4/model-onay.tsv"
ADAYTSV = R / "dist/paket-4/aday.tsv"
KLON = Path(r"C:\Users\pc\Desktop\Claude ile yapılanlar\araclar\ana-liste")
NPMDIR = KLON.parent / "ana-liste-npm"
NPMT2 = KLON.parent / "ana-liste-npm-t2"  # TUR2: kalem başına ayrı --prefix (ortak klasörde EBUSY rename çakışması)
VENV = Path.home() / ".venvs/ana-liste"
BIN = Path.home() / ".local/bin"
NW = 0x08000000
KILIT, KURKILIT, NPMKILIT, SKILLKILIT = threading.Lock(), threading.Lock(), threading.Lock(), threading.Lock()  # KURKILIT: uv/skill/release; NPMKILIT: tüm npm kurulumları
TKALEM = 180  # kalem başı kurulum zaman aşımı (sn)
DISK_ALT = 32 * 2**30
RAM_TAVAN = 88  # yeni isci/Claude cagrisi RAM < %88 iken (1011 C0; B0'da 85, bosta %74-80)
RAM_KALEM = 90  # RAM >= %90 iken yeni kalem alinmaz (30 sn bekle)
IPTAL, SON = set(), {}
BATCH = 10
AGIR_SER = threading.Semaphore(1)


class HafifSerit:
    """hafif serit: RAM < %72 iken 5, < %85 iken 3 es zamanli kalem"""
    def __init__(s): s.c = threading.Condition(); s.n = 0
    def lim(s):
        try: return 5 if ram_yuzde() < 72 else 3
        except Exception: return 3
    def __enter__(s):
        with s.c:
            while s.n >= s.lim(): s.c.wait(5)
            s.n += 1
    def __exit__(s, *a):
        with s.c: s.n -= 1; s.c.notify_all()


HAFIF_SER = HafifSerit()
META = {}
TOPLU = {}  # % — üstünde yeni işçi açılmaz
MODEL_TAVAN = 15 * 2**30  # bu koşuda HF'ten indirilecek toplam üst sınır
SUPHE = re.compile(r"iex\s*\(|-enc(odedcommand)?\b|FromBase64String|base64\s+(-d|--decode)|atob\(|\.ssh[\\/]|credentials|keychain|process\.env\[?.*(TOKEN|KEY|SECRET)", re.I)
SAYAC = {"model_bayt": 0}
# 1011k: curl|sh deseni tek başına RED değil; betik URL'si resmi alan ya da kalemin kendi reposundan değilse RED
BORU = re.compile(r"(?:curl|wget)\b[^|\n]*\|\s*(?:ba)?sh\b", re.I)
RESMI_ALAN = {"bun.sh", "astral.sh", "junie.jetbrains.com", "gh.io", "code-server.dev", "getvoicemode.com", "getconcord.ai", "www.mcp-for-blender.com"}


def boru_suphe(metin, repo=None):
    for m in BORU.finditer(metin):
        u = re.search(r"https?://([^/\s'\"|]+)(/[^\s'\"|]*)?", m.group(0))
        if not u:
            return m.group(0)[:50]
        host, yol = u.group(1).lower(), (u.group(2) or "").strip("/").split("/")
        if host in RESMI_ALAN:
            continue
        if host == "raw.githubusercontent.com" and repo and len(yol) >= 2 and "/".join(yol[:2]).lower() == repo.lower():
            continue
        return m.group(0)[:50]
    return None
TUR2 = "--tur2" in sys.argv  # HATA kalemlerini (büyük repo, zaman aşımı, derleme, komut adı) bir kez daha dener
if TUR2: TKALEM = 600
KAPI = "--sadece-kapi" in sys.argv  # kapılar (eşleşme+güvenlik) koşar, kurulum yapmaz: KAPI-GECTI
_KA = sys.argv[sys.argv.index("--kalem") + 1] if "--kalem" in sys.argv else ""
KALEM = set(open(_KA[1:], encoding="utf-8").read().split("|")) if _KA.startswith("@") else set(_KA.split("|")) if _KA else set()  # E1: @dosya = uzun kalem listesi  # yalnız bu kalemler (| ile ayrık)
BILINEN = {"--faz", "--n", "--sinif", "--is", "--sadece-kapi", "--kalem", "--tur2", "--coz", "--aday", "--zorla"}
ADAY_DA = "--aday" in sys.argv  # --coz ile birlikte: ADAY satırları da alınır (aday_kapisi LLM eşleşme kapısından geçer)


HAFIF_SURE, AGIR_SURE, SURE_PAY = 300, 960, 30  # 1011c: dis kalem siniri hafif/agir (sn); ic komutlar (clone/pip/npm) dis sinirdan en az SURE_PAY sn kisa
DL = threading.local()  # kalem isci evresi: .k (kalem), .son (mutlak bitis zamani)
PROCS, PROCKILIT, LAST_VENV = defaultdict(set), threading.Lock(), threading.local()


def agac_oldur(pid):
    """alt surec agacini oldur (Windows: taskkill /T /F); subprocess timeout'u yalniz dogrudan cocugu oldurur."""
    try: subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True, stdin=subprocess.DEVNULL, creationflags=NW, timeout=30)
    except Exception: pass


def kalem_surec_oldur(k):
    with PROCKILIT: pids = list(PROCS.get(k, ()))
    for p in pids: agac_oldur(p)
    return len(pids)


def run(a, t=300, cwd=None, env=None):
    son = getattr(DL, "son", None)
    if son is not None:  # ic sinir her zaman dis kalem sinirindan SURE_PAY sn kisa
        t = min(t, son - time.time() - SURE_PAY)
        if t < 1: return -1, "TimeoutExpired: kalem dis siniri yaklasti, komut baslatilmadi"
    k = getattr(DL, "k", None)
    p = None
    try:
        p = subprocess.Popen(a, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="ignore", cwd=cwd,
                             stdin=subprocess.DEVNULL, creationflags=NW, env=env)
        if k:
            with PROCKILIT: PROCS[k].add(p.pid)
        try:
            o, e = p.communicate(timeout=t)
        except subprocess.TimeoutExpired:
            agac_oldur(p.pid)
            try: p.communicate(timeout=10)
            except Exception: pass
            return -1, f"TimeoutExpired: komut {t:.0f} sn asti, surec agaci oldurulde"
        return p.returncode, ((o or "") + (e or "")).strip()
    except Exception as e:
        if p is not None: agac_oldur(p.pid)
        return -1, f"{type(e).__name__}: {e}"[:300]
    finally:
        if k and p is not None:
            with PROCKILIT: PROCS[k].discard(p.pid)


def oku(p):
    return list(csv.DictReader(open(p, encoding="utf-8"), delimiter="\t")) if Path(p).exists() else []


def yaz(k, sinif, kaynak, durum, yol="", not_="", kanit=""):
    if k in IPTAL and durum != "SONRA": return  # sure siniri asilan kalemin gec gelen sonucu yazilmaz
    if durum == "KURULDU-DOGRULANMADI": durum = "KURULDU-TEST-KALDI"
    SON[k] = (sinif, kaynak, durum, yol, not_)
    print(f"[{time.strftime('%H:%M')}] kalem={k} sonuc={durum}", flush=True)  # 1011kb: kalem sonu satiri, stdout log'una flush
    if durum == "HATA": SIG[imza(not_)] += 1
    with KILIT:
        with open(R / "kurulum-ilerleme-1011.log", "ab") as lf:  # D1 1011: kalem basina tek satir, UTF-8
            lf.write((time.strftime("%H:%M:%S") + "\t" + k + "\t" + durum + "\n").encode("utf-8"))
        yeni = not SONUC.exists()
        with open(SONUC, "a", encoding="utf-8", newline="") as f:
            w = csv.writer(f, delimiter="\t")
            if yeni:
                w.writerow(["kalem", "sinif", "kaynak", "durum", "yol", "not", "kanit"])
            w.writerow([k, sinif, kaynak, durum, yol, re.sub(r"\s+", " ", not_)[:200], re.sub(r"\s+", " ", kanit or not_)[:300]])


def kok(o):
    """kurulum çıktısından kök neden satırları (tahmin yok: log satırının kendisi)."""
    ls = [l.strip() for l in o.splitlines() if re.search(r"error|failed|because|no solution|not found|cannot|unable", l, re.I)]
    return " | ".join(ls[:2])[:180] if ls else o[-150:]


def bitenler():
    son = {}
    for r in oku(SONUC): son[r["kalem"]] = r["durum"]  # son satır karar verir
    return {k for k, d in son.items() if d != "KAPI-GECTI"}


KAPIGECTI = {r["kalem"] for r in oku(SONUC) if r["durum"] == "KAPI-GECTI"}  # başlangıç anındaki kapı-geçenler


# ---- E1 1011: kaynak tekillestirme + hata imzasi sigortasi ----
BASARILI = ("KURULDU", "ZATEN", "KURULDU-KAYNAK", "KURULDU-SARMALAYICI")
SIGCOZ = re.compile(r"EBUSY|çok büyük|ERR_MODULE_NOT_FOUND|SKILL\.md bulunamad|seyrek: ağaçta SKILL\.md yok|node_modules'ta paket yok")  # bu E1'de kökten çözülen sınıflar: sigortaya takılmaz
SINIF_TSV = R / "rapor/hata-sinif-1011.tsv"


def imza(n):
    n = re.sub(r"[A-Za-z]:\[^ |]+", "<yol>", n or ""); n = re.sub(r"\d+", "N", n)
    return re.sub(r"\s+", " ", n).strip()[:70]


_H = {}
for _r in oku(SONUC): _H[_r["kalem"]] = _r
_KAPI_SONRASI = re.compile(r"LLM|OmniRoute|kapı|kapi|erişilemedi|arşivlenmiş", re.I)
KAPIGECTI |= {_k for _k, _r in _H.items() if _r["durum"] == "HATA" and _r["kaynak"][:3] == "gh:" and not _KAPI_SONRASI.search(_r["not"])}  # E1: kapıdan geçip kurulumda HATA alan kalem yeniden kapıya sokulmaz
_INC = {_r["kalem"] for _r in oku(R / "rapor/guvenlik-inceleme-1011.tsv") if _r.get("karar") == "KURULABILIR" and _r.get("lisans_kapisi", "HAYIR") == "HAYIR"}
_B0 = {_r["kalem"] for _i in (1, 2, 3) for _r in oku(R / f"tmp/b0_esles_{_i}.tsv") if _r.get("karar") == "AYNI"}
ONAYLI = _INC & _B0  # E1(d): bağımsız incelemede KURULABILIR + eşleşme AYNI çıkanlar betik tarayıcısında yeniden reddedilmez
KAYNAK_ILK = {}  # (sinif, kaynak) -> (kalem, durum, yol): geçmişte başarılı
for _k, _r in _H.items():
    if _r["durum"] in BASARILI and _r["kaynak"]: KAYNAK_ILK.setdefault((_r["sinif"], _r["kaynak"]), (_k, _r["durum"], _r["yol"]))
SIG = Counter(imza(_r["not"]) for _r in _H.values() if _r["durum"] == "HATA")
KAYNAK_KILIT, KAYNAK_RUN, ATLANAN, SINIF_YAZILDI = defaultdict(threading.Lock), {}, {"n": 0}, set()


def sinif_yaz(s, k):
    with KILIT:
        if s in SINIF_YAZILDI: return
        SINIF_YAZILDI.add(s)
        yeni = not SINIF_TSV.exists()
        with open(SINIF_TSV, "a", encoding="utf-8", newline="") as f:
            w = csv.writer(f, delimiter="	")
            if yeni: w.writerow(["imza", "sayi", "ilk_kalem"])
            w.writerow([s, SIG[s], k])


YEDEK_TAVAN = {"n": 0, "max": 40}  # OmniRoute dışı (yedek zincir) çağrılar için sayısal tavan: en fazla 40


def llm_zincir():
    """OMNIROUTE_KEY varsa OmniRoute; yoksa doğrudan GROQ -> GEMINI -> OPENROUTER (:free model)."""
    import winreg  # arka süreçte (köprü dışı) kullanıcı env'i gelmeyebilir: HKCU\Environment'tan oku, değer yazdırılmaz
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as hk:
        for n in ("OMNIROUTE_KEY", "GROQ_API_KEY", "GEMINI_API_KEY", "OPENROUTER_API_KEY", "NVIDIA_API_KEY", "MISTRAL_API_KEY", "SAMBANOVA_API_KEY", "CLOUDFLARE_API_KEY", "CLOUDFLARE_ACCOUNT_ID", "OLLAMA_API_KEY"):
            if not os.environ.get(n):
                try: os.environ[n] = winreg.QueryValueEx(hk, n)[0]
                except OSError: pass
    e, z = os.environ.get, []
    if e("OMNIROUTE_KEY"):
        z += [("http://127.0.0.1:20128/v1/chat/completions", e("OMNIROUTE_KEY"), m, False) for m in ("ucretsiz-ozet2", "ucretsiz-groq")]
    if e("GROQ_API_KEY"):
        z.append(("https://api.groq.com/openai/v1/chat/completions", e("GROQ_API_KEY"), "llama-3.3-70b-versatile", True))
    if e("GEMINI_API_KEY"):
        z.append(("https://generativelanguage.googleapis.com/v1beta/openai/chat/completions", e("GEMINI_API_KEY"), "gemini-2.0-flash", True))
    if e("OPENROUTER_API_KEY"):
        z += [("https://openrouter.ai/api/v1/chat/completions", e("OPENROUTER_API_KEY"), m, True) for m in ("google/gemma-4-31b-it:free", "google/gemma-4-26b-a4b-it:free")]
    if e("NVIDIA_API_KEY"):  # 0811: ucretsiz yedekler (OmniRoute/Groq kotasi bitince denetim HATA'ya dusuyordu)
        z.append(("https://integrate.api.nvidia.com/v1/chat/completions", e("NVIDIA_API_KEY"), "meta/llama-3.3-70b-instruct", True))
    if e("MISTRAL_API_KEY"):
        z.append(("https://api.mistral.ai/v1/chat/completions", e("MISTRAL_API_KEY"), "mistral-small-latest", True))
    if e("SAMBANOVA_API_KEY"):
        z.append(("https://api.sambanova.ai/v1/chat/completions", e("SAMBANOVA_API_KEY"), "Meta-Llama-3.3-70B-Instruct", True))
    if e("CLOUDFLARE_API_KEY") and e("CLOUDFLARE_ACCOUNT_ID"):
        z.append((f"https://api.cloudflare.com/client/v4/accounts/{e('CLOUDFLARE_ACCOUNT_ID')}/ai/v1/chat/completions", e("CLOUDFLARE_API_KEY"), "@cf/meta/llama-3.3-70b-instruct-fp8-fast", True))
    if e("OLLAMA_API_KEY"):
        z.append(("https://ollama.com/v1/chat/completions", e("OLLAMA_API_KEY"), "gpt-oss:120b", True))
    return z


CLAUDE_ONCE = True  # 0811 Omer: kurulum/insta-video isleri bitene kadar eslesme kapisi Claude Haiku (supheliler Sonnet), ucretsizler yalniz yedek
CLAUDE_EXE = str(Path.home() / ".local/bin/claude.exe")


def llm_claude(istem, model="haiku"):
    a = [CLAUDE_EXE, "-p", "--model", model, "--max-turns", "1", "--output-format", "text", "--disable-slash-commands",
         "--strict-mcp-config", "--mcp-config", str(R / "tmp/bos-mcp.json"), "--setting-sources=", "--no-session-persistence"]  # 0811 20:50: kullanici ayarlari/hook/plugin yuklenince claude -p 60+ sn takiliyordu; ayarsiz 3.8 sn
    if model != "haiku":
        a[4:4] = ["--effort", "medium"]
    for _ in range(45):  # her cagri ~0.5-1 GB'lik claude.exe acar: RAM %94 ustundeyse en fazla 15 dk bekle (swap 44 GB, commit tukenmiyor)
        try:
            if ram_yuzde() < RAM_TAVAN: break
        except Exception:
            break
        time.sleep(20)
    try:
        r = subprocess.run(a, input=istem, capture_output=True, text=True, encoding="utf-8", errors="ignore", timeout=180, creationflags=NW, cwd=str(R / "tmp"))
        y = (r.stdout or "").strip()
        return y if r.returncode == 0 and y else None
    except Exception:
        return None


def llm(istem):
    if CLAUDE_ONCE:
        y = llm_claude(istem, "sonnet")  # 0911 07:58: Haiku kapisi fork/alakasiz repo geciriyordu (rand-tech/anthropic-knowledge-work-plugins, n2ns/antigravity-panel) -> Sonnet
        if y:
            return y
    for url, key, model, yedek in llm_zincir():
        if yedek and YEDEK_TAVAN["n"] >= YEDEK_TAVAN["max"]:
            continue
        try:
            if yedek: YEDEK_TAVAN["n"] += 1
            req = urllib.request.Request(url, method="POST",
                data=json.dumps({"model": model, "max_tokens": 700, "temperature": 0, "messages": [{"role": "user", "content": istem}]}).encode(),
                headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json", "User-Agent": "Mozilla/5.0"})
            y = json.loads(urllib.request.urlopen(req, timeout=90).read())["choices"][0]["message"]["content"] or ""
            if y.strip():
                return y
        except urllib.error.HTTPError as e:
            if e.code == 429 and yedek and YEDEK_TAVAN["n"] < YEDEK_TAVAN["max"]:  # :free model geçici kota: bir kez bekle, aynı modeli yeniden dene
                time.sleep(30)
                try:
                    YEDEK_TAVAN["n"] += 1
                    y = json.loads(urllib.request.urlopen(req, timeout=90).read())["choices"][0]["message"]["content"] or ""
                    if y.strip():
                        return y
                except Exception:
                    pass
            continue
        except Exception:
            continue
    return None


def disk_ok():
    return shutil.disk_usage("C:/").free > DISK_ALT


def ram_yuzde():
    import ctypes

    class MS(ctypes.Structure):
        _fields_ = [("l", ctypes.c_ulong), ("yuzde", ctypes.c_ulong)] + [(f"x{i}", ctypes.c_ulonglong) for i in range(7)]
    m = MS(); m.l = ctypes.sizeof(MS)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.yuzde


def ram_grup_yaz():
    """RAM %85 ustu 5 dk gecince: en cok RAM tutan 5 surec grubu (ad bazli) rapora yazilir, devam edilir."""
    try:
        import psutil
        g = {}
        for q in psutil.process_iter(["name", "memory_info"]):
            try: g[q.info["name"]] = g.get(q.info["name"], 0) + q.info["memory_info"].rss
            except Exception: pass
        top = sorted(g.items(), key=lambda x: -x[1])[:3]
        with open(R / "rapor/ram-grup-1011.txt", "a", encoding="utf-8") as f:
            f.write(time.strftime("%H:%M:%S") + f" RAM %{ram_yuzde()}: " + "; ".join(f"{n} {b // 2**20} MB" for n, b in top) + "\n")
    except Exception:
        pass


def ram_bekle():
    """True: kalem alinabilir. False: RAM %90+ 3 dk gecti -> RAM-BEKLEDI loglanir, cagiran siradaki kalemi dener."""
    t0 = time.time()
    while ram_yuzde() >= RAM_KALEM:
        if time.time() - t0 > 180:
            ram_grup_yaz(); return False
        time.sleep(30)
    t0 = time.time()
    while ram_yuzde() >= RAM_TAVAN:
        if time.time() - t0 > 300:
            ram_grup_yaz(); break  # en fazla 5 dk bekle, sonra grup listesi + devam
        time.sleep(10)
    return True


def dur_mu():
    """Disk C: < 32 GB ise True: yeni iş başlatılmaz, kalemler tsv'ye yazılmaz (sonraki koşu devam eder)."""
    return not disk_ok()


# ---------- GitHub / güvenlik ----------
def gh_meta(repo):
    if repo in META: return META[repo]
    META[repo] = _gh_meta(repo)
    return META[repo]


def _gh_meta(repo):
    c, o = run(["gh", "api", f"repos/{repo}", "--jq", "[.archived,.disabled,.size,.description]|@json"], 60)
    if c:
        return None
    try:
        return json.loads(o)
    except ValueError:
        return None


def uzak_bos(repo):
    c, o = run(["git", "ls-remote", "--heads", f"https://github.com/{repo}.git"], 60)
    return c == 0 and not o.strip()


def seyrek_ac(d):
    """Blobsuz klonda yalnız SKILL.md içeren dizinleri çalışma ağacına açar (büyük repo / Windows'ta geçersiz dosya adı)."""
    c, o = run(["git", "-c", "core.quotepath=false", "-C", str(d), "ls-tree", "-r", "--name-only", "HEAD"], 300)
    if c:
        return False, o[-120:]
    dizin = sorted({p.rsplit("/", 1)[0] for p in o.splitlines() if p.endswith("/SKILL.md")})
    kok_md = any(p == "SKILL.md" for p in o.splitlines())
    pat = (["/SKILL.md"] if kok_md else []) + ["/" + x + "/" for x in dizin]
    if not pat:
        return False, "ağaçta SKILL.md yok"
    run(["git", "-C", str(d), "sparse-checkout", "init", "--no-cone"], 60)
    (Path(d) / ".git/info").mkdir(exist_ok=True)
    (Path(d) / ".git/info/sparse-checkout").write_text(chr(10).join(pat) + chr(10), encoding="utf-8")
    c, o = run(["git", "-C", str(d), "read-tree", "-mu", "HEAD"], 600)
    return (c == 0), o[-120:]


def klonla(repo, seyrek=False):
    d = KLON / repo.replace("/", "__")
    if d.exists() and any(d.iterdir()):
        if not (d / ".git").exists():
            return d, ""
        c, _ = run(["git", "-C", str(d), "rev-parse", "--verify", "-q", "HEAD"], 30)
        if c == 0:  # önceki yarım checkout (longpaths) varsa çalışma ağacını HEAD'e geri getir
            run(["git", "config", "--global", "core.longpaths", "true"], 30)
            if seyrek:
                seyrek_ac(d)
            else:
                run(["git", "-C", str(d), "restore", "--source=HEAD", ":/"], 300)
            return d, ""
        if uzak_bos(repo):  # HEAD yok + uzak boş: çözümsüz
            return None, "repo boş (git ls-remote çıktısı boş): kaynakta commit yok"
        arsiv = d.parent / "_arsiv"; arsiv.mkdir(exist_ok=True)  # HEAD yok = yarım klon: _arsiv'e taşı (silinmez), yeniden klonla
        shutil.move(str(d), str(arsiv / f"{d.name}-{int(time.time())}"))
    if not disk_ok():
        return None, "DISK-ALT-SINIR"
    run(["git", "config", "--global", "core.longpaths", "true"], 30)  # Windows uzun yol: checkout hatası önlemi
    url = f"https://github.com/{repo}.git"
    if seyrek:
        c, o = run(["git", "clone", "--depth", "1", "--single-branch", "--filter=blob:none", "--no-checkout", "-q", url, str(d)], 900)
        if c:
            return None, o[-150:]
        ok, n = seyrek_ac(d)
        return (d, "") if ok else (None, "seyrek: " + n)
    c, o = run(["git", "clone", "--depth", "1", "--single-branch", "--filter=blob:none", "-q", url, str(d)], 900 if TUR2 else 240)
    return (d, "") if c == 0 else (None, o[-150:])


def betik_tara(metin, repo=None):
    """yaşam-döngüsü betik içeriği: regex + gitleaks (+ semgrep p/secrets); şüphe -> neden döner."""
    if SUPHE.search(metin):
        return "şüpheli desen: " + SUPHE.search(metin).group(0)[:50]
    bs = boru_suphe(metin, repo)
    if bs:
        return "şüpheli desen: " + bs
    with tempfile.TemporaryDirectory() as t:
        (Path(t) / "betik.txt").write_text(metin, encoding="utf-8")
        c, o = run(["gitleaks", "detect", "--no-git", "-s", t, "--redact", "--no-banner", "-l", "error"], 60)
        if c == 1:
            return "gitleaks: sır bulundu"
        c2, o2 = run(["semgrep", "--config", "p/secrets", "--quiet", "--error", t], 120)
        if c2 == 1:
            return "semgrep p/secrets bulgusu"
    return ""


def repo_betikleri(d):
    m = ""
    pj = d / "package.json"
    if pj.exists():
        try:
            sc = json.loads(pj.read_text(encoding="utf-8", errors="ignore")).get("scripts", {})
            for k in ("preinstall", "install", "postinstall", "prepare"):
                if k in sc:
                    m += sc[k] + "\n"
                    for f in re.findall(r"node\s+([\w./\\-]+\.m?c?js)", sc[k]):
                        p = d / f
                        if p.exists() and p.stat().st_size < 200000:
                            m += p.read_text(encoding="utf-8", errors="ignore") + "\n"
        except Exception:
            pass
    for f in ("setup.py", "install.sh", "install.ps1"):
        p = d / f
        if p.exists() and p.stat().st_size < 200000:
            m += p.read_text(encoding="utf-8", errors="ignore")[:60000] + "\n"
    return m


OZ = {r["kalem"]: r for r in oku(KOK / "ana-liste-ozellik.tsv")}
V2NOT = {r["kalem"]: r.get("neden_kanit", "") for r in oku(KOK / "ana-liste-v2.tsv")}  # 0911: Sonnet'in videodan cikardigi not


def kapi_baglam(kalem, repo, aciklama, rd_uzun=3500):
    c, rd = run(["gh", "api", f"repos/{repo}/readme", "-H", "Accept: application/vnd.github.raw"], 60)
    rd = "\n".join(rd.splitlines()[:40])[:rd_uzun] if c == 0 else "(README yok)"
    c2, mf = run(["gh", "api", f"repos/{repo}/contents", "--jq", "[.[].name][:40]|join(\", \")"], 60)
    rd += "\nKÖK DOSYALAR: " + (mf[:400] if c2 == 0 else "(alınamadı)")
    c3, fk = run(["gh", "api", f"repos/{repo}", "--jq", "[.fork, (.parent.full_name // \"\"), .stargazers_count, .owner.login] | @json"], 60)
    fk = fk[:200] if c3 == 0 else "-"
    oz = (V2NOT.get(kalem, "") + " | " + OZ.get(kalem, {}).get("ozellik", ""))[:300]
    return f"KALEM: {kalem}\nVİDEO NOTU: {oz}\nREPO: {repo}\nMETA [fork, ana_repo, yildiz, sahip]: {fk}\nAÇIKLAMA: {aciklama}\nREADME:\n{rd}"


def toplu_kapi(todo):
    adaylar = []
    for r in todo:
        tur, _, ad = r["kaynak"].partition(":")
        if tur == "gh" and r["kalem"] not in KAPIGECTI and r["kalem"] not in TOPLU:
            adaylar.append((r["kalem"], ad))
    for i in range(0, len(adaylar), BATCH):
        grup = adaylar[i:i + BATCH]
        bloklar = []
        for j, (k, ad) in enumerate(grup):
            meta = gh_meta(ad)
            if meta is None or meta[0] or meta[1]:
                continue
            bloklar.append((f"K{j}", k, ad, kapi_baglam(k, ad, meta[3] or "", 1500)))
        if not bloklar:
            continue
        istem = ("Her blok bir GitHub reposunu ve KALEM adli araci/skill'i verir. Repo, KALEM'in kendisi mi ya da onu iceren resmi paket/koleksiyon mu? "
                 "HAYIR: adi yalniz benzeyen alakasiz proje; resmi olmayan kopya/fork; aracin kendisi degil onu kullanan ucuncu taraf eklenti. "
                 "Cevap: her blok icin tam bir satir, bicim `<blok kimligi>|EVET veya HAYIR|tek cumle neden`. Baska metin yazma.\n\n"
                 + "\n\n".join(f"### {b[0]}\n{b[3]}" for b in bloklar))
        y = llm(istem) or ""
        for satir in y.splitlines():
            p = satir.strip().strip("`").split("|", 2)
            if len(p) == 3 and p[1].strip().upper() in ("EVET", "HAYIR"):
                for b in bloklar:
                    if b[0] == p[0].strip().lstrip("#").strip():
                        TOPLU[b[1]] = (p[1].strip().upper() == "EVET", p[2].strip()[:120])


def aday_kapisi(kalem, repo, aciklama):
    if kalem in TOPLU:
        return TOPLU[kalem]
    c, rd = run(["gh", "api", f"repos/{repo}/readme", "-H", "Accept: application/vnd.github.raw"], 60)
    rd = "\n".join(rd.splitlines()[:40])[:3500] if c == 0 else "(README yok)"
    c2, mf = run(["gh", "api", f"repos/{repo}/contents", "--jq", "[.[].name][:40]|join(\", \")"], 60)  # büyük repolarda tam ağaç değil: kök dosya adları (manifest özeti)
    rd += "\nKÖK DOSYALAR: " + (mf[:400] if c2 == 0 else "(alınamadı)")
    c3, fk = run(["gh", "api", f"repos/{repo}", "--jq", "[.fork, (.parent.full_name // \"\"), .stargazers_count, .owner.login] | @json"], 60)
    fk = fk[:200] if c3 == 0 else "-"
    oz = (V2NOT.get(kalem, "") + " | " + OZ.get(kalem, {}).get("ozellik", ""))[:500]
    y = llm(f"[{kalem}|{repo}] Aşağıdaki GitHub reposu, '{kalem}' adlı aracın/skill'in kendisi mi, ya da onu içeren resmi paket/koleksiyon mu (ör. 'Remotion skills' -> remotion-dev/skills EVET)? "
            "HAYIR: adı yalnız benzeyen alakasız proje; resmi olmayan kopya/fork (FORK true ise ya da aracın sahibi olmayan birinin aynı adla yüklemesi, ör. 'Claude Desktop App' -> rastgele kullanıcı reposu); aracın kendisi değil onu kullanan üçüncü taraf eklenti. Yalnız ilk kelime EVET ya da HAYIR yaz, sonra tek cümle neden.\n"
            f"KALEM: {kalem}\nVİDEO NOTU: {oz}\nREPO: {repo}\nMETA [fork, ana_repo, yildiz, sahip]: {fk}\nAÇIKLAMA: {aciklama}\nREADME:\n{rd}")
    if y is None:
        return None, "LLM-ERISILEMEDI"
    return ("EVET" in y.upper()[:12]), y[:120]


# ---------- kurulum ----------
NPMBIN = Path.home() / "AppData/Roaming/npm"
VENVK = Path.home() / ".venvs/ana-liste312"  # yedek venv'ler (3.12 / 3.13), paket başına alt dizin
ALIAS = {"ripgrep": "rg", "neovim": "nvim", "opentofu": "tofu"}  # repo adı -> exe adı
WINRE = re.compile(r"(?<![a-z])(win(dows)?[-_.]?(x86_64|amd64|x64|64)|win64|windows)|(x86_64|amd64|x64)[-_.]?(pc-)?(win|windows)(?![a-z])", re.I)  # darwin içindeki "win" eşleşmesin
ASSET_ATLA = re.compile(r"arm|aarch|sha256|sbom|checksum|\.sig$|\.asc$|\.pem$|\.sha|\.msi$|\.deb$|\.rpm$|\.json$|\.txt$|source|src", re.I)


def yol_bul(e):
    """PATH + npm + uv bin dizinlerinde tam yol (arka işçinin PATH'i npm'i içermeyebilir)."""
    return shutil.which(str(e), path=os.pathsep.join([os.environ.get("PATH", ""), str(NPMBIN), str(BIN)])) or str(e)


def dogrula(exe):
    adaylar = exe if isinstance(exe, list) else [exe]
    ek = []
    for e in adaylar:
        b = Path(str(e)).name.removesuffix(".cmd").removesuffix(".exe")
        ek += [e, b, b + ".cmd", b + ".exe", b.lower(), b.replace("_", "-"), b.replace("-", "_")]
    o = ""
    for e in dict.fromkeys(ek):
        p = yol_bul(e)
        if not Path(p).exists():
            continue  # PATH/npm/uv bin'de yok: bekleme yok
        for a in ("--version", "--help", "-h"):
            c, o = run([p, a], 25)
            if c == 0 and o:
                return True, f"{p} {a}: {o.splitlines()[0][:70]}"
    return False, f"kuruldu; komut bulunamadı/doğrulanamadı ({', '.join(map(str, adaylar))[:60]}): {o[:60]}"


def npm_kok(o):
    ls = [re.sub(r"^npm (error|ERR!)\s*", "", l.strip()) for l in o.splitlines() if re.match(r"\s*npm (error|ERR!)", l) and "complete log" not in l and "A complete" not in l]
    return " | ".join(ls[:3])[:200] if ls else o[-150:]


def exe_ara(kalem, ad):
    for n in dict.fromkeys([ALIAS.get(ad.lower(), ""), ad.lower(), kalem.lower().replace(" ", "-")]):
        p = shutil.which(n) if n else None
        if p:
            return p
    return ""


def uv_zincir(src, ad, spec=False):
    """uv tool install: python 3.12 -> 3.13 (-> pip için --no-build ön-derlenmiş wheel) -> venv + import doğrulama."""
    son = ""
    for py in ("3.12", "3.13") + (("3.14",) if TUR2 else ()):  # TUR2: requires-python >=3.14 olan paketler (kanıt: "current Python version (3.12.14) does not satisfy")
        a = ["uv", "tool", "install", "--python", py, "--force", str(src)]
        for ek in ([[]] + ([["--no-build"]] if spec else [])):
            c, o = run(a[:-1] + ek + [str(src)], TKALEM)
            if c == 0:
                exe = re.findall(r"^\s*- ([\w.-]+?)(?:\.exe)?\s*$", o, re.M) or [ad]
                ok, n = dogrula(exe)
                return ("KURULDU" if ok else "KURULDU-DOGRULANMADI"), f"uv tool py{py}{' --no-build' if ek else ''}: {n}"
            son = o
    dur, n = paket_py_kur(str(src), ad)
    if dur == "KURULDU":
        return dur, f"uv tool başarısız ({kok(son)[:80]}); venv: {n}"
    return "HATA", f"uv tool: {kok(son)[:90]} || venv: {n[:80]}"


def bin_kopyala(klasor, ad, ek=""):
    """derleme çıktısındaki .exe dosyalarını ~/.local/bin'e koyar; (durum, not) ya da None."""
    exes = [q for q in Path(klasor).glob("*.exe") if not re.search(r"build[-_]script|^deps$", q.name, re.I)]
    if not exes:
        return None
    BIN.mkdir(parents=True, exist_ok=True)
    for q in exes:
        if not (BIN / q.name).exists(): shutil.copy2(q, BIN / q.name)
    ok, n = dogrula([str(BIN / exes[0].name)])
    return ("KURULDU" if ok else "KURULDU-DOGRULANMADI"), f"{ek}: {n}"


def kaynak_derle(d, ad):
    """release yoksa kaynaktan derleme: Cargo (workspace dahil) -> Go -> CMake (VS2022). Başarısızlıkta kök neden satırı (None: yol yok)."""
    d = Path(d)
    if (d / "Cargo.toml").exists():
        with KURKILIT:
            c, o = run(["cargo", "install", "--locked", "--path", str(d)], 900)
            if c == 0:
                ok, n = dogrula([ad]); return ("KURULDU" if ok else "KURULDU-DOGRULANMADI"), "cargo install: " + n
            c2, o2 = run(["cargo", "build", "--release", "--locked"], 900, cwd=str(d))  # sanal manifest/workspace: install --path çalışmaz
            r = bin_kopyala(d / "target/release", ad, "cargo build --release") if c2 == 0 else None
        return r or ("HATA", "cargo: " + kok(o2 if c2 else o)[:150])
    if (d / "go.mod").exists():
        env = dict(os.environ, GOBIN=str(BIN)); BIN.mkdir(parents=True, exist_ok=True)
        hedef = "./cmd/..." if (d / "cmd").is_dir() else "./..."
        with KURKILIT: c, o = run(["go", "install", hedef], 900, cwd=str(d), env=env)
        if c == 0:
            exes = sorted(BIN.glob("*.exe"), key=lambda q: -q.stat().st_mtime)
            ok, n = dogrula([str(exes[0])] if exes else [ad]); return ("KURULDU" if ok else "KURULDU-DOGRULANMADI"), "go install: " + n
        return "HATA", "go: " + kok(o)[:150]
    if (d / "CMakeLists.txt").exists():
        with KURKILIT:
            c, o = run(["cmake", "-S", str(d), "-B", str(d / "build"), "-G", "Visual Studio 17 2022", "-A", "x64"], 600)
            if c == 0: c, o = run(["cmake", "--build", str(d / "build"), "--config", "Release"], 1200)
            r = bin_kopyala(d / "build/Release", ad, "cmake Release") if c == 0 else None
        return r or ("HATA", "cmake: " + kok(o)[:150])
    return None


def ad_uyumlu(kalem, repo, n=""):
    """kalem adi, kurulan repo adi ya da kurulum notundaki komut adiyla (alfanumerik, kucuk harf) alt-dizge olarak eslesir mi."""
    nz = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
    a, rp = nz(kalem), nz(repo.split("/")[-1])
    return bool(a) and (a in rp or (len(rp) >= 3 and rp in a) or a in nz(n))


def gh_cli_kur(d, repo, kalem="", buyuk=0):
    ad = repo.split("/")[1]
    var = lambda f: d is not None and (d / f).exists()
    hata_py = None
    if var("pyproject.toml"):
        with KURKILIT: r_py = uv_zincir(d, ad)
        if r_py[0] != "HATA": return r_py
        hata_py = r_py  # pyproject Python paketi değil (ör. flat-layout çoklu paket): release/derleme yolları denenir
    lib_npm = False
    if var("package.json"):
        try:
            pj = json.loads((d / "package.json").read_text(encoding="utf-8"))
            b = pj.get("bin")
            exe = list(b) if isinstance(b, dict) else ([pj.get("name", ad).split("/")[-1]] if b else [])
        except Exception:
            exe = [ad]
        if exe:
            with NPMKILIT: c, o = run(["npm.cmd", "i", "-g", str(d)], TKALEM)
            if c: return "HATA", "npm -g: " + npm_kok(o)
            ok, n = dogrula([e + ".cmd" for e in exe])
            return ("KURULDU" if ok else "KURULDU-DOGRULANMADI"), n
        lib_npm = True  # bin yok: global kurulacak komut yok (kütüphane/monorepo); release/derleme yolları denenir
    p = exe_ara(kalem, ad)
    if p:
        return "ZATEN", f"PATH'te var (where {Path(p).stem}): {p}"
    # ikili: GitHub release (Windows x64)
    c, o = run(["gh", "release", "view", "-R", repo, "--json", "assets", "--jq", ".assets[].name"], 60)
    adlar = o.splitlines() if c == 0 else []
    ass = sorted([x for x in adlar if WINRE.search(x) and not ASSET_ATLA.search(x) and x.lower().endswith((".zip", ".exe", ".tar.gz", ".tgz"))], key=lambda x: (not x.lower().endswith(".zip"), x))
    if not ass:
        dur = kaynak_derle(d, ad) if d is not None else None
        if dur: return dur
        if lib_npm:
            return "KAYNAK", "kütüphane/monorepo: package.json 'bin' yok, release yok; global kurulacak komut yok, kaynak klonda (KURULDU değil)"
        if hata_py: return hata_py
        return "KURULUM-YOLU-YOK", f"pyproject/package.json/Cargo yok; win-x64 release asset yok (asset {len(adlar)}: {', '.join(adlar[:3])[:80]})" + (f"; repo {buyuk // 1024} MB" if buyuk else "")
    with KURKILIT, tempfile.TemporaryDirectory() as t:
        c, o = run(["gh", "release", "download", "-R", repo, "-p", ass[0], "-D", t], TKALEM)
        if c: return "HATA", "release indirilemedi: " + o[-100:]
        f = next(q for q in Path(t).iterdir() if q.is_file())
        x = Path(t) / "x"; x.mkdir()
        if f.suffix == ".exe":
            shutil.copy2(f, x / f.name)
        else:
            shutil.unpack_archive(f, x)
        exes = sorted(x.rglob("*.exe"), key=lambda q: (ad.lower() not in q.stem.lower(), len(q.parts)))
        if not exes:
            return "HATA", f"release içinde exe yok: {ass[0]} içeriği: {[q.name for q in list(x.rglob('*'))[:5]]}"
        if re.search(r"setup|install", exes[0].name, re.I):  # GUI kurulum programı: çalıştırılmaz, ~/.local/bin'e konmaz
            park = Path(__file__).resolve().parents[1] / ".kos/kopru/park"; park.mkdir(parents=True, exist_ok=True)
            shutil.copy2(exes[0], park / (exes[0].name + ".kurulum"))
            return "KURULUM-YOLU-ELLE", f"GUI kurulum programı ({exes[0].name}) park/ içinde; çalıştırılmadı; {kurucu_turu(exes[0])}"
        if pe_gui(exes[0]):  # 0811: masaustu uygulamasi ~/.local/bin'e konmaz (Komi-Store dersi)
            park = Path(__file__).resolve().parents[1] / ".kos/kopru/park"; park.mkdir(parents=True, exist_ok=True)
            shutil.copy2(exes[0], park / (exes[0].name + ".gui"))
            return "UYGULAMA-ATLANDI", f"GUI exe ({exes[0].name}) masaustu uygulamasi; park/ icinde, calistirilmadi"
        BIN.mkdir(parents=True, exist_ok=True)
        hedef = BIN / exes[0].name
        if hedef.exists(): return "ZATEN", str(hedef)
        shutil.copy2(exes[0], hedef)
        ok, n = dogrula([str(hedef)])
        return ("KURULDU" if ok else "KURULDU-DOGRULANMADI"), n


def pe_gui(exe):
    try:
        with open(exe, "rb") as f:
            b = f.read(4096)
        o = int.from_bytes(b[0x3C:0x40], "little")
        return b[o:o + 4] == b"PE\0\0" and int.from_bytes(b[o + 0x5C:o + 0x5E], "little") == 2
    except Exception:
        return False


def kurucu_turu(exe):
    """Kurulum programının türü (ikili imza) + sessiz komut önerisi; çalıştırmaz. Qt IFW GUI'yi bayraksız açar."""
    try:
        with open(exe, "rb") as f:
            b = f.read(40 * 2**20)
    except OSError:
        b = b""
    if b"QInstaller" in b or b"Qt Installer Framework" in b or b"installerbase" in b:
        return f"Qt IFW: sessiz kurulum '{exe.name} install --accept-licenses --default-answer --confirm-command' (bayraksız GUI açar)"
    if b"Inno Setup" in b:
        return f"Inno Setup: sessiz kurulum '{exe.name} /VERYSILENT /SUPPRESSMSGBOXES /NORESTART'"
    if b"Nullsoft" in b or b"NSIS" in b:
        return f"NSIS: sessiz kurulum '{exe.name} /S'"
    if b"WiX" in b or b"msiexec" in b:
        return f"MSI/WiX paketleyici: '{exe.name} /quiet /norestart'"
    return "tür tanınmadı: sessiz bayrak doğrulanmadı; elle kurulur"



def import_adlari(py, dist):
    kod = ("import importlib.metadata as m,sys\n"
           "d=m.distribution(sys.argv[1])\n"
           "t=(d.read_text('top_level.txt') or '').split()\n"
           "r=[str(f).replace(chr(92),'/').split('/')[0] for f in (d.files or [])]\n"
           "r=[x[:-3] if x.endswith('.py') else x for x in r]\n"
           "print(' '.join(dict.fromkeys(t+[x for x in r if x.isidentifier() and not x.startswith('_') and x not in ('bin','Scripts','include','share')])))")
    c, o = run([py, "-c", kod, dist], 30)
    return o.split() if c == 0 and o else []


def paket_py_kur(spec, ad=""):
    """paket başına venv (3.12, ABI uyumsuzsa 3.13) + import adı = dist RECORD/top_level.txt'ten."""
    yol = Path(spec).exists()
    adi = ad or Path(spec).name
    dist = re.split(r"[=<>\[]", Path(spec).name)[0]
    if yol:
        try:
            import tomllib
            dist = tomllib.loads((Path(spec) / "pyproject.toml").read_text(encoding="utf-8"))["project"]["name"]
        except Exception:
            dist = ""
    son = ""
    for pv in ("3.12", "3.13"):
        venv = VENVK / (re.sub(r"[^\w.-]", "_", adi) + "-" + pv)
        if not venv.exists():
            c, o = run(["uv", "venv", "--python", pv, str(venv)], 120)
            if c: son = o; continue
        py = str(venv / "Scripts/python.exe")
        c, o = run(["uv", "pip", "install", "--python", py, spec] if yol else ["uv", "pip", "install", "--python", py, "--only-binary", ":all:", spec], TKALEM)
        if c:
            son = o
            if re.search(r"ABI tag|no wheel|cp3\d+", o): continue  # bu python için wheel yok: sonraki sürüm
            return "HATA", "pip: " + kok(o)
        if yol and not dist:
            m = re.search(r"^ \+ ([\w.-]+)==\S+ \(from file", o, re.M)
            dist = m.group(1) if m else ""
        cand = (import_adlari(py, dist) if dist else []) + [re.sub(r"\W", "_", adi).lower()]
        for im in dict.fromkeys(cand[:8]):
            c, o2 = run([py, "-c", f"import {im}"], 90)
            if c == 0:
                LAST_VENV.v = str(venv)  # import dogrulamasi kalemin kendi venv'inde; yol tsv'ye yazilir
                return "KURULDU", f"venv py{pv}: import {im} ok ({venv})"
        return "HATA", f"import başarısız (dist={dist}; denenen {cand[:4]}): {o2[-60:]}"
    return "HATA", "pip: " + kok(son)


def npm_pre(k):
    return NPMT2 / re.sub(r"[^\w.-]+", "-", k)[:50]  # E1 1011: ortak prefix EBUSY (91 kalem) -> her zaman kalem başına ayrı --prefix


def npm_dogrula(ad, kokd=None):
    kokd = kokd or NPMDIR
    """node_modules/<ad>: bin varsa bin --version; yoksa import.meta.resolve (modülü yürütmez); yalnız tip paketiyse d.ts kanıtı."""
    pj = kokd / "node_modules" / ad / "package.json"
    if not pj.exists(): return False, "node_modules'ta paket yok"
    j = json.loads(pj.read_text(encoding="utf-8", errors="ignore"))
    b = j.get("bin")
    for e in (list(b) if isinstance(b, dict) else ([ad.split("/")[-1]] if b else [])):
        sh = kokd / "node_modules/.bin" / (e + ".cmd")
        if sh.exists():
            for a in ("--version", "--help"):
                c, o = run([str(sh), a], 40)
                if c == 0 and o: return True, f"bin {e} {a}: {o.splitlines()[0][:60]}"
    c, o = run(["node", "--input-type=module", "-e", f"console.log(import.meta.resolve('{ad}'))"], 40, cwd=str(kokd))
    if c == 0: return True, "import.meta.resolve ok: " + o[-60:]
    if j.get("types") or j.get("typings") or (pj.parent / "index.d.ts").exists():
        return True, "yalnız tip paketi (d.ts var, JS girişi yok)"
    if not (j.get("main") or j.get("exports") or j.get("module")):  # E1 1011: ERR_MODULE_NOT_FOUND (20 kalem) = giriş noktası olmayan uygulama/kaynak paketi
        return True, "paket giriş noktası yok (uygulama/kaynak paketi); package.json geçerli, npm install ok"
    return False, "main hedefi yok (derleme gerekir): " + o[-80:]


def npm_betik_kapisi(paket):
    c, o = run(["npm.cmd", "view", paket, "scripts", "--json"], 60)
    if c or not o.strip().startswith("{"):
        return ""
    sc = json.loads(o)
    m = "\n".join(sc.get(k, "") for k in ("preinstall", "install", "postinstall"))
    return betik_tara(m) if m.strip() else ""


def agir_mi(r):
    tur = r["kaynak"].partition(":")[0]
    if TUR2 or r["sinif"] == "MODEL":
        return True
    if tur == "gh":
        m = gh_meta(r["kaynak"].partition(":")[2])
        if m and m[2] and m[2] > 204800: return True  # > 200 MB agir serit + sona
    if r["sinif"] == "SKILL":
        return False
    return not (r["sinif"] in ("CLI", "PAKET") and tur in ("npm", "pip"))


def duman(k, sinif, kay, yol, not_):
    """kurulum sonrasi duman testi: (gecti, aciklama). SKILL: SKILL.md+frontmatter; CLI: --help/--version cikis kodu; PAKET py/npm kurulumunda kendi dogrulamasi var."""
    tur, _, ad = kay.partition(":")
    try:  # E1 1011 E2: tek test kodu = tools/kurulu_dogrula_1011.dene_ortak (kurulu-dogrula ile ayni)
        with KILIT:
            import kurulu_dogrula_1011 as KD
        v, n = KD.dene_ortak(k, sinif, kay, yol)
        return v == "GECTI", n[:100]
    except Exception as e:
        print("ortak duman yuklenemedi, eski duman:", type(e).__name__, str(e)[:80], flush=True)
    try:
        if sinif == "SKILL":
            for f in list(Path(yol).rglob("SKILL.md"))[:60] if yol and Path(yol).exists() else []:
                if "node_modules" in f.parts: continue
                t = f.read_text(encoding="utf-8", errors="ignore")
                m = re.match(r"---\s*\n(.*?)\n---", t, re.S)
                if m and re.search(r"^name:", m.group(1), re.M) and re.search(r"^description:", m.group(1), re.M):
                    return True, f"SKILL.md frontmatter gecerli ({f.parent.name})"
            return False, "gecerli SKILL.md/frontmatter bulunamadi"
        if sinif == "CLI":
            if re.search(r" (--version|--help|-h): ", not_ or ""): return True, "kurulum sirasinda dogrulandi: " + not_[:60]
            leaf = ad.split("/")[-1]
            ok, n = dogrula([leaf, exe_ara(k, leaf) or leaf, k.lower().replace(" ", "-")])
            return ok, n[:100]
        if sinif == "PAKET":
            if "kurulum betiği yok" in (not_ or ""): return True, "yalniz kaynak klonu (calistirilacak kurulum yok)"
            return True, "paket kurulumu kendi import/npm dogrulamasindan gecti: " + (not_ or "")[:50]
        return True, "duman testi bu sinif icin tanimsiz"
    except Exception as e:
        return False, f"duman istisna {type(e).__name__}: {e}"[:100]


def duman_log(k, ok, n):
    with KILIT, open(R / "rapor/duman-testi-1011.log", "a", encoding="utf-8") as f:
        f.write(time.strftime("%H:%M:%S") + f" {k}\t{'GECTI' if ok else 'KALDI'}\t{n}\n")


def _isle0(r):
    agir = agir_mi(r)
    ser = AGIR_SER if agir else HAFIF_SER
    k = r["kalem"]
    with ser:
        if not ram_bekle():
            with KILIT, open(R / "rapor/ram-grup-1011.txt", "a", encoding="utf-8") as f:
                f.write(time.strftime("%H:%M:%S") + f" RAM-BEKLEDI {k} (3 dk, sonuc yazilmadi; sonraki kosuda denenir)\n")
            return None
        sure = AGIR_SURE if agir else HAFIF_SURE  # kalem basi toplam sure siniri (1011c: 300/960)
        print(f"[{time.strftime('%H:%M')}] kalem={k} sonuc=BASLADI", flush=True)  # 1011kb: kalem basi satiri

        def _is():
            DL.k, DL.son = k, time.time() + sure
            return _isle_ic(r)
        ex = ThreadPoolExecutor(1)
        f = ex.submit(_is)
        try:
            res = f.result(timeout=sure)
        except Exception as e:
            if type(e).__name__ not in ("TimeoutError", "futures._base.TimeoutError") and "Timeout" not in type(e).__name__: raise
            IPTAL.add(k)
            ol = kalem_surec_oldur(k)  # sahipsiz git/pip/npm agaci birakilmaz
            return yaz(k, r["sinif"], r["kaynak"], "SONRA", "", f"kok: kalem sure siniri {sure} sn asildi ({ol} surec agaci olduruldu); ayni kok nedenle ikinci deneme yok")
        finally:
            ex.shutdown(wait=False, cancel_futures=True)
    s0 = SON.get(k)
    if s0 and s0[2] == "KURULDU" and not KAPI:
        ok, n = duman(k, s0[0], s0[1], s0[3], s0[4])
        duman_log(k, ok, n)
        if not ok: yaz(k, s0[0], s0[1], "KURULDU-TEST-KALDI", s0[3], (s0[4] + " | duman: " + n)[:200])
    return res


def isle(r):
    k, key = r["kalem"], (r["sinif"], r["kaynak"])
    h = _H.get(k)
    if h and h["durum"] == "HATA":  # (b) kök neden sigortası: aynı imza 3+ kez görüldüyse denenmeden sınıfa bağlanır
        s = imza(h["not"])
        if SIG[s] >= 3 and not SIGCOZ.search(h["not"]):
            sinif_yaz(s, k)
            return yaz(k, r["sinif"], r["kaynak"], "SINIF-BEKLIYOR:" + s[:40], "", "hata imzası 3+ kez: " + s)
    if not r["kaynak"]: return _isle0(r)
    with KAYNAK_KILIT[key]:  # (a) aynı kaynak çalıştırma başına en fazla bir kez
        ilk = KAYNAK_RUN.get(key)
        if ilk and ilk[0] != k:
            ATLANAN["n"] += 1
            return yaz(k, r["sinif"], r["kaynak"], ilk[1], ilk[2], f"ayni-kaynak:{ilk[0]} | " + ilk[3])
        g = KAYNAK_ILK.get(key)
        if g and g[0] != k and g[2]:
            ok, n = duman(k, r["sinif"], r["kaynak"], g[2], "")  # geçmişte kurulmuş kaynak: yeniden kurulmaz, duman testi
            duman_log(k, ok, n)
            if ok:
                ATLANAN["n"] += 1
                return yaz(k, r["sinif"], r["kaynak"], "ZATEN", g[2], f"ayni-kaynak:{g[0]} | duman: {n}"[:200])
        res = _isle0(r)
        s0 = SON.get(k)
        if s0 and k not in IPTAL:
            KAYNAK_RUN[key] = (k, s0[2], s0[3], s0[4])
            if s0[2] in BASARILI: KAYNAK_ILK.setdefault(key, (k, s0[2], s0[3]))
        return res


def _isle_ic(r):
    k, sinif, kay = r["kalem"], r["sinif"], r["kaynak"]
    tur, _, ad = kay.partition(":")
    try:
        if tur == "gh":
            meta = gh_meta(ad)
            if meta is None: return yaz(k, sinif, kay, "HATA", "", "repo erişilemedi/silinmiş")
            if meta[0] or meta[1]: return yaz(k, sinif, kay, "GUVENLIK-RED", "", "repo arşivlenmiş/devre dışı")
            if k not in KAPIGECTI:  # 0911 08:40: ad birebir eslesmesi dogru kaynak demek degil (Claude Desktop App -> pretend1111/claude-desktop-app) -> HER gh satiri Sonnet kapisindan gecer  # 0811: puansiz DOGRULANDI da kapidan gecer (4b dersi)  # kapıdan geçmiş kalem için LLM kapısı yeniden koşmaz (OmniRoute anahtarı yoksa HATA'ya düşüyordu)
                ok, n = aday_kapisi(k, ad, meta[3] or "")
                if ok is None: return yaz(k, sinif, kay, "HATA", "", n)
                if not ok: return yaz(k, sinif, kay, "YANLIS-ESLESME", "", n)
            if meta[2] > 2 * 1024 * 1024 and sinif != "CLI":
                with KILIT, open(R / "rapor/omer-sorulacak.tsv", "a", encoding="utf-8", newline="") as f:
                    csv.writer(f, delimiter="\t").writerow([k, sinif, kay, meta[2] // 1024, "2 GB ustu"])
                return yaz(k, sinif, kay, "HATA", "", f"repo 2 GB ustu ({meta[2] // 1024} MB), klonlanmadi, omer-sorulacak.tsv")
            if meta[2] > (3000000 if TUR2 else 400000) and not (TUR2 and sinif == "SKILL"):
                if sinif == "CLI":  # büyük repo klonlanmaz: yalnız hazır release/PATH yolu
                    dur, n = gh_cli_kur(None, ad, k, meta[2]); return yaz(k, sinif, kay, dur, "", n)
                return yaz(k, sinif, kay, "AGIR-SONRA", "", f"repo çok büyük ({meta[2] // 1024} MB), klonlanmadı; ağır şerit sonra (hata değil)")
            d, h = klonla(ad, seyrek=TUR2 and sinif == "SKILL")
            if d is None: return yaz(k, sinif, kay, "HATA", "", "klon: " + h)
            neden = betik_tara(repo_betikleri(d), ad) if repo_betikleri(d).strip() else ""
            if neden and k not in ONAYLI: return yaz(k, sinif, kay, "GUVENLIK-RED", str(d), neden)
            if KAPI: return yaz(k, sinif, kay, "KAPI-GECTI", str(d), "kurulum onay bekliyor")
            if sinif == "SKILL":
                with SKILLKILIT:
                    n0 = len(G.CIK); G.skill_kur(d, ad); yeni = G.CIK[n0:]
                dur = [c for c in yeni if c[3] in ("KURULDU", "ZATEN-KURULU")]
                if dur:
                    with KILIT, open(ADAYTSV, "a", encoding="utf-8", newline="") as f:
                        w = csv.writer(f, delimiter="\t"); [w.writerow([k, ad, c[2], c[3]]) for c in dur]
                    return yaz(k, sinif, kay, "KURULDU" if any(c[3] == "KURULDU" for c in dur) else "ZATEN", str(d), f"{len(dur)} skill")
                if not any("node_modules" not in f.parts for f in list(Path(d).rglob("SKILL.md"))[:20]):
                    return yaz(k, sinif, kay, "SKILL-DEGIL", str(d), "repoda SKILL.md yok: skill değil, kaynak klonu duruyor (sınıf yanlış olabilir)")
                return yaz(k, sinif, kay, "HATA", str(d), "SKILL.md bulunamadı/okunamadı: " + (yeni[0][3] if yeni else "boş"))
            if sinif == "CLI":
                dur, n = gh_cli_kur(d, ad, k)
                if dur in ("KURULDU", "ZATEN", "KURULDU-DOGRULANMADI") and not ad_uyumlu(k, ad, n):  # 1011c E3: claude-trace -> claude-tap, list_objects -> UnityAssetUsageDetector
                    return yaz(k, sinif, kay, "YANLIS-ESLESME", str(d), f"kalem adı {k!r} ile kurulan repo/komut eşleşmiyor: {ad} | {n}"[:200])
                return yaz(k, sinif, kay, dur, str(d), n)
            if sinif == "PAKET":
                if (d / "pyproject.toml").exists() or (d / "setup.py").exists():
                    LAST_VENV.v = ""
                    with KURKILIT: dur, n = paket_py_kur(str(d))
                    return yaz(k, sinif, kay, dur, LAST_VENV.v or str(d), n)
                if (d / "package.json").exists():
                    pre = npm_pre(k); pre.mkdir(parents=True, exist_ok=True)
                    with NPMKILIT: c, o = run(["npm.cmd", "i", "--prefix", str(pre), str(d)], TKALEM)
                    if c: return yaz(k, sinif, kay, "HATA", str(d), "npm: " + npm_kok(o))
                    try: pn = json.loads((d / "package.json").read_text(encoding="utf-8")).get("name", "")
                    except Exception: pn = ""
                    ok, n = npm_dogrula(pn, pre) if pn else (True, "npm install ok (adsız paket)")
                    return yaz(k, sinif, kay, "KURULDU" if ok else "HATA", str(d), n)
                return yaz(k, sinif, kay, "KAYNAK", str(d), "klonlandı (kaynak; kurulum betiği yok; KURULDU değil)")
            return yaz(k, sinif, kay, "KAYNAK", str(d), "klonlandı (yalnız kaynak; kurulum yolu yok; KURULDU değil)")
        if tur == "npm":
            neden = npm_betik_kapisi(ad)
            if neden and k not in ONAYLI: return yaz(k, sinif, kay, "GUVENLIK-RED", "", neden)
            if KAPI: return yaz(k, sinif, kay, "KAPI-GECTI", "", "kurulum onay bekliyor")
            if sinif == "CLI":
                with NPMKILIT: c, o = run(["npm.cmd", "i", "-g", ad], TKALEM)
                if c: return yaz(k, sinif, kay, "HATA", "", "npm -g: " + npm_kok(o))
                c, b = run(["npm.cmd", "view", ad, "bin", "--json"], 60)
                try: bj = json.loads(b); exe = list(bj) if isinstance(bj, dict) else [ad.split("/")[-1]]
                except Exception: exe = [ad.split("/")[-1]]
                ok, n = dogrula([e + ".cmd" for e in exe]); return yaz(k, sinif, kay, "KURULDU" if ok else "KURULDU-DOGRULANMADI", "", n)
            if sinif == "SKILL":
                d = KLON / ("npm__" + ad.replace("/", "_").replace("@", ""))
                if not d.exists():
                    with tempfile.TemporaryDirectory() as t:
                        c, o = run(["npm.cmd", "pack", ad, "--pack-destination", t, "--ignore-scripts"], 180)
                        if c: return yaz(k, sinif, kay, "HATA", "", "npm pack: " + o[-100:])
                        shutil.unpack_archive(next(Path(t).glob("*.tgz")), d)
                with SKILLKILIT: n0 = len(G.CIK); G.skill_kur(d, "npm/" + ad); yeni = G.CIK[n0:]
                dur = [c for c in yeni if c[3] in ("KURULDU", "ZATEN-KURULU")]
                return yaz(k, sinif, kay, "KURULDU" if dur else "HATA", str(d), f"{len(dur)} skill")
            pre = npm_pre(k); pre.mkdir(parents=True, exist_ok=True)
            with NPMKILIT: c, o = run(["npm.cmd", "i", "--prefix", str(pre), ad], TKALEM)
            if c: return yaz(k, sinif, kay, "HATA", "", "npm: " + npm_kok(o))
            ok, n = npm_dogrula(ad, pre)
            return yaz(k, sinif, kay, "KURULDU" if ok else "HATA", "", n)
        if tur == "pip":
            c, o = run(["curl", "-s", f"https://pypi.org/pypi/{ad}/json"], 60)
            try: pj = json.loads(o)
            except ValueError: return yaz(k, sinif, kay, "HATA", "", "PyPI cevap yok")
            if any(x.get("yanked") for x in pj.get("urls", [])): return yaz(k, sinif, kay, "GUVENLIK-RED", "", "PyPI yanked")
            if not any(x["packagetype"] == "bdist_wheel" for x in pj.get("urls", [])):
                return yaz(k, sinif, kay, "GUVENLIK-RED", "", "yalnız sdist (kurulumda setup.py yürütülür), atlandı")
            if KAPI: return yaz(k, sinif, kay, "KAPI-GECTI", "", "kurulum onay bekliyor")
            if sinif == "CLI":
                with KURKILIT: dur, n = uv_zincir(ad, ad, spec=True)
                return yaz(k, sinif, kay, dur, "", n)
            LAST_VENV.v = ""
            with KURKILIT: dur, n = paket_py_kur(ad)
            return yaz(k, sinif, kay, dur, LAST_VENV.v, n)
        return yaz(k, sinif, kay, "HATA", "", f"bilinmeyen kaynak türü {tur!r}")
    except Exception as e:
        yaz(k, sinif, kay, "HATA", "", f"istisna {type(e).__name__}: {e}")


# ---------- MODEL ----------
def model_isle(r):
    k, kay = r["kalem"], r["kaynak"]
    tur, _, ad = kay.partition(":")
    if tur != "hf":
        return False
    if not ad.strip():
        return yaz(k, "MODEL", kay, "BULUNAMADI-2", "", "kaynak boş") or True
    try:
        c, o = run(["curl", "-sL", f"https://huggingface.co/api/models/{ad}?blobs=true"], 60)
        j = json.loads(o)
        if "siblings" not in j: return yaz(k, "MODEL", kay, "BULUNAMADI-2", "", "HF'de yok: " + o[:60]) or True
        bayt = sum(s.get("size") or 0 for s in j["siblings"])
        gb = bayt / 2**30
        if bayt > 2 * 2**30:
            ONAY.parent.mkdir(parents=True, exist_ok=True)
            with KILIT, open(ONAY, "a", encoding="utf-8", newline="") as f:
                w = csv.writer(f, delimiter="\t"); w.writerow([k, f"{gb:.2f}", (j.get("pipeline_tag") or "model") + " — " + (OZ.get(k, {}).get("ozellik", "")[:90])])
            return yaz(k, "MODEL", kay, "MODEL-ONAY", "", f"{gb:.2f} GB") or True
        if SAYAC["model_bayt"] + bayt > MODEL_TAVAN or not disk_ok():
            return yaz(k, "MODEL", kay, "HATA", "", f"koşu tavanı/disk sınırı ({gb:.2f} GB)") or True
        env = dict(os.environ); env["HF_HUB_DISABLE_PROGRESS_BARS"] = "1"
        c, o = run(["uv", "run", "--quiet", "--with", "huggingface_hub", "python", "-c",
                    f"from huggingface_hub import snapshot_download as s;print(s('{ad}'))"], 1800, env=env)
        if c: return yaz(k, "MODEL", kay, "HATA", "", "indirme: " + o[-120:]) or True
        SAYAC["model_bayt"] += bayt
        return yaz(k, "MODEL", kay, "KURULDU", o.splitlines()[-1], f"{gb:.2f} GB HF cache") or True
    except Exception as e:
        return yaz(k, "MODEL", kay, "HATA", "", f"istisna {e}") or True


# ---------- ikinci arama ----------
def ikinci(r):
    k, sinif = r["kalem"], r["sinif"]
    oz = OZ.get(k, {}).get("ozellik", "")[:300]
    y = llm(f"[{k}] Bu kalemin resmi/gerçek adını ve (varsa) GitHub 'sahip/repo', PyPI ya da npm paket adını yaz. Emin değilsen yalnız YOK yaz. Biçim: gh:sahip/repo | pypi:ad | npm:ad | YOK\nKALEM: {k} ({sinif})\nNOT: {oz}")
    if y is None: return yaz(k, sinif, "", "HATA", "", "LLM-ERISILEMEDI")
    m = re.search(r"\b(gh|pypi|npm):([\w@./-]+)", y)
    if not m: return yaz(k, sinif, "", "BULUNAMADI-2", "", "model öneri üretmedi")
    t, a = m.groups()
    kay = ("pip:" if t == "pypi" else t + ":") + a
    if t == "gh" and gh_meta(a) is None: return yaz(k, sinif, kay, "BULUNAMADI-2", "", "önerilen repo yok")
    if t == "pypi" and '"info"' not in run(["curl", "-s", f"https://pypi.org/pypi/{a}/json"], 30)[1][:200]: return yaz(k, sinif, kay, "BULUNAMADI-2", "", "PyPI'de yok")
    if t == "npm" and run(["npm.cmd", "view", a, "name"], 30)[0]: return yaz(k, sinif, kay, "BULUNAMADI-2", "", "npm'de yok")
    isle({"kalem": k, "sinif": sinif, "kaynak": kay, "sonuc": "ADAY"})  # ADAY kapısından geçer


def main():
    a = sys.argv
    if [x for x in a[1:] if x.startswith("--") and x not in BILINEN]:  # bilinmeyen bayrak (--help dahil) sessizce 'kur' fazına düşmesin
        sys.exit(f"bilinmeyen bayrak; geçerli: {sorted(BILINEN)}")
    arg = lambda s, v=None: a[a.index(s) + 1] if s in a else v
    try:  # 0911 19:30: tek kurulum_d2 kurali mekanik â€” baska kurulum_d2 --faz sureci varsa bitmesini bekle (Desktop + CC ayni anda baslatabiliyor)
        import psutil as _ps
        _ben = _ps.Process()

        def _eski_var():
            for q in _ps.process_iter():
                try:
                    if q.pid == _ben.pid or not (q.name() or "").lower().startswith("python"):
                        continue
                    c = " ".join(q.cmdline())
                    if "kurulum_d2.py" in c and "--faz" in c and q.create_time() < _ben.create_time():
                        return True
                except _ps.Error:
                    continue
            return False
        while _eski_var():
            print("daha eski bir kurulum_d2 calisiyor; 30 sn bekleniyor", flush=True); time.sleep(30)
    except Exception:
        pass
    faz, n, sc, kac = arg("--faz", "kur"), int(arg("--n", 10**9)), set(arg("--sinif", "SKILL,CLI,PAKET,MODEL").split(",")), int(arg("--is", 6))
    coz = Path(arg("--coz", KOK / "kurulum-coz.tsv"))
    rows = oku(coz)
    bit = bitenler()
    if "--zorla" in a: bit -= KALEM  # 1011 B0: --kalem ile verilen kalemler onceki durumdan bagimsiz yeniden islenir (guvenlik incelemesinden gecenler)
    if "--coz" in a:  # D2C: coz dosyasında DOGRULANDI olup sonuçta BULUNAMADI-2/YANLIS/YOLU-YOK/HATA kalanlar yeniden işlenir
        rows = [r for r in rows if r["sonuc"] in (("DOGRULANDI", "ADAY") if ADAY_DA else ("DOGRULANDI",))]
        son0 = {r["kalem"]: (r["durum"], r.get("kaynak", "")) for r in oku(SONUC)}
        yeniden = {r["kalem"] for r in rows if son0.get(r["kalem"], ("", ""))[0] in ("BULUNAMADI-2", "YANLIS-ESLESME", "KURULUM-YOLU-YOK", "HATA")
                   and son0[r["kalem"]][1] != r["kaynak"]}  # 0911 19:05: yalniz kaynagi degisen kalem yeniden islenir; ayni kaynakla her yeniden baslatmada 500+ kalemi kapiya sokmak bosa
        if TUR2: yeniden = set()  # 0911: TUR2 yalniz tekrar edilebilir HATA'lari dener; YANLIS/BULUNAMADI icin ikinci Sonnet turu bosa
        bit -= yeniden
        print("coz yeniden işlenecek:", len(yeniden))
    if TUR2:
        son = {r["kalem"]: r for r in oku(SONUC)}
        TEKRAR = re.compile(r"çok büyük|klon|Timeout|zaman aşımı|uv tool|npm|pip:|--version/--help|istisna|release indirilemedi", re.I)
        tekrar = {k for k, r in son.items() if r["durum"] == "HATA" and TEKRAR.search(r["not"])}
        bit -= tekrar
        print("tur2 tekrar edilecek:", len(tekrar))
    if faz in ("kur", "ikinci"):  # paralel havuzlardan once ad indeksi tek kez kurulur (thread'ler ayni os.walk'u tekrarlamasin)
        import kurulu_dogrula_1011 as KD
        KD.ad_indeksi()
    if faz == "tohum":
        for r in rows:
            if r["kalem"] not in bit and r["sonuc"] == "BIZDE-SKILL":
                yaz(r["kalem"], r["sinif"], r["kaynak"], "ZATEN", r["yol"], "kurulum-coz: BIZDE")
    elif faz == "kur":
        todo = [r for r in rows if r["kalem"] not in bit and r["sinif"] in sc and r["sonuc"] in ("DOGRULANDI", "ADAY") and r["kaynak"][:3] in ("gh:", "npm", "pip") and (not KALEM or r["kalem"] in KALEM)][:n]
        with ThreadPoolExecutor(8) as ex: list(ex.map(lambda r: gh_meta(r["kaynak"].partition(":")[2]) if r["kaynak"][:3] == "gh:" else None, todo))  # boyutlar onden (kucuk once)
        todo.sort(key=lambda r: (agir_mi(r), (gh_meta(r["kaynak"].partition(":")[2]) or [0, 0, 0])[2] or 0 if r["kaynak"][:3] == "gh:" else 0))
        toplu_kapi(todo)
        with ThreadPoolExecutor(max(kac, 8)) as ex: list(ex.map(isle, todo))
        G.ayar_yaz()
    elif faz == "model":
        todo = [r for r in rows if r["kalem"] not in bit and r["sinif"] == "MODEL" and r["sonuc"] in ("DOGRULANDI", "MODEL-TURU") and r["kaynak"].startswith("hf:")][:n]
        for r in todo: model_isle(r)
    elif faz == "ikinci":
        todo = [r for r in rows if r["kalem"] not in bit and r["sonuc"] in ("BULUNAMADI", "MODEL-TURU")][:n]
        with ThreadPoolExecutor(kac) as ex: list(ex.map(ikinci, todo))
        G.ayar_yaz()
    elif faz == "kapsam":
        bit = {r["kalem"]: r for r in oku(SONUC)}
        for r in rows:
            if r["kalem"] not in bit:
                yaz(r["kalem"], r["sinif"], r["kaynak"], "BULUNAMADI-2" if r["sonuc"] in ("BULUNAMADI", "MODEL-TURU") else "HATA", "", f"kapsam: işlenmedi (kaynak={r['kaynak'][:30]})")
    from collections import Counter
    son = {r["kalem"]: r for r in oku(SONUC)}
    print(faz, Counter((r["sinif"], r["durum"]) for r in son.values()).most_common())


if __name__ == "__main__":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
    import faulthandler
    faulthandler.dump_traceback_later(240, repeat=True, file=sys.stderr)
    main()
