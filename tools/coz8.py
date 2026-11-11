"""COZ8 (1011): coz7 sonuclarinda YOK/ZATEN-ADAY/ADAY/ariza/yalniz-slug-birebir ZATEN kalemlerini Sonnet+web ile yeniden coz.
Kullanim: python -I tools/coz8.py [--cikti yol] [--girdi tsv] [--kalem-listesi tsv] [--n N]. Devam ettirilebilir; tavan $150."""
import argparse, csv, json, re, subprocess, sys, threading, time, os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R / "tools"))
import kurulum_d2 as K
import coz7 as C

V = R / "docs/video-tarama"
CIKTI = V / "kurulum-coz-8.tsv"
LOG = R / "rapor/coz8.log"
KOL = ["kalem", "sinif", "sonuc", "kaynak", "puan", "gerekce", "maliyet_usd", "sure_s"]
TURLER = ("DOGRULANDI", "BILESEN", "ADAY", "UYGULAMA", "HESAP", "API-MODEL", "KAPANDI", "ZATEN", "YOK")
TAVAN_USD = 150.0
toplam = {"usd": 0.0}
kilit = threading.Lock()

ISTEM = """Bagimsiz, titiz bir arastirmacisin. Videoda gecen bir kalemin GERCEK kaynagini WebSearch/WebFetch ile bul ve tur ver.
Kalem: {kalem}
Sinif: {sinif}
Ozellik: {ozellik}
Neden/kanit: {neden}
Video: {video}
Onceki (zayif) sonuc: {onceki}

Tur tanimlari (tam olarak biri):
- DOGRULANDI: aracin kendisi icin resmi, ayri bir kaynak (repo/paket/sayfa) var ve README/sayfa ile teyit ettin.
- BILESEN: baska bir paketin/aracin/kutuphanenin parcasi (Claude Code dahili araci/ayari/ortam degiskeni, font koleksiyonu, skill koleksiyonu icindeki skill vb.). kaynak = ust paket + alt yol.
- ADAY: ayri bir kaynak var ama teyit edemedin.
- UYGULAMA: masaustu/mobil/tarayici uygulamasi ya da eklentisi.
- HESAP: giris/abonelik/ucret isteyen SaaS.
- API-MODEL: yalniz bulut API'si olarak erisilen model.
- KAPANDI: urun/API kapatilmis ya da kullanimdan kalkmis.
- ZATEN: yalniz yerel bir skill'in SKILL.md description'i kalemin islevini karsiliyorsa; kaynak = o skill'in yolu.
- YOK: yalniz tum aramalar bos ciktiysa; denenen sorgulari gerekceye yaz.
Ek kurallar:
- Kalem bir modelse (Claude/Gemini/Owkin vb. bulut veya HF modeli) ve API/model sayfasiyla erisiliyorsa API-MODEL ver; BILESEN verme.
- Ayri bir GitHub reposu/paketi bulduysan (adi birebir veya cok yakin) ve teyit edemediysen ADAY ver, YOK verme; YOK yalniz hicbir aday yoksa.
- BILESEN yalniz kalem gercekten bir ust paketin icindeki parca ise; kalemin kendi ayri reposu varsa ADAY/DOGRULANDI.
- Urunun kendi web/mobil arayuzu varsa HESAP/UYGULAMA ver, ama ayri acik kaynak repo da varsa ADAY'i tercih et ve kaynakta ikisini de yaz.
Yalniz tek bir JSON nesnesi dondur:
{{"sonuc": "<tur>", "kaynak": "gh:o/r[#alt/yol] | npm:ad | pip:ad | hf:o/m | url | yerel yol", "kanit_url": "...", "puan": 0.0-1.0, "gerekce": "1-2 cumle"}}"""


def _t(s):
    return str(s).strip().replace("\t", " ").replace("\n", " ")


def sonnet(istem):
    a = [K.CLAUDE_EXE, "-p", "--model", "sonnet", "--output-format", "json", "--max-turns", "6", "--disable-slash-commands",
         "--allowedTools", "WebSearch,WebFetch", "--strict-mcp-config", "--mcp-config", str(R / "tmp/bos-mcp.json"),
         "--setting-sources=", "--no-session-persistence"]
    env = {k: v for k, v in os.environ.items() if k != "ANTHROPIC_BASE_URL"}
    try:
        if K.ram_yuzde() >= K.RAM_TAVAN:
            C.ram_bekle()
    except Exception:
        pass
    try:
        r = subprocess.run(a, input=istem, capture_output=True, text=True, encoding="utf-8", errors="ignore",
                           timeout=420, creationflags=K.NW, cwd=str(R / "tmp"), env=env)
        j = json.loads(r.stdout or "{}")
        return (j.get("result") or "").strip(), float(j.get("total_cost_usd") or 0)
    except Exception:
        return "", 0.0


def coz(x):
    t0, tut = time.time(), 0.0
    istem = ISTEM.format(kalem=x["kalem"], sinif=x["sinif"], ozellik=x.get("ozellik", "")[:300], neden=x.get("neden_kanit", "")[:300],
                         video=x.get("video", "")[:60], onceki=(x.get("onceki", ""))[:300])
    j = None
    for _ in range(2):
        m, c = sonnet(istem)
        tut += c
        j = C._json_cikar(m)
        if j:
            break
    sure = f"{time.time() - t0:.0f}"
    if not j:
        return [x["kalem"], x["sinif"], "ARIZA", "", "0", "sonnet yanit/JSON yok (2 deneme)", f"{tut:.4f}", sure]
    s = str(j.get("sonuc", "")).strip().upper()
    if s not in TURLER:
        s = "ARIZA"
    try:
        p = float(j.get("puan", 0))
    except (TypeError, ValueError):
        p = 0.0
    return [x["kalem"], x["sinif"], s, _t(j.get("kaynak", ""))[:160], f"{p:.2f}",
            (_t(j.get("gerekce", ""))[:300] + " | " + _t(j.get("kanit_url", ""))[:150]), f"{tut:.4f}", sure]


def girdi():
    d = {}
    for f in ("kurulum-coz-7.tsv", "kurulum-coz-7b.tsv"):
        for x in C.okuT(V / f):
            d[x["kalem"]] = x
    oz = {x["kalem"]: x.get("ozellik", "") for x in C.okuT(C.OZ)}
    nk = {x["kalem"]: x for x in C.okuT(C.V2)}
    out = []
    for k, x in d.items():
        s, g = x["sonuc"], x.get("gerekce", "")
        if s in ("YOK", "ZATEN-ADAY", "ADAY") or "haiku yanit/JSON yok" in g or (s == "ZATEN" and g.startswith("yerel indeks slug birebir")):
            n = nk.get(k, {})
            out.append({"kalem": k, "sinif": x["sinif"], "ozellik": oz.get(k, ""), "neden_kanit": n.get("neden_kanit", ""),
                        "video": n.get("kaynak_video_idleri", ""), "onceki": f"{s} {x.get('kaynak', '')} {g[:200]}"})
    return out


BAKIM_NOT = "repo arsivlenmis/tasinmis olabilir: guncel resmi konum (monorepo, yeni org, fork) ya da halef proje bul; arsiv repo calisiyorsa ADAY olarak ver"


def girdi_tsv(yol):
    oz = {x["kalem"]: x.get("ozellik", "") for x in C.okuT(C.OZ)}
    nk = {x["kalem"]: x for x in C.okuT(C.V2)}
    return [{"kalem": x["kalem"], "sinif": x.get("sinif", ""), "ozellik": oz.get(x["kalem"], ""),
             "neden_kanit": nk.get(x["kalem"], {}).get("neden_kanit", ""), "video": nk.get(x["kalem"], {}).get("kaynak_video_idleri", ""),
             "onceki": BAKIM_NOT} for x in C.okuT(yol)]


def calistir(h, cikti):
    bit = {x["kalem"] for x in C.okuT(cikti)} if cikti.exists() else set()
    if not cikti.exists():
        cikti.write_text("\t".join(KOL) + "\n", encoding="utf-8")
    else:
        toplam["usd"] = sum(float(x.get("maliyet_usd") or 0) for x in C.okuT(cikti))
    ek = [x for x in h if x["kalem"] not in bit]
    say = {"n": 0, "dur": False}
    kap, aktif = threading.Condition(), {"n": 0}

    def sinir():
        try:
            r = K.ram_yuzde()
        except Exception:
            return 2
        return 5 if r < 80 else 4 if r <= 87 else 2 if r <= 92 else 1

    def bir(x):
        if say["dur"]:
            return
        with kap:
            while aktif["n"] >= sinir():
                kap.wait(5)
            aktif["n"] += 1
        try:
            s = coz(x)
        finally:
            with kap:
                aktif["n"] -= 1
                kap.notify_all()
        with kilit:
            with open(cikti, "a", encoding="utf-8", newline="") as f:
                csv.writer(f, delimiter="\t", lineterminator="\n").writerow(s)
            toplam["usd"] += float(s[6])
            say["n"] += 1
            if toplam["usd"] >= TAVAN_USD:
                say["dur"] = True
            if say["n"] % 25 == 0 or say["dur"]:
                with open(LOG, "a", encoding="utf-8") as g:
                    g.write(f"{time.strftime('%H:%M:%S')} islendi {say['n']}/{len(ek)} toplam_usd {toplam['usd']:.2f}{' TAVAN-DURDU' if say['dur'] else ''}\n")

    with ThreadPoolExecutor(5) as ex:
        list(ex.map(bir, ek))
    with open(LOG, "a", encoding="utf-8") as g:
        g.write(f"{time.strftime('%H:%M:%S')} BITTI islendi {say['n']}/{len(ek)} toplam_usd {toplam['usd']:.2f}\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cikti", default=str(CIKTI))
    ap.add_argument("--girdi", default="", help="kalem,sinif tsv: coz7 sonuclari yerine dogrudan bu kalemler (arsiv/tasinmis notu eklenir)")
    ap.add_argument("--liste", default="", help="yalniz bu tsv'deki kalemler (kalem sutunu)")
    a = ap.parse_args()
    h = girdi()
    if a.liste:
        iz = {x["kalem"] for x in C.okuT(Path(a.liste))}
        h = [x for x in h if x["kalem"] in iz]
    print("girdi", len(h))
    calistir(h, Path(a.cikti))


if __name__ == "__main__":
    main()
