"""DALGA-C C1: ana-liste-v2'de KURULU sayilan (KURULDU, KURULDU-KAYNAK, KURULDU-SARMALAYICI, ZATEN) kalemlere duman testi.
Sonuc rapor/kurulu-dogrula-1011.tsv + .log. Kullanim: python -I tools/kurulu_dogrula_1011.py [ornek_sayisi]  (ana listeye dokunmaz)"""
import csv, json, os, re, shutil, subprocess, sys, time, threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

csv.field_size_limit(10**9)
R = Path(__file__).resolve().parents[1]
K = R / "docs/video-tarama"
HOME = Path.home()
ENV = dict(os.environ)
ENV["PATH"] = ";".join([str(HOME / ".local/bin"), str(HOME / "AppData/Roaming/npm"), str(HOME / ".venvs/ana-liste/Scripts"), ENV.get("PATH", "")])
NW = 0x08000000
KIL = threading.Lock()
E2 = __name__ == "__main__" and "--e2" in sys.argv  # E1 1011 E2: tum KURULU kalemlerin yeniden testi -> kurulu-dogrula2-1011.*
LOG = R / ("rapor/kurulu-dogrula2-1011.log" if E2 else "rapor/kurulu-dogrula-1011.log")
HEDEF = ("KURULDU", "KURULDU-KAYNAK", "KURULDU-SARMALAYICI", "ZATEN")


def oku(p):
    p = Path(p)
    if not p.exists(): return []
    return list(csv.DictReader(open(p, encoding="utf-8", errors="ignore", newline=""), delimiter="\t"))


rows = oku(K / "ana-liste-v2.tsv")
hedef = [r for r in rows if r["durum"] in HEDEF]
if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1].isdigit(): hedef = hedef[: int(sys.argv[1])]
son = {}
for p in [K / "kurulum-d2-sonuc.tsv", R / "rapor/kurulum-omer2-sonuc.tsv", R / "rapor/kurulum-omer-sonuc.tsv", R / "rapor/kurulum-ek-1107-sonuc.tsv",
          R / "rapor/kurulum-duzelt-1107-sonuc.tsv", R / "rapor/kurulum-guvenlik-sonuc.tsv", R / "rapor/kurulum-gurultu-sonuc.tsv"]:
    for x in oku(p):
        k = x.get("kalem", "")
        if not k: continue
        o = son.get(k, {})
        n = {kk: (v or "") for kk, v in x.items() if kk}
        if not n.get("yol") and o.get("yol"): n["yol"] = o["yol"]
        if not n.get("sinif") and o.get("sinif"): n["sinif"] = o["sinif"]
        if not n.get("kaynak") and o.get("kaynak"): n["kaynak"] = o["kaynak"]
        son[k] = n
NPM_ROOT = ""
try:
    NPM_ROOT = subprocess.run(["npm.cmd", "root", "-g"], capture_output=True, text=True, timeout=30, env=ENV, creationflags=NW).stdout.strip()
except Exception:
    pass


def calis(a, t=10, cwd=None):
    try:
        c = subprocess.run(a, capture_output=True, text=True, encoding="utf-8", errors="ignore", timeout=t, stdin=subprocess.DEVNULL, env=ENV, creationflags=NW, cwd=cwd)
        return c.returncode, (c.stdout + c.stderr).strip()
    except subprocess.TimeoutExpired:
        return -9, "zaman asimi (bloklayan/GUI olabilir)"
    except Exception as e:
        return -1, f"{type(e).__name__}: {e}"[:120]


def slug(s): return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def yol_bul(r, s):
    adaylar = []
    if s.get("yol"): adaylar.append(s["yol"])
    for tok in re.findall(r"[\w\-\.@:\\/ ]*[\\/][\w\-\.\\/ ]*", r.get("bizde_nerede", "") + ";" + r.get("neden_kanit", "")):
        for t in re.split(r"[;:](?=[A-Za-z0-9\.\\/])", tok):
            t = t.strip()
            if len(t) > 3: adaylar.append(t)
    sl = slug(r["kalem"])
    for d in (HOME / ".claude/skills", HOME / ".claude/plugins"):
        adaylar += [str(d / sl)] + ([str(d / s["kaynak"].split("/")[-1])] if s.get("kaynak", "").split("/")[-1] else [])  # D1 1011: bos kaynak -> d/"" = skills koku -> ilk SKILL.md'ye yanlis GECTI (28 kalem)
    for a in adaylar:
        for p in (Path(a), R / a):
            try:
                if p.exists() and not _indeks_dosyasi(p) and p.resolve() not in KOKLER: return p
            except OSError:
                pass
    ix = ad_indeksi()  # D1 1011: kaynagi/yolu olmayan skill kalemleri ad ile (dizin adi / frontmatter name) bulunur
    for n in (slug(r["kalem"]), slug(r["kalem"].lstrip("/")), slug(re.sub(r"\(.*?\)", "", r["kalem"]))):
        if n in ix: return ix[n]
    return None


KOKLER = {(HOME / ".claude/skills").resolve(), (HOME / ".claude/plugins").resolve(), R.resolve(), HOME.resolve()}


def _indeks_dosyasi(p):
    """kalem yolu diye .kos/rapor/docs altindaki dizin/kanit TSV'leri alinmaz (D1: 76 kalem bu yuzden yanlis KALDI)"""
    try: rel = p.resolve().relative_to(R)
    except ValueError: return False
    return p.is_file() and rel.parts[0] in (".kos", "rapor", "docs", "tmp") and p.suffix in (".tsv", ".md", ".log", ".txt", ".json")


_IX = {}
_IX_TAMAM = False
_IX_KILIT = threading.Lock()
_IX_OMUR = 24 * 3600  # onbellek en cok 24 saat; mtime ayni olsa da eskiyse yeniden kurulur
_ATLA = ("node_modules", ".git", ".venv", "venv", "__pycache__")
_RG = shutil.which("rg")  # None ise os.walk yedegi


def _rg_dizinleri(kk):
    """rg ile kok altindaki SKILL.md klasorleri; rg hata verirse None (os.walk'a dus)."""
    cmd = [_RG, "--files", "--hidden", "--no-ignore", "--sort", "path", "--max-depth", "8", "-g", "SKILL.md"]
    for x in _ATLA: cmd += ["-g", f"!{x}"]
    try:
        r = subprocess.run(cmd + [str(kk)], capture_output=True, creationflags=NW, timeout=120, env=ENV)
    except (OSError, subprocess.SubprocessError): return None
    if r.returncode not in (0, 1): return None
    return [Path(l).parent for l in r.stdout.decode("utf-8", "replace").splitlines() if l.strip()]


def _walk_dizinleri(kk):
    out = []
    for d, dn, fn in os.walk(kk):
        dn[:] = [x for x in dn if x not in _ATLA]
        if "SKILL.md" in fn: out.append(Path(d))
        if d.count(os.sep) - str(kk).count(os.sep) > 7: dn[:] = []
    return out


def ad_indeksi():
    global _IX_TAMAM
    with _IX_KILIT:
        if _IX_TAMAM: return _IX
        kokler = [kk for kk in (HOME / ".claude/skills", HOME / ".claude/plugins", R / ".claude/skills", R / "skills", R / "docs/kurulumlar", HOME / "Desktop/Claude ile yapılanlar/araclar/ana-liste") if kk.exists()]
        mt = {str(kk): kk.stat().st_mtime for kk in kokler}
        onbellek = R / "rapor/ad-indeks-1011.json"
        try:
            j = json.loads(onbellek.read_text(encoding="utf-8"))
            if j.get("mtime") == mt and time.time() - float(j.get("olusturma", 0)) < _IX_OMUR:
                _IX.clear(); _IX.update({k: Path(v) for k, v in j["ix"].items()})
                _IX_TAMAM = True; return _IX
        except (OSError, ValueError, KeyError, AttributeError, TypeError): pass
        _IX.clear()
        for kk in kokler:
            dizinler = _rg_dizinleri(kk) if _RG else None
            if dizinler is None: dizinler = _walk_dizinleri(kk)
            for dp in dizinler:
                _IX.setdefault(slug(dp.name), dp)
                try:
                    m = re.search(r"^name:\s*[\"']?([^\n\"']+)", (dp / "SKILL.md").read_text(encoding="utf-8", errors="ignore")[:800], re.M)
                    if m: _IX.setdefault(slug(m.group(1)), dp)
                except OSError: pass
        try:
            onbellek.parent.mkdir(parents=True, exist_ok=True)
            onbellek.write_text(json.dumps({"mtime": mt, "olusturma": time.time(), "ix": {k: str(v) for k, v in _IX.items()}}, ensure_ascii=False), encoding="utf-8")
        except OSError: pass
        _IX_TAMAM = True
        return _IX


def skill_ok(yol):
    for f in list(yol.rglob("SKILL.md"))[:60] if yol.is_dir() else ([yol] if yol.name == "SKILL.md" else []):
        if "node_modules" in f.parts: continue
        m = re.match(r"---\s*\n(.*?)\n---", f.read_text(encoding="utf-8", errors="ignore"), re.S)
        if m and re.search(r"^name:", m.group(1), re.M) and re.search(r"^description:", m.group(1), re.M):
            return True, f"SKILL.md ok ({f.parent.name})"
    return False, "gecerli SKILL.md/frontmatter yok"


GIRIS = ("package.json", "pyproject.toml", "setup.py", "SKILL.md", "Cargo.toml", "go.mod", "index.js", "server.py", "main.py", "README.md", "README")


def cli_dene(r, s):
    kay = s.get("kaynak", "") or ""
    leaf = kay.partition(":")[2].split("/")[-1]
    adlar = [x for x in dict.fromkeys([leaf, leaf.lower(), slug(r["kalem"]), r["kalem"].lower().replace(" ", "")]) if x]
    if kay.startswith("npm:") and NPM_ROOT:  # D1 1011: aws-cdk -> komut adi cdk (package.json bin)
        try:
            import json
            bn = json.loads((Path(NPM_ROOT) / kay[4:] / "package.json").read_text(encoding="utf-8")).get("bin")
            adlar += list(bn) if isinstance(bn, dict) else [kay[4:].split("/")[-1]]
        except Exception: pass
    son_not = "komut PATH'te yok"
    for ad in adlar:
        p = shutil.which(ad, path=ENV["PATH"])
        if not p: continue
        for a in ("--version", "--help", "-h"):
            c, o = calis([p, a], 10)
            if c == 0: return True, f"{ad} {a}: {o.splitlines()[0][:50] if o else 'bos'}"
            son_not = f"{ad} {a} cikis {c}: {o[-90:]}"
    return False, son_not


def js(p):
    try:
        import json
        return json.loads(p.read_text(encoding="utf-8", errors="ignore"))
    except Exception: return {}


def giris(d):
    """klasorde gercek giris noktalari: [(tur, ad, hedef)]"""
    import tomllib
    f = []
    pj = d / "package.json"
    if pj.exists():
        j = js(pj); b = j.get("bin")
        if isinstance(b, str): f.append(("npm-bin", j.get("name", d.name).split("/")[-1], b))
        elif isinstance(b, dict): f += [("npm-bin", a, t) for a, t in b.items()]
        f += [("npm-script", x, j["scripts"][x]) for x in ("start", "dev", "cli") if x in (j.get("scripts") or {})]
        dep = {**(j.get("dependencies") or {}), **(j.get("devDependencies") or {})}
        for x in ("electron", "@tauri-apps/cli", "@tauri-apps/api"):
            if x in dep: f.append(("masaustu", x, ""))
    pp = d / "pyproject.toml"
    if pp.exists():
        try:
            t = tomllib.loads(pp.read_text(encoding="utf-8", errors="ignore"))
            for a, e in ((t.get("project") or {}).get("scripts") or {}).items(): f.append(("py-script", a, e))
            for a, e in (((t.get("tool") or {}).get("poetry") or {}).get("scripts") or {}).items(): f.append(("py-script", a, e))
        except Exception: pass
    for n in ("Cargo.toml", "go.mod"):
        if (d / n).exists(): f.append((n, "", ""))
    if (d / "src-tauri").is_dir(): f.append(("masaustu", "tauri", ""))
    return f


def giris_sinifla(d):
    """(sinif, not): ARAC-KURULU | KURULUM-EKSIK | KUTUPHANE/SABLON/BELGE | MASAUSTU-UYGULAMA | BOZUK"""
    try:
        if not any(d.iterdir()): return "BOZUK", "klasor bos"
    except OSError as e: return "BOZUK", f"klasor okunamadi {e}"[:100]
    f = giris(d)
    npb = [x for x in f if x[0] == "npm-bin"]; pys = [x for x in f if x[0] == "py-script"]
    if any(x[0] == "masaustu" for x in f):
        ex = [p for p in list(d.rglob("*.exe"))[:200] if "node_modules" not in p.parts and not re.match(r"(ff|node|python|uv|git|7z|curl|cmake)", p.name.lower())]
        return ("MASAUSTU-UYGULAMA", f"calistirilabilir var: {ex[0].name}") if ex else ("KURULUM-EKSIK", "masaustu uygulama kaynagi; derlenmis exe yok (AGIR)")
    if npb:
        a, t = npb[0][1], npb[0][2]
        if not (d / t).exists(): return "KURULUM-EKSIK", f"bin hedefi yok ({t}); derleme gerekir"
        if (d / "node_modules").exists() or not (js(d / "package.json").get("dependencies")):
            c, o = calis(["node", str(d / t), "--version"], 15, cwd=str(d))
            if c != 0: c, o = calis(["node", str(d / t), "--help"], 15, cwd=str(d))
            return ("ARAC-KURULU", f"node {t} --version/--help ok") if c == 0 else ("KURULUM-EKSIK", f"node {t} cikis {c}: {o[-80:]}")
        return "KURULUM-EKSIK", "package.json bin var, node_modules yok (npm install gerekir)"
    if pys:
        vs = HOME / ".venvs/ana-liste/Scripts"
        w = shutil.which(pys[0][1], path=ENV["PATH"])
        if w:
            c, o = calis([w, "--help"], 15)
            return ("ARAC-KURULU", f"{pys[0][1]} --help ok") if c == 0 else ("KURULUM-EKSIK", f"{pys[0][1]} --help cikis {c}: {o[-80:]}")
        return "KURULUM-EKSIK", f"py-script {pys[0][1]} kurulu degil (pip install -e gerekir)"
    if any(x[0] in ("Cargo.toml", "go.mod") for x in f):
        ex = [p for p in list(d.rglob("*.exe"))[:100] if "node_modules" not in p.parts]
        return ("ARAC-KURULU", f"derlenmis {ex[0].name} var") if ex else ("KURULUM-EKSIK", "Rust/Go kaynagi; derlenmis ikili yok (AGIR derleme)")
    giris_dosya = [g for g in GIRIS if (d / g).exists()] + [p.name for p in list(d.glob("*.py"))[:2] + list(d.glob("*.js"))[:2]]
    if giris_dosya: return "KUTUPHANE/SABLON/BELGE", f"CLI degil; klasor+giris: {','.join(giris_dosya[:3])}"
    return "BOZUK", "giris dosyasi/manifest yok"


def dene(r, s=None):
    k = r["kalem"]; s = son.get(k, {}) if s is None else s; sinif = (s.get("sinif") or "").upper(); kay = s.get("kaynak", "") or ""
    tur, _, ad = kay.partition(":")
    if not sinif:
        t = r["tur"]; sinif = "SKILL" if t == "skill" else "CLI" if t == "arac" else "PAKET"
    yol = yol_bul(r, s)
    try:
        if sinif == "SKILL":
            if not yol and tur in ("pip", "npm"):  # D1 1011: SKILL sinifli ama kaynagi paket -> komut / import testi
                ok, n = cli_dene(r, s)
                if ok: return "GECTI", "paket komutu: " + n
                if tur == "pip" and ad:
                    c, o = calis([str(HOME / ".venvs/ana-liste/Scripts/python.exe"), "-c", f"import {ad.replace('-', '_')}"], 20)
                    if c == 0: return "GECTI", f"import {ad} ok (ana-liste venv)"
                return "KALDI", f"paket kurulu degil: {tur}:{ad}"
            if not yol: return "DISKTE YOK", "skill yolu bulunamadi"
            ok, n = skill_ok(yol); return ("GECTI" if ok else "KALDI"), n
        if sinif == "CLI":
            ok, n = cli_dene(r, s)
            if ok: return "GECTI", n
            if yol and yol.is_dir():  # D1 1011: PATH'te komut olmamasi hata degil; gercek giris noktasina gore sinifla (CLI degilse dogru test klasor+giris)
                sn, nn = giris_sinifla(yol)
                if sn in ("KUTUPHANE/SABLON/BELGE", "ARAC-KURULU"): return "GECTI", f"{sn}: {nn}"
                return "KALDI", f"{sn}: {nn}"
            return ("KALDI" if (yol or shutil.which(slug(k), path=ENV["PATH"])) else "DISKTE YOK"), n
        # PAKET / MCP / diger
        if tur == "pip" and ad:
            c, o = calis([sys.executable, "-I", "-m", "pip", "show", ad], 20)
            if c == 0: return "GECTI", "pip show ok"
            vp = HOME / ".venvs/ana-liste/Scripts/python.exe"
            if vp.exists():
                c, o = calis([str(vp), "-m", "pip", "show", ad], 20)
                if c == 0: return "GECTI", "pip show ok (ana-liste venv)"
        if tur == "npm" and ad and NPM_ROOT and (Path(NPM_ROOT) / ad).exists():
            return "GECTI", "npm global paket klasoru var"
        if yol:
            if yol.is_file(): return "GECTI", "dosya var"
            if not any(yol.iterdir()): return "KALDI", "klasor bos"
            if any((yol / g).exists() for g in GIRIS) or any(yol.glob("*.py")) or any(yol.glob("*.js")): return "GECTI", "klasor+giris dosyasi var"
            return "KALDI", "klasor var, giris dosyasi (package.json/pyproject/SKILL.md/README) yok"
        return "DISKTE YOK", f"yol bulunamadi ({kay[:40]})"
    except Exception as e:
        return "KALDI", f"istisna {type(e).__name__}: {e}"[:120]


def sinifla(n):
    n = n.lower()
    if re.search(r"modulenotfound|no module named|cannot find module|cannot find package|dll|not recognized|eksik", n): return "eksik bagimlilik"
    if "zaman asimi" in n or "gui" in n: return "GUI/bloklayan"
    if "komut path" in n or "cikis" in n or "giris dosyasi" in n or "skill.md" in n: return "yanlis giris noktasi"
    if "bos" in n or "istisna" in n: return "bozuk kurulum"
    return "diger"


sira = [0]
def is_(r):
    t0 = time.time()
    v, n = dene(r)
    with KIL:
        sira[0] += 1
        with open(LOG, "a", encoding="utf-8") as f: f.write(f"{time.strftime('%H:%M:%S')} #{sira[0]} {r['kalem']}\t{v}\t{round(time.time()-t0,1)}s\t{n[:150]}\n")
        return r, v, n, sira[0]


def dene_ortak(kalem, sinif, kaynak, yol):
    """kurulum_d2 duman testi bu tek kodu cagirir: (GECTI|KALDI|DISKTE YOK, aciklama)"""
    tur = {"SKILL": "skill", "CLI": "arac"}.get(sinif, "paket")
    return dene({"kalem": kalem, "tur": tur, "bizde_nerede": "", "neden_kanit": "", "durum": "KURULDU"}, {"sinif": sinif, "kaynak": kaynak, "yol": yol or ""})


if __name__ == "__main__":
    LOG.write_text("", encoding="utf-8")
    with ThreadPoolExecutor(4) as ex: res = list(ex.map(is_, hedef))
    with open(R / ("rapor/kurulu-dogrula2-1011.tsv" if E2 else "rapor/kurulu-dogrula-1011.tsv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t"); w.writerow(["kalem", "ana_durum", "sonuc", "neden", "kok_neden_grubu", "log_satiri"])
        for r, v, n, i in res:
            w.writerow([r["kalem"], r["durum"], v, n[:200], "" if v == "GECTI" else sinifla(n) if v == "KALDI" else "diskte yok", f"kurulu-dogrula-1011.log#{i}"])
    from collections import Counter
    print("toplam", len(res), dict(Counter(v for _, v, _, _ in res)))
    print(dict(Counter(sinifla(n) for _, v, n, _ in res if v == "KALDI")))
