"""GRED Sonnet incelemesi: guvenlik-red.tsv'de BELIRSIZ/RISK + FreeToken + obsidian-second-brain. Cikti rapor/guvenlik-red-sonnet.tsv."""
import csv, json, os, subprocess, sys, time
from pathlib import Path
R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R / "tools"))
import kurulum_d2 as K
import coz7 as C

GIRDI = R / "rapor/guvenlik-red.tsv"
CIKTI = R / "rapor/guvenlik-red-sonnet.tsv"
RAPOR = R / "rapor/guvenlik-red-1011.txt"
EK = {"FreeToken", "obsidian-second-brain"}
ISTEM = """Kurulum guvenlik incelemesi (salt okuma, bagimsiz). Kalem: {kalem}
Eski sebep: {eski}
Heuristik karar/kanit: {karar} | {kanit}
Gorev: kurulum betigini / eslesen satiri ve repoyu WebFetch/WebSearch ile oku (raw dosya, README). Kanit tutarsizsa gercek kaynagi bul.
Karar (tam biri): KURULABILIR (yanlis alarm: resmi/kendi kurucu, test/ornek anahtar, bos deger) | RISK (gercek sabit gizli ya da kotu niyetli indirme/calistirma; somut neden: hangi dosya:satir ne yapiyor) | BELIRSIZ (okuyamadin).
Yalniz tek JSON: {{"karar": "...", "gerekce": "dosya:satir ne yapiyor, <=300 karakter"}}"""


def t(s):
    return str(s).strip().replace("\t", " ").replace("\n", " ")


def sor(istem):
    a = [K.CLAUDE_EXE, "-p", "--model", "sonnet", "--output-format", "json", "--allowedTools", "WebFetch,WebSearch", "--max-turns", "5",
         "--disable-slash-commands", "--no-session-persistence"]
    env = {k: v for k, v in os.environ.items() if k != "ANTHROPIC_BASE_URL"}
    try:
        r = subprocess.run(a, input=istem, capture_output=True, text=True, encoding="utf-8", errors="ignore",
                           timeout=420, creationflags=K.NW, cwd=str(R / "tmp"), env=env)
        j = json.loads(r.stdout or "{}")
        return (j.get("result") or "").strip()
    except Exception:
        return ""


def main():
    (R / "tmp").mkdir(exist_ok=True)
    with open(GIRDI, encoding="utf-8", newline="") as f:
        rows = [x for x in csv.DictReader(f, delimiter="\t") if x["yeni_karar"] in ("BELIRSIZ", "RISK") or x["kalem"] in EK]
    bit = set()
    if CIKTI.exists():
        with open(CIKTI, encoding="utf-8", newline="") as f:
            bit = {x["kalem"] for x in csv.DictReader(f, delimiter="\t")}
    else:
        CIKTI.write_text("kalem\tkarar\tgerekce\n", encoding="utf-8")
    for x in rows:
        if x["kalem"] in bit:
            continue
        j = None
        for _ in range(2):
            j = C._json_cikar(sor(ISTEM.format(kalem=x["kalem"], eski=x["eski_sebep"], karar=x["yeni_karar"], kanit=x["kanit"][:400])))
            if j:
                break
        k = str((j or {}).get("karar", "")).strip().upper()
        k = k if k in ("KURULABILIR", "RISK", "BELIRSIZ") else "ARIZA"
        with open(CIKTI, "a", encoding="utf-8", newline="") as f:
            csv.writer(f, delimiter="\t", lineterminator="\n").writerow([x["kalem"], k, t((j or {}).get("gerekce", "yanit/JSON yok"))[:400]])
    with open(CIKTI, encoding="utf-8", newline="") as f:
        sn = list(csv.DictReader(f, delimiter="\t"))
    say = {}
    for x in sn:
        say[x["karar"]] = say.get(x["karar"], 0) + 1
    with open(RAPOR, "a", encoding="utf-8") as g:
        g.write(f"{time.strftime('%H:%M:%S')} GRED-SONNET BITTI kalem {len(sn)}/{len(rows)} {say}\n")


if __name__ == "__main__":
    main()
