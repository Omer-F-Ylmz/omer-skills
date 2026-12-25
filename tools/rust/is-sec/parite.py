import json, subprocess, sys, time
from pathlib import Path

KOK = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(KOK / "tools"))
import is_sec  # noqa: E402
import katalog_ara  # noqa: E402

EXE = Path(sys.argv[1]) if len(sys.argv) > 1 else KOK / ".kos/is-sec-target/release/is-sec.exe"
EK = ["kahve sitesi için landing sayfası", "IĞDIR İLİNDE ŞÜPHELİ SÖZLEŞME İNCELE", "A/B testi örneklem büyüklüğü", "a", "ile ve için", "",
      "blender'da anime karakterin saçını modelle", "UI yavaş, performans sorunu", "ffmpeg ile altyazı göm", "TASARIM denetimi", "Uİ düzelt",
      "Roblox pet oyununda yumurta açma animasyonu", "asp.net core web api jwt oturum hatası", "müşteriye PDF teklif hazırla", "c# n+1 sorgu",
      "sızmış anahtar geçmişte mi tara", "日本語 サイト", "emoji 🎉 parti sitesi", "x" * 400, "video ses temizle; müzik ekle (kısa)"]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    es = [[k, v] for k, v in katalog_ara.ES.items()]
    if json.loads((Path(__file__).parent / "src/es.json").read_text(encoding="utf-8")) != es:
        print("FARK: es.json, katalog_ara.ES ile aynı değil")
        return 1
    altin = [json.loads(s)["is"] for s in (KOK / "docs/katalog/altin.jsonl").read_text(encoding="utf-8").splitlines() if s.strip()]
    fark, py, rs = 0, [], []
    for q in dict.fromkeys(altin + EK):
        is_sec._KS.clear()
        t = time.perf_counter()
        b = {"cekirdek": is_sec.CEKIRDEK, **is_sec.sec(q)}
        m = is_sec.sec_mcp(q)
        py.append(time.perf_counter() - t)
        t = time.perf_counter()
        r = subprocess.run([str(EXE), q, "--json"], capture_output=True)
        rs.append(time.perf_counter() - t)
        y = subprocess.run([str(EXE), q, "--yalniz-mcp", "4"], capture_output=True).stdout.decode("utf-8").split()
        ayni = r.stdout.decode("utf-8").rstrip("\n") == json.dumps(b, ensure_ascii=False, indent=1) and y == " ".join(m).split()
        if not ayni:
            fark += 1
            d = json.loads(r.stdout or b"{}")
            print("FARK", repr(q[:60]), [k for k in b if b[k] != d.get(k)], "" if y == m else (y, m))
    print(f"{len(py)} sorgu · fark {fark} · python ort {sum(py) / len(py):.3f} sn · rust ort {sum(rs) / len(rs):.3f} sn")
    return int(fark > 0)


if __name__ == "__main__":
    sys.exit(main())
