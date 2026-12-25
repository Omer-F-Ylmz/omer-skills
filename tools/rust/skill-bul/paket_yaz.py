"""ccp-* aile paketlerini kısa biçime çevirir: tam liste references/dizin.md'ye taşınır, SKILL.md skill-bul aramasına yönlendirir.
python paket_yaz.py (yalnız sayar) · --uygula · --geri <yedek>. Paket yeniden uzun üretilirse tekrar koşulması yeter."""
import re, shutil, sys, time
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
S = Path.home() / ".claude/skills"
Y = Path(__file__).resolve().parents[3] / ".kos/skill-dongu/yedek"
GOVDE = """---
name: {ad}
description: "{n} skill'lik {aile} arşivi (bölüm {b}). Konuya uyan skill'i skill-bul ile arayıp bulur, okur, uygular."
---

# {ad} — {aile} arşivi

Alt skill'ler `~/.claude/skill-arsiv/` altında duruyor. Bölümler alfabetiktir, konuya göre değil: işe uyan skill başka bölümde olabilir, o yüzden listeyi okuma, ara:

```
skill-bul "<işin kısa Türkçe tarifi> <4-8 İngilizce anahtar sözcük: konu, eylem, araç adı>"
```

6.900 arşiv skill'inin tamamında arar, 12 aday ve yollarını verir (~50 ms). İşe uyan SKILL.md'yi Read ile aç ve uygula; betik ve kaynak yolları o skill'in kendi klasörüne göredir. Birden çoğu uyuyorsa birlikte kullan. Uygun aday yoksa eş anlamlılarla bir kez daha ara (`-n 25`), yine yoksa skill'siz devam et.

Bu bölümün tam listesi: `references/dizin.md` ({kb} KB; yalnız "bu pakette ne var" diye sorulunca).
"""


def main():
    a = sys.argv[1:]
    if "--geri" in a:
        for p in (Y / a[a.index("--geri") + 1]).glob("ccp-*/SKILL.md"):
            shutil.copy2(p, S / p.parent.name / "SKILL.md")
        print("geri alındı")
        return
    y = Y / ("paket-" + time.strftime("%Y%m%d-%H%M%S"))
    n = once = sonra = 0
    for p in sorted(S.glob("ccp-*/SKILL.md")):
        t = p.read_text(encoding="utf-8")
        alt = re.findall(r"^- \*\*(.+?)\*\*", t, re.M)
        if not alt:
            continue
        m = re.search(r"lik (.+?) paketi \(bölüm (\d+/\d+)\)", t)
        aile = m[1] if m else re.sub(r"^ccp-|-\d+$", "", p.parent.name)
        yeni = GOVDE.format(ad=p.parent.name, n=len(alt), aile=aile, b=m[2] if m else "1/1", kb=len(t.encode()) // 1024)
        n += 1
        once += len(t.encode())
        sonra += len(yeni.encode())
        if "--uygula" in a:
            (y / p.parent.name).mkdir(parents=True)
            shutil.copy2(p, y / p.parent.name / "SKILL.md")
            (p.parent / "references").mkdir(exist_ok=True)
            govde = t.split("\n---", 1)[1].lstrip("\n")
            (p.parent / "references/dizin.md").write_text(govde, encoding="utf-8", newline="\n")
            p.write_text(yeni, encoding="utf-8", newline="\n")
    print(n, "paket", once // 1024, "KB →", sonra // 1024, "KB", y.name if "--uygula" in a else "(kuru)")


main()
