"""COZ7 (1011): kurulum-d2-sonuc.tsv'de son durumu YANLIS-ESLESME/BULUNAMADI-2 olan kalemler icin yeni aday uretimi
(gh/npm/PyPI/HF) + Haiku on eleme + Sonnet dogrulama. Yalniz claude -p; ucretsiz zincir yok.
Kullanim: python -I tools/coz7.py [--n N] [--cikti yol]. Devam ettirilebilir."""
import argparse, csv, json, re, subprocess, sys, threading, time, urllib.parse, urllib.request, os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R / "tools"))
import kurulum_d2 as K

V = R / "docs/video-tarama"
SONUC = V / "kurulum-d2-sonuc.tsv"
OZ = V / "ana-liste-ozellik.tsv"
V2 = V / "ana-liste-v2.tsv"
CIKTI = V / "kurulum-coz-7.tsv"
LOG = R / "rapor/coz7.log"
KOL = ["kalem", "sinif", "sonuc", "kaynak", "puan", "gerekce"]
HEDEF = {"YANLIS-ESLESME", "BULUNAMADI-2"}
CAGRI_TAVAN = 2400
CAGRI = {"n": 0}
kilit = threading.Lock()
gh_kilit = threading.Lock()
sayac_kilit = threading.Lock()


def okuT(p):
    return list(csv.DictReader(open(p, encoding="utf-8", newline=""), delimiter="\t"))


def hedefler():
    son, red = {}, {}
    for x in okuT(SONUC):
        k = x["kalem"]
        son[k] = x
        if x.get("kaynak"):
            red.setdefault(k, set()).add(x["kaynak"])
    oz = {x["kalem"]: x.get("ozellik", "") for x in okuT(OZ)}
    nk = {x["kalem"]: x.get("neden_kanit", "") for x in okuT(V2)}
    out = []
    for k, x in son.items():
        if x["durum"] in HEDEF:
            out.append({"kalem": k, "sinif": x["sinif"], "eski_kaynak": "|".join(sorted(red.get(k, ()))),
                        "eski_not": x.get("not", ""), "ozellik": oz.get(k, ""), "neden_kanit": nk.get(k, "")})
    return out


def _json(url, headers=None, timeout=30):
    try:
        rq = urllib.request.Request(url, headers={"User-Agent": "coz7", **(headers or {})})
        with urllib.request.urlopen(rq, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8", "ignore"))
    except Exception:
        return None


def gh_ara(q):
    for _ in range(5):
        with gh_kilit:
            time.sleep(2.2)
            try:
                r = subprocess.run(["gh", "search", "repos", q, "--limit", "5", "--json", "fullName,description,isFork"],
                                   capture_output=True, text=True, encoding="utf-8", errors="ignore", timeout=60)
            except Exception:
                continue
        if r.returncode == 0:
            try:
                return [{"key": "gh:" + h["fullName"], "aciklama": (h.get("description") or "")[:140]}
                        for h in json.loads(r.stdout or "[]") if not h.get("isFork")]
            except Exception:
                return []
        time.sleep(30)
    return []


def npm_ara(q):
    j = _json("https://registry.npmjs.org/-/v1/search?size=5&text=" + urllib.parse.quote(q))
    return [{"key": "npm:" + o["package"]["name"], "aciklama": (o["package"].get("description") or "")[:140]}
            for o in (j or {}).get("objects", [])]


def pypi_ara(q):
    out = []
    ad = re.sub(r"[^\w.\-]+", "-", q.strip()).strip("-")
    for n in dict.fromkeys([ad, ad.lower(), ad.lower().replace("-", "_")]):
        if not n:
            continue
        j = _json("https://pypi.org/pypi/" + urllib.parse.quote(n) + "/json")
        if j and j.get("info"):
            i = j["info"]
            out.append({"key": "pip:" + i["name"], "aciklama": (i.get("summary") or "")[:140]})
            break
    return out


def hf_ara(q):
    h = {"Authorization": "Bearer " + os.environ["HF_TOKEN"]} if os.environ.get("HF_TOKEN") else {}
    j = _json("https://huggingface.co/api/models?limit=5&sort=downloads&search=" + urllib.parse.quote(q), h)
    if j is None and h:  # gecersiz token: anonim dene
        j = _json("https://huggingface.co/api/models?limit=5&sort=downloads&search=" + urllib.parse.quote(q))
    return [{"key": "hf:" + m["id"], "aciklama": "model " + ", ".join(m.get("tags", [])[:4])} for m in (j or []) if isinstance(m, dict) and "id" in m]


_IX = {}
GENEL = {"test", "tests", "agent", "agents", "code", "skill", "skills", "tool", "tools", "image", "video", "audio", "data", "file", "text", "chat", "web", "light", "social", "editorial", "motion", "auto", "smart"}
KOLEKSIYON = ["anthropics/skills", "coreyhaines31/marketingskills", "DavidHDev/react-bits", "magicuidesign/magicui",
              "ibelick/motion-primitives", "shadcn-ui/ui", "vercel-labs/agent-skills", "ComposioHQ/awesome-claude-skills"]
_AGAC = {}
_agac_kilit = threading.Lock()


def _c(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def yerel_indeks():
    if not _IX:
        try:
            j = json.loads((R / "rapor/ad-indeks-1011.json").read_text(encoding="utf-8"))
            _IX.update(j["ix"])
        except Exception:
            _IX["__yok__"] = ""
    return _IX


def yerel_ara(kalem):
    """Yerel ad indeksinde ad eslesmesi: tam slug, ya da (>=4 harf) ad/slug kapsama ya da difflib >= .88."""
    import difflib
    k = _c(ad_temiz(kalem))
    if len(k) < 3:
        return None
    ilk = _c((re.split(r"[^A-Za-z0-9]+", ad_temiz(kalem).strip()) or [""])[0])
    en = None
    for slug, yol in yerel_indeks().items():
        t = _c(slug)
        if not t or t == "yok":
            continue
        if t == k:
            return slug, yol
        if len(ilk) >= 4 and ilk not in GENEL and t == ilk and len(k) > len(ilk):
            sk = 0.89  # "docx-writer" -> yerel "docx" (ilk sozcuk birebir)
        else:
            sk = difflib.SequenceMatcher(None, k, t).ratio()
        if sk >= 0.88 and (en is None or sk > en[0]):
            en = (sk, slug, yol)
    return (en[1], en[2]) if en else None


def gh_kod_ara(ad, slug):
    """SKILL.md dosyasi arama (gh code search, 10/dk kilit)."""
    out = []
    for q in (["--filename", "SKILL.md", ad], ["--filename", "SKILL.md", "name: " + slug]):
        for _ in range(3):
            with gh_kilit:
                time.sleep(6.5)
                try:
                    r = subprocess.run(["gh", "search", "code", *q, "--limit", "5", "--json", "repository,path"],
                                       capture_output=True, text=True, encoding="utf-8", errors="ignore", timeout=60)
                except Exception:
                    break
            if r.returncode == 0:
                try:
                    for h in json.loads(r.stdout or "[]"):
                        d = h["path"].rsplit("/", 1)[0] if "/" in h["path"] else ""
                        out.append({"key": "gh:" + h["repository"]["nameWithOwner"] + ("#" + d if d else ""), "aciklama": "SKILL.md " + h["path"]})
                except Exception:
                    pass
                break
            time.sleep(20)
    return out


def _agac(repo):
    with _agac_kilit:
        if repo not in _AGAC:
            try:
                r = subprocess.run(["gh", "api", f"repos/{repo}/git/trees/HEAD?recursive=1", "--jq", ".tree[].path"],
                                   capture_output=True, text=True, encoding="utf-8", errors="ignore", timeout=90)
                _AGAC[repo] = r.stdout.split(chr(10)) if r.returncode == 0 else []
            except Exception:
                _AGAC[repo] = []
        return _AGAC[repo]


def bilesen_ara(ad):
    """Kutuphane/koleksiyon repolarinin dosya agacinda alt oge ara (dizin ya da dosya adi)."""
    import difflib
    k = _c(ad)
    if len(k) < 3:
        return []
    puan = {}
    for repo in KOLEKSIYON:
        for yol in _agac(repo):
            if "node_modules" in yol or yol.count("/") > 7:
                continue
            ogeler = yol.split("/")
            ad_ = ogeler[-1].rsplit(".", 1)[0] if "." in ogeler[-1] else ogeler[-1]
            t = _c(ad_)
            if len(t) < 3:
                continue
            if t == k or (len(t) >= 4 and (t in k or k in t) and min(len(t), len(k)) / max(len(t), len(k)) >= 0.5):
                sk = 0.9
            else:
                sk = difflib.SequenceMatcher(None, k, t).ratio()
            if sk >= 0.6:
                alt = "/".join(ogeler[:-1]) if "." in ogeler[-1] else yol
                key = f"gh:{repo}#{alt or yol}"
                if sk > puan.get(key, (0,))[0]:
                    puan[key] = (sk, yol)
    top = sorted(puan.items(), key=lambda kv: -kv[1][0])[:5]
    return [{"key": k_, "aciklama": "bilesen/alt oge " + v[1]} for k_, v in top]


def ozet_al(key):
    """README + meta, ~1500 karakter."""
    tur, _, ad = key.partition(":")
    try:
        if tur == "gh" and "#" in ad:
            repo, _, alt = ad.partition("#")
            for yol in (alt + "/SKILL.md", alt + "/README.md", alt):
                r = subprocess.run(["gh", "api", f"repos/{repo}/contents/{yol}", "-H", "Accept: application/vnd.github.raw"],
                                   capture_output=True, text=True, encoding="utf-8", errors="ignore", timeout=40)
                if r.returncode == 0 and r.stdout.strip() and not r.stdout.lstrip().startswith("["):
                    return f"(alt yol {alt} / {repo})" + chr(10) + r.stdout[:1400]
            return f"(alt yol {alt} / {repo})"
        if tur == "gh":
            r = subprocess.run(["gh", "api", f"repos/{ad}/readme", "-H", "Accept: application/vnd.github.raw"],
                               capture_output=True, text=True, encoding="utf-8", errors="ignore", timeout=40)
            return (r.stdout or "")[:1500]
        if tur == "npm":
            j = _json("https://registry.npmjs.org/" + urllib.parse.quote(ad, safe="@/")) or {}
            return f"{j.get('description', '')}\n{(j.get('readme') or '')[:1300]}"
        if tur == "pip":
            i = (_json(f"https://pypi.org/pypi/{ad}/json") or {}).get("info", {})
            return f"{i.get('summary', '')}\n{(i.get('description') or '')[:1300]}"
        if tur == "hf":
            j = _json("https://huggingface.co/api/models/" + ad) or {}
            return f"tags: {j.get('tags', [])[:10]} pipeline: {j.get('pipeline_tag')}"
    except Exception:
        pass
    return ""


def llm(istem, model):
    with sayac_kilit:
        if CAGRI["n"] >= CAGRI_TAVAN:
            return "TAVAN"
        CAGRI["n"] += 1
    return K.llm_claude(istem, model)


def ad_temiz(ad):
    t = re.sub(r"[^\w\s\-./@]", " ", ad).strip()
    return re.sub(r"\b(skills?|cli|plugin|mcp|tool)\b", "", t, flags=re.I).strip() or t


def aday_uret(x):
    ad, sinif = ad_temiz(x["kalem"]), x["sinif"]
    ozk = " ".join([w for w in re.findall(r"[A-Za-z]{5,}", x.get("ozellik", ""))][:3])
    ham = []
    for q in dict.fromkeys([ad, f"{ad} {ozk}".strip()]):
        ham += gh_ara(q)
    for f in (npm_ara, pypi_ara) if sinif != "MODEL" else ():
        ham += f(ad)
    if sinif == "MODEL":
        ham += hf_ara(ad)
    if sinif != "MODEL":
        ham += bilesen_ara(ad)
    if sinif in ("SKILL", "PAKET"):
        ham += gh_kod_ara(ad, re.sub(r"[^a-z0-9]+", "-", ad.lower()).strip("-"))
    red = {r.lower().partition(":")[2] or r.lower() for r in x.get("eski_kaynak", "").split("|") if r}
    out, gor = [], set()
    for a in ham:
        k = a["key"].lower()
        if k in gor or k.partition(":")[2] in red:
            continue
        gor.add(k)
        out.append(a)
    return out[:16]


def _yaklasik(kalem, key):
    n = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
    t = n(key.partition(":")[2].split("/")[-1])
    k = n(ad_temiz(kalem))
    return bool(t) and bool(k) and (t == k or t in k or k in t)


def _t(s):
    return s.strip().replace(chr(9), " ").replace(chr(10), " ")


# ---- WEB modu (1011 COZ7-3) ----
WEB = {"on": False}
KOL_WEB = KOL + ["maliyet_usd", "sure_s"]
REPO_URL = re.compile(r"https?://(www\.)?(github\.com|gitlab\.com|huggingface\.co|npmjs\.com|pypi\.org)/\S+", re.I)
WEB_SONUC = ("DOGRULANDI", "BILESEN", "API-MODEL", "HESAP", "UYGULAMA", "ZATEN-ADAY", "YOK")


def llm_web(istem, model):
    """claude -p, yalniz WebSearch/WebFetch, max-turns 4, json cikti. (metin, maliyet_usd) ya da (None|'TAVAN', 0)."""
    with sayac_kilit:
        if CAGRI["n"] >= CAGRI_TAVAN:
            return "TAVAN", 0.0
        CAGRI["n"] += 1
    a = [K.CLAUDE_EXE, "-p", "--model", model, "--max-turns", "4", "--output-format", "json", "--disable-slash-commands",
         "--allowedTools", "WebSearch,WebFetch", "--strict-mcp-config", "--mcp-config", str(R / "tmp/bos-mcp.json"),
         "--setting-sources=", "--no-session-persistence"]
    if model != "haiku":
        a[4:4] = ["--effort", "medium"]
    try:
        if K.ram_yuzde() >= K.RAM_TAVAN:
            ram_bekle()
    except Exception:
        pass
    try:
        r = subprocess.run(a, input=istem, capture_output=True, text=True, encoding="utf-8", errors="ignore",
                           timeout=300, creationflags=K.NW, cwd=str(R / "tmp"))
        j = json.loads(r.stdout or "{}")
        return (j.get("result") or "").strip() or None, float(j.get("total_cost_usd") or 0)
    except Exception:
        return None, 0.0


def _json_cikar(s):
    m = re.search(r"\{.*\}", s or "", re.S)
    try:
        return json.loads(m.group(0)) if m else None
    except Exception:
        return None


def yerel_birebir(kalem):
    """Web modunda yerel ZATEN yalniz slug birebir esitse (bulanik eslesme YASAK)."""
    k = _c(ad_temiz(kalem))
    for slug, yol in yerel_indeks().items():
        if k and _c(slug) == k and _c(slug) != "yok":
            return slug, yol
    return None


BULUT_MODEL = re.compile(r"\b(o[134](-mini|-pro)?|gemini|claude|grok|sora|veo|kling|runway|midjourney|dall-?e|elevenlabs|suno|udio)\b|gpt[-\s]?\d", re.I)


def on_suzgec(kalem, sinif):
    """Model cagrisi yok: bilinen bulut modeli (sinif MODEL) -> API-MODEL."""
    return sinif == "MODEL" and bool(BULUT_MODEL.search(kalem))


def web_isle(x):
    t0 = time.time()
    kalem, sinif = x["kalem"], x["sinif"]
    z = yerel_birebir(kalem)
    if z:
        return [kalem, sinif, "ZATEN", z[0], "0.9", "yerel indeks slug birebir: " + str(z[1]), "0", "0"]
    if on_suzgec(kalem, sinif):
        return [kalem, sinif, "API-MODEL", "", "0.85", "on-suzgec", "0", "0"]
    eski = x.get("eski_kaynak", "") or "(yok)"
    istem = (f"Kalem: '{kalem}' (sinif: {sinif}). Ozellik: {x.get('ozellik', '')[:250]}. Neden/kanit: {x.get('neden_kanit', '')[:250]}.\n"
             f"Eski reddedilmis kaynak ve gerekcesi: {eski} / {x.get('eski_not', '')[:200]}. Bu eski kaynagi ONERME.\n"
             "WebSearch/WebFetch ile arastir ve bu kalemin gercek kaynagini bul. Yalniz bir JSON nesnesi dondur: "
             '{"sonuc": "DOGRULANDI|BILESEN|API-MODEL|HESAP|UYGULAMA|ZATEN-ADAY|YOK", '
             '"kaynak": "gh:o/r[/alt/yol] | npm:ad | pip:ad | hf:o/m | url", "kanit_url": "...", "puan": 0.0-1.0 guven, "gerekce": "tek cumle"}. '
             "DOGRULANDI: aracin kendisi/resmi paketi. BILESEN: bir kutuphane/koleksiyonun alt parcasi. API-MODEL: yalniz bulut API'si. "
             "HESAP: giris/ucret isteyen SaaS. UYGULAMA: masaustu/eklenti. ZATEN-ADAY: bulundu ama kesin degil. YOK: bulunamadi. Emin degilsen YOK. En fazla 2 WebSearch ve 1 WebFetch kullan.")
    tut = 0.0
    h, c = llm_web(istem, "haiku")
    tut += c
    if h == "TAVAN":
        return None
    j = _json_cikar(h)
    if not j:
        return [kalem, sinif, "YOK", "", "0", "web: haiku yanit/JSON yok", f"{tut:.4f}", f"{time.time() - t0:.0f}"]
    sonuc = str(j.get("sonuc", "YOK")).strip().upper()
    kaynak, kurl, ger = _t(str(j.get("kaynak", "")))[:120], _t(str(j.get("kanit_url", "")))[:200], _t(str(j.get("gerekce", "")))[:160]
    if sonuc not in WEB_SONUC:
        sonuc = "YOK"
    try:
        hp = float(j.get("puan", 0))
    except (TypeError, ValueError):
        hp = 0.0
    if sonuc in ("DOGRULANDI", "BILESEN") and hp >= 0.9 and REPO_URL.match(kurl):
        return [kalem, sinif, sonuc, kaynak, f"{hp:.2f}", ("haiku yuksek puan+repo: " + ger + " | " + kurl)[:300], f"{tut:.4f}", f"{time.time() - t0:.0f}"]
    if sonuc in ("DOGRULANDI", "BILESEN"):
        s, c = llm_web(f"Kalem: '{kalem}' (sinif: {sinif}). Aday: {kaynak} (kanit: {kurl}).\nWebFetch ile repo/paket README'sini ac. "
                       "Bu aday bu kalemin kendisi mi (resmi repo/paket ya da koleksiyon icindeki ayni islevli parca)? "
                       "Ilk kelime EVET ya da HAYIR, sonra tek cumle gerekce.", "sonnet")
        tut += c
        if s == "TAVAN":
            return None
        if not (s and s.strip().upper().startswith("EVET")):
            sonuc = "ADAY"  # teyit yok
            ger = "teyitsiz: " + (_t(s)[:100] if s else "sonnet yanit yok") + " | " + ger
        else:
            ger = "sonnet teyit: " + _t(s)[:100]
    return [kalem, sinif, sonuc, kaynak, {"ADAY": "0.5", "YOK": "0"}.get(sonuc, "0.85"), (ger + " | " + kurl)[:300], f"{tut:.4f}", f"{time.time() - t0:.0f}"]


def isle(x):
    if WEB["on"]:
        return web_isle(x)
    kalem, sinif = x["kalem"], x["sinif"]
    if sinif in ("SKILL", "PAKET", "BILESEN"):
        z = yerel_ara(kalem)
        if z:
            return [kalem, sinif, "ZATEN", z[0], "0.9", "yerel indeks: " + str(z[1])]
    adaylar = aday_uret(x)
    denendi = "yerel-indeks, gh-repo, " + ("hf, " if sinif == "MODEL" else "npm, pypi, bilesen-agaclari, ") + ("gh-kod SKILL.md, " if sinif in ("SKILL", "PAKET") else "") + "kategori(API/HESAP/UYGULAMA) sorgusu"
    liste = "\n".join(f"- {a['key']} | {a['aciklama']}" for a in adaylar) or "(aday yok)"
    bilgi = f"{x.get('ozellik', '')} {x.get('neden_kanit', '')}".strip()[:300]
    h = llm(f"Videoda gecen arac/kalem: '{kalem}' (tur: {sinif}). Bilgi: {bilgi}\nnAday kaynaklar:\nn{liste}\nn\nn"
            "Soru: bu kalem icin hangisi dogru? Secenekler: (1) aday anahtari: aracin KENDISI, resmi paketi ya da bir kutuphane/koleksiyonun parcasi (alt yol 'gh:o/r#yol'); "
            "fork, awesome-listesi, alakasiz ya da benzer-isimli baska arac degil. (2) API-MODEL: yalniz bulut API'si olan, indirilemeyen model (Gemini/GPT/Claude/ElevenLabs vb.). "
            "(3) HESAP: giris/ucret isteyen SaaS. (4) UYGULAMA: masaustu/WordPress eklentisi/tarayici eklentisi. (5) YOK: hicbiri. "
            "Emin degilsen YOK. Tek satir yanit: aday anahtari, API-MODEL, HESAP, UYGULAMA ya da YOK.", "haiku")
    if h == "TAVAN" or not h:
        return None
    hu = h.strip().upper()
    kat = next((c for c in ("API-MODEL", "HESAP", "UYGULAMA") if hu.startswith(c)), None)
    if kat:
        s = llm(f"Kalem: '{kalem}' (tur: {sinif}). Bilgi: {bilgi}\nnIddia: bu kalem '{kat}' turundedir "
                "(API-MODEL: yalniz bulut API'si, indirilemez; HESAP: SaaS giris/ucret; UYGULAMA: masaustu/eklenti). "
                "Ilk kelime EVET ya da HAYIR. EVET ise formati: EVET | <hangi API anahtari/env, hesap ya da uygulama adi/turu> | <tek cumle>. Gercek ve tanidigin bir urun degilse HAYIR.", "sonnet")
        if s == "TAVAN" or not s:
            return None
        if s.strip().upper().startswith("EVET"):
            parca = [q.strip() for q in s.split("|")]
            kaynak = ("env:" + parca[1].split()[0]) if kat == "API-MODEL" and len(parca) > 1 and parca[1] else (parca[1] if len(parca) > 1 else "")
            return [kalem, sinif, kat, _t(kaynak)[:80], "0.8", "sonnet: " + _t(s)[:200]]
        return [kalem, sinif, "YOK", "", "0", f"denendi: {denendi}; haiku {kat}, sonnet reddetti: " + _t(s)[:120]]
    anahtarlar = {a["key"] for a in adaylar}
    m = next((a for a in sorted(anahtarlar, key=len, reverse=True) if a.lower() in h.lower()), None)
    if not m or hu.startswith("YOK"):
        return [kalem, sinif, "YOK", "", "0", f"denendi: {denendi}; {len(adaylar)} aday, haiku: uygun yok"]
    s = llm(f"Kalem: '{kalem}' (tur: {sinif}). Bilgi: {bilgi}\nnAday: {m}\nnREADME/meta:\nn{ozet_al(m)}\nn\nn"
            f"Soru: bu aday bu kalemin kendisi mi (resmi repo/paket ya da bir kutuphanenin icindeki ayni islevli parca)? "
            f"README/dosyada '{kalem}' adi ya da islevi gecmeli. Ilk kelime EVET ya da HAYIR, sonra tek cumle gerekce.", "sonnet")
    if s == "TAVAN" or not s:
        return None
    if s.strip().upper().startswith("EVET"):
        if "#" in m:
            return [kalem, sinif, "BILESEN", m, "0.85", "sonnet: " + _t(s)[:150]]
        yak = _yaklasik(kalem, m)
        return [kalem, sinif, "DOGRULANDI" if yak else "ADAY", m, "0.9" if yak else "0.7", "sonnet: " + _t(s)[:150]]
    return [kalem, sinif, "YOK", "", "0", f"denendi: {denendi}; sonnet reddetti ({m}): " + _t(s)[:120]]


def ram_bekle():
    for _ in range(90):
        try:
            if K.ram_yuzde() <= 88:
                return
        except Exception:
            return
        time.sleep(10)


def is_siniri():
    """RAM < %80: 6, %80-87: 5, %87-92: 2, > %92: 1 (her yeni kalemde)."""
    try:
        r = K.ram_yuzde()
    except Exception:
        return 2
    return 6 if r < 80 else 5 if r <= 87 else 2 if r <= 92 else 1


def calistir(kalemler, cikti, log=LOG, is_sayisi=5):
    bit = {x["kalem"] for x in okuT(cikti)} if cikti.exists() else set()
    if not cikti.exists():
        cikti.write_text("\t".join(KOL_WEB if WEB["on"] else KOL) + "\n", encoding="utf-8")
    ek = [x for x in kalemler if x["kalem"] not in bit]
    say = {"n": 0, "dur": False}
    kap = threading.Condition()
    aktif = {"n": 0}

    def bir(x):
        if say["dur"]:
            return
        ram_bekle()
        with kap:
            while aktif["n"] >= is_siniri():
                kap.wait(5)
            aktif["n"] += 1
        try:
            s = isle(x)
        finally:
            with kap:
                aktif["n"] -= 1
                kap.notify_all()
        if s is None:
            if CAGRI["n"] >= CAGRI_TAVAN:
                say["dur"] = True
            return
        with kilit:
            with open(cikti, "a", encoding="utf-8", newline="") as f:
                csv.writer(f, delimiter="\t", lineterminator="\n").writerow(s)
                f.flush()
            say["n"] += 1
            if say["n"] % 25 == 0:
                with open(log, "a", encoding="utf-8") as g:
                    g.write(f"{time.strftime('%H:%M:%S')} islendi {say['n']}/{len(ek)} claude_cagri {CAGRI['n']}\n")

    with ThreadPoolExecutor(6) as ex:
        list(ex.map(bir, ek))
    with open(log, "a", encoding="utf-8") as g:
        g.write(f"{time.strftime('%H:%M:%S')} BITTI islendi {say['n']}/{len(ek)} claude_cagri {CAGRI['n']}{' TAVAN-DURDU' if say['dur'] else ''}\n")
    return say


def girdi_oku(yol):
    """--girdi tsv (kalem/sinif sutunlari; varsa kaynak/not eski red olarak) -> hedef sozlukleri."""
    oz = {x["kalem"]: x.get("ozellik", "") for x in okuT(OZ)} if OZ.exists() else {}
    nk = {x["kalem"]: x.get("neden_kanit", "") for x in okuT(V2)} if V2.exists() else {}
    out, gor = [], set()
    for x in okuT(yol):
        k = x.get("kalem", "")
        if not k or k in gor:
            continue
        gor.add(k)
        out.append({"kalem": k, "sinif": x.get("sinif", ""), "eski_kaynak": x.get("kaynak", ""), "eski_not": x.get("not", ""),
                    "ozellik": oz.get(k, ""), "neden_kanit": nk.get(k, "")})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=0)
    ap.add_argument("--cikti", default=str(CIKTI))
    ap.add_argument("--web", action="store_true")
    ap.add_argument("--girdi", default="")
    a = ap.parse_args()
    WEB["on"] = a.web
    h = girdi_oku(Path(a.girdi)) if a.girdi else hedefler()
    if a.n:
        h = h[:: max(1, len(h) // a.n)][: a.n]  # esit aralikli ornek
    print("hedef", len(h))
    calistir(h, Path(a.cikti))


if __name__ == "__main__":
    main()
