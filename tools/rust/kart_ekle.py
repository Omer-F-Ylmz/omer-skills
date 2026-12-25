import json
from pathlib import Path
K = Path(__file__).resolve().parents[2] / "docs/arac-kart/kart.jsonl"
YENI = [
    ("skill-bul", "6.900 arşiv skill'inde Rust BM25 araması; aday adı, açıklaması ve SKILL.md yolu", "Listede olmayan bir iş için skill gerektiğinde, ccp-* paketi çağrılınca", 'skill-bul "<TR tarif + 4-8 İngilizce anahtar>" [-n 12]', "tools/rust/skill-bul", "60 istekte @8 47, @12 52; eski paket yolu 6 (tek paket), 12 (üç paket)"),
    ("mcp-tembel", "MCP sunucusunu ilk çağrıda açan Rust vekil; araç listesi önbellekten, boşta kapanır", "Yeni stdio MCP eklerken, RAM ya da açılış yavaşlığında", "mcp-tembel --ad <ad> --bos <sn> -- <komut>; toplu: tools/rust/mcp-tembel/kur.py", "tools/rust/mcp-tembel", "16 sunucu 6,0 GB → 32 MB, açılış 0,1-42 sn → 0,02 sn"),
    ("is-sec", "İş metnine göre skill/ajan/MCP/CLI seçici (is_sec.py'nin Rust ikizi)", "Ajan açılışında MCP seçimi, iş başında araç kümesi", 'is-sec "<iş>" [--json|--mcp|--yalniz-mcp n]', "tools/rust/is-sec", "50 sorguda sonuç aynı; 2,57 → 0,17 sn"),
    ("skill-dongu", "Skill'i ölçerek yenileyen döngü: iki sınav, yeniden yazım, kör hakem, kapı, yedekli kurulum", "Eskiyen ya da şişen skill yenilenecekse", "python .kos/skill-dongu/oto.py --arka --ad <skill,...>", ".kos/skill-dongu", "kaybeden kurulmaz"),
]
s = [x for x in K.read_text(encoding="utf-8").splitlines() if x.strip()]
var = {json.loads(x)["ad"] for x in s}
ek = [json.dumps({"ad": a, "tur": "cli", "ne": n, "ne_zaman": z, "degil": "-", "gc": "metin", "cagri": c, "birlikte": [], "esdeger": [], "maliyet": "yerel", "guven": "bizim", "surum": "0.1.0", "hash": "", "yol": y, "tetik": "skill mcp arama ram token", "ba": o, "gecmis": {}, "ders": [], "etiket": ""}, ensure_ascii=False) for a, n, z, c, y, o in YENI if a not in var]
if ek:
    K.write_text("\n".join(s + ek) + "\n", encoding="utf-8", newline="\n")
print("eklenen", len(ek), "toplam", len(s) + len(ek))
