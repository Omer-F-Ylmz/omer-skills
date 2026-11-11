"""FAZ3 kuyruk2: rapor/faz3-kalemler.tsv'den (faz3_sinif.py ciktisi) coz7 --girdi kuyrugu. Yalniz okuma/yazma rapor/'a."""
import csv, re, sys

sys.stdout.reconfigure(encoding="utf-8")
SRC, OUT = "rapor/faz3-kalemler.tsv", "rapor/faz3-kuyruk2.tsv"
SILINMIS = re.compile(r"eri[sş]ilemedi|silinmi[sş]|404 Not Found|not found", re.I)  # faz3_sinif.py HATA_TUR[0]
YOL_YOK = ("KURULUM-YOLU-YOK", "KURULUM-YOLU-ELLE")
rows = list(csv.DictReader(open(SRC, encoding="utf-8", newline=""), delimiter="\t"))
sec, sayi = [], {"HATA-silinmis": 0, "SKILL-DEGIL": 0, "YOL-YOK-skill": 0}
for x in rows:
    d = x["durum"]
    if d == "HATA" and SILINMIS.search(x["not"]):
        g = "HATA-silinmis"
    elif d == "SKILL-DEGIL":
        g = "SKILL-DEGIL"
    elif d in YOL_YOK and re.search("skill", f"{x['kalem']} {x['kaynak']} {x['not']}", re.I):
        g = "YOL-YOK-skill"
    else:
        continue
    sayi[g] += 1
    sec.append(x)
with open(OUT, "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, delimiter="\t", lineterminator="\n")
    w.writerow(["kalem", "sinif", "durum", "kaynak", "not"])
    for x in sec:
        w.writerow([x["kalem"], x["sinif"], x["durum"], x["kaynak"], x["not"]])
print(len(sec), sayi)
