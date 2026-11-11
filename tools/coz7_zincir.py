"""COZ7 zinciri: ana kosu (--web, kurulum-coz-7.tsv) bitince ayni surecte kuyruk2 (--girdi, kurulum-coz-7b.tsv).
Her faz sonunda rapor/coz7.log'a 'FAZ BITTI' satiri. Devam modu: yazilmis kalemler atlanir."""
import sys, time
from pathlib import Path
R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R / "tools"))
import coz7

V = R / "docs/video-tarama"
FAZLAR = [("ana", None, V / "kurulum-coz-7.tsv"), ("kuyruk2", R / "rapor/faz3-kuyruk2.tsv", V / "kurulum-coz-7b.tsv")]


def main():
    coz7.WEB["on"] = True
    for ad, girdi, cikti in FAZLAR:
        h = coz7.girdi_oku(girdi) if girdi else coz7.hedefler()
        s = coz7.calistir(h, cikti)
        with open(coz7.LOG, "a", encoding="utf-8") as g:
            g.write(f"{time.strftime('%H:%M:%S')} FAZ BITTI {ad} islendi {s['n']}/{len(h)} cikti {cikti.name}\n")
        if s["dur"]:
            break


if __name__ == "__main__":
    main()
