"""DENETIM-COZ7: kurulum-coz-7(.b) sonuclarindan 80 kalemlik bagimsiz denetim (sonnet + web)."""
import csv, collections, ctypes, json, os, random, re, subprocess, sys, threading
from concurrent.futures import ThreadPoolExecutor

sys.stdout.reconfigure(encoding="utf-8")
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(KOK, "docs", "video-tarama")
CIKTI = os.path.join(KOK, "rapor", "denetim-coz7.tsv")
RAPOR = os.path.join(KOK, "rapor", "denetim-coz7.txt")
N, MIN_TUR, SEED = 80, 6, 7
kilit = threading.Lock()


def yukle():
    s = {}
    for f in ("kurulum-coz-7.tsv", "kurulum-coz-7b.tsv"):
        with open(os.path.join(D, f), encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh, delimiter="\t"):
                if r.get("kalem"):
                    s[r["kalem"]] = r  # son satir kazanir
    return s


def orneklem(tum):
    rnd = random.Random(SEED)
    tur = collections.defaultdict(list)
    for r in tum.values():
        tur[r["sonuc"]].append(r)
    kalan = N - MIN_TUR * len(tur)
    toplam = len(tum)
    pay = {t: len(v) * kalan / toplam for t, v in tur.items()}
    say = {t: MIN_TUR + int(p) for t, p in pay.items()}
    for t in sorted(pay, key=lambda t: pay[t] - int(pay[t]), reverse=True):
        if sum(say.values()) >= N:
            break
        say[t] += 1
    sec = []
    for t in sorted(tur):
        v = sorted(tur[t], key=lambda r: r["kalem"])
        sec += rnd.sample(v, min(say[t], len(v)))
    return sec


def ram_yuzde():
    class M(ctypes.Structure):
        _fields_ = [("l", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [(f"x{i}", ctypes.c_ulonglong) for i in range(5)]
    m = M(); m.l = ctypes.sizeof(M)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.load


ISTEM = """Bagimsiz denetcisin. Asagidaki bir arac/kaynak siniflandirma sonucunu web aramasiyla dogrula.
Kalem: {kalem}
Sinif: {sinif}
Ozellik/neden kanit: {gerekce}
Bulunan sonuc: {sonuc}
Bulunan kaynak: {kaynak}

Sonuc turu anlami: DOGRULANDI=kaynakta var ve kuruldu/dogrulandi; BILESEN=baska bir seyin parcasi; API-MODEL=API/model olarak erisilir; HESAP=hesap/abonelik gerektirir; UYGULAMA=hazir uygulama; ZATEN/ZATEN-ADAY=yerelde zaten var/aday; ADAY=aday kaynak; YOK=bulunamadi.
Bu sonuc turu bu kalem icin DOGRU mu? Gerekirse WebSearch/WebFetch kullan.
Yanitin ILK satiri tam olarak su uc bicimden biri olsun:
DOGRU
YANLIS (dogrusu: <dogru sonuc turu ve kisa kaynak>)
BELIRSIZ
Sonraki satirda 1-2 cumle gerekce yaz."""


def tek(r):
    p = ISTEM.format(kalem=r["kalem"], sinif=r["sinif"], gerekce=r["gerekce"][:600], sonuc=r["sonuc"], kaynak=r["kaynak"][:300])
    env = {k: v for k, v in os.environ.items() if k != "ANTHROPIC_BASE_URL"}
    metin, hata = "", ""
    try:
        c = subprocess.run(
            ["claude", "-p", "--model", "sonnet", "--output-format", "json", "--allowedTools", "WebSearch,WebFetch", "--max-turns", "5"],
            input=p, capture_output=True, text=True, encoding="utf-8", timeout=420, env=env, cwd=KOK, shell=(os.name == "nt"),
        )
        try:
            metin = json.loads(c.stdout).get("result", "") or ""
        except Exception:
            metin = c.stdout
        hata = c.stderr[-200:]
    except Exception as e:
        hata = repr(e)[:200]
    m = re.search(r"^\W*(DOGRU|YANLIS|BELIRSIZ)\b(.*)", metin.strip(), re.M | re.I)
    hukum = m.group(1).upper() if m else "HATA"
    dogrusu = ""
    if m and hukum == "YANLIS":
        d = re.search(r"dogrusu:\s*([^)]*)", m.group(2), re.I)
        dogrusu = d.group(1).strip() if d else m.group(2).strip()
    gerekce = " ".join(metin.strip().splitlines()[1:])[:400] if m else (metin or hata)[:300]
    sat = [r["kalem"], r["sinif"], r["sonuc"], hukum, dogrusu, gerekce]
    with kilit:
        with open(CIKTI, "a", encoding="utf-8", newline="") as fh:
            csv.writer(fh, delimiter="\t").writerow([x.replace("\t", " ").replace("\n", " ") for x in sat])
    return sat


def ozet(satirlar):
    n = len(satirlar)
    c = collections.Counter(s[3] for s in satirlar)
    dogru, yanlis, bel, hata = c["DOGRU"], c["YANLIS"], c["BELIRSIZ"], c["HATA"]
    gecerli = dogru + yanlis
    out = [f"OZET {n} kalem: DOGRU {dogru} · YANLIS {yanlis} · BELIRSIZ {bel} · HATA {hata}"]
    out.append(f"dogruluk (BELIRSIZ haric): %{100*dogru/gecerli:.1f}" if gecerli else "dogruluk (BELIRSIZ haric): -")
    out.append(f"dogruluk (BELIRSIZ dahil): %{100*dogru/(gecerli+bel):.1f}" if gecerli + bel else "dogruluk (BELIRSIZ dahil): -")
    tur = collections.defaultdict(collections.Counter)
    for s in satirlar:
        tur[s[2]][s[3]] += 1
    out.append("tur basina (DOGRU/YANLIS/BELIRSIZ/HATA, dogruluk haric-BELIRSIZ):")
    for t in sorted(tur):
        k = tur[t]; g = k["DOGRU"] + k["YANLIS"]
        out.append(f"  {t}: {k['DOGRU']}/{k['YANLIS']}/{k['BELIRSIZ']}/{k['HATA']}  " + (f"%{100*k['DOGRU']/g:.0f}" if g else "-"))
    ys = [s for s in satirlar if s[3] == "YANLIS"]
    out.append(f"YANLIS ornekler ({len(ys)}) - kalem | sinif | verilen -> dogrusu:")
    for s in ys:
        out.append(f"  {s[0]} | {s[1]} | {s[2]} -> {s[4]}")
    if ys:
        gec = collections.Counter(s[2] for s in ys)
        out.append("YANLIS'in verilen sonuc dagilimi (ortak hata ipucu): " + str(dict(gec.most_common())))
    return "\n".join(out)


def main():
    sec = orneklem(yukle())
    if os.path.exists(CIKTI):
        os.remove(CIKTI)
    with open(CIKTI, "w", encoding="utf-8", newline="") as fh:
        csv.writer(fh, delimiter="\t").writerow(["kalem", "sinif", "sonuc", "hukum", "dogrusu", "gerekce"])
    isc = 2 if ram_yuzde() > 87 else 4
    with ThreadPoolExecutor(isc) as ex:
        satirlar = list(ex.map(tek, sec))
    with open(RAPOR, "a", encoding="utf-8") as fh:
        fh.write("\n" + ozet(satirlar) + "\n")


if __name__ == "__main__":
    main()
