"""kurulu_dogrula_1011.ad_indeksi() es zamanli cagri testi. 8 thread ayni anda cagirir.
Beklenen: os.walk tek tur (var olan kok sayisi kadar), tum thread'ler ayni len(indeks)'i gorur.
Kullanim: python -I tools/ad_indeksi_test_1011.py   (cikis kodu 0 = YESIL, 1 = KIRMIZI)"""
import os, shutil, sys, threading, time
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
import kurulu_dogrula_1011 as KD

TMP = TOOLS.parent / "tmp" / "ad-test"
shutil.rmtree(TMP, ignore_errors=True)
sahte = {"home/.claude/skills": "alfa", "home/.claude/plugins": "beta", "repo/skills": "gama"}
for rel, ad in sahte.items():
    d = TMP / rel / ad
    d.mkdir(parents=True)
    (d / "SKILL.md").write_text(f"---\nname: {ad}-skill\n---\n", encoding="utf-8")
(TMP / "repo" / "rapor").mkdir(parents=True)
KD.HOME, KD.R = TMP / "home", TMP / "repo"
KD._IX.clear()
KD._RG = None  # es zamanli testi os.walk yolunu sayar
if hasattr(KD, "_IX_TAMAM"): KD._IX_TAMAM = False

gercek_walk, sayac, kilit = os.walk, [0], threading.Lock()
def sayan_walk(*a, **k):
    with kilit: sayac[0] += 1
    time.sleep(0.05)  # yaris penceresini ac
    return gercek_walk(*a, **k)
os.walk = sayan_walk

N, bar, uzunluk = 8, threading.Barrier(8), []
def is_():
    bar.wait()
    ix = KD.ad_indeksi()
    uzunluk.append(len(ix))
ths = [threading.Thread(target=is_) for _ in range(N)]
[t.start() for t in ths]; [t.join() for t in ths]
os.walk = gercek_walk

beklenen_walk = len(sahte)
print(f"walk cagrisi={sayac[0]} (beklenen {beklenen_walk}); uzunluklar={sorted(uzunluk)}")
ok = sayac[0] == beklenen_walk and len(set(uzunluk)) == 1 and uzunluk[0] == 6 and len(uzunluk) == N
print("T1", "YESIL" if ok else "KIRMIZI")

# T2: 24 saatten eski onbellek (mtime ayni) -> yeniden kurulur
import json, time
def sifirla(): KD._IX.clear(); KD._IX_TAMAM = False
onb = KD.R / "rapor/ad-indeks-1011.json"
j = json.loads(onb.read_text(encoding="utf-8"))
j["ix"]["sahte-eski"] = "x"; j["olusturma"] = time.time() - 25 * 3600
onb.write_text(json.dumps(j), encoding="utf-8")
sifirla(); ix = KD.ad_indeksi()
ok2 = "sahte-eski" not in ix and len(ix) == 6
print("T2 eski onbellek yeniden kuruldu:", "YESIL" if ok2 else "KIRMIZI")
# taze onbellek (mtime ayni) -> kullanilir
j = json.loads(onb.read_text(encoding="utf-8")); j["ix"]["sahte-taze"] = "x"
onb.write_text(json.dumps(j), encoding="utf-8")
sifirla(); ok2b = "sahte-taze" in KD.ad_indeksi()
print("T2b taze onbellek kullanildi:", "YESIL" if ok2b else "KIRMIZI")

# T3: rg yolu ile os.walk yolu ayni indeksi verir
import shutil as _sh
ok3 = False
if _sh.which("rg"):
    onb.unlink(missing_ok=True)
    KD._RG = None; sifirla(); a = dict(KD.ad_indeksi()); onb.unlink(missing_ok=True)
    KD._RG = _sh.which("rg"); sifirla(); b = dict(KD.ad_indeksi())
    ok3 = a == b and len(a) == 6
    print("T3 rg == os.walk:", "YESIL" if ok3 else "KIRMIZI", len(a), len(b))
else:
    print("T3 rg yok: ATLANDI-KIRMIZI")
hepsi = ok and ok2 and ok2b and ok3
print("YESIL" if hepsi else "KIRMIZI")
sys.exit(0 if hepsi else 1)
