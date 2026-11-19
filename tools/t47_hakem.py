"""TUR 47 hakem: Gemini flash vision ile kare puanlama (en fazla 3 cagri). Anahtar yazdirilmaz."""
import base64, json, os, sys, urllib.request, urllib.error

KEY = os.environ.get("GEMINI_API_KEY")
if not KEY:
    sys.exit("GEMINI_API_KEY yok")
R = r"C:\Projeler\omer-skills\rapor\hiz-h3"
ISTEM = ("Sert bir 3B/CGI gorsel hakemisin. Verilen kare(ler) fotogercek bir urun videosundan. "
         "Omer olcegi: iyi bir CGI urun karesi 50-55/100, fotogercek cekim 90+. Kenar, kumas dokusu, isik, "
         "zemine oturma ve CGI hissine bak. Yalnizca tek satir yaz: 'PUAN=<0-100>; <en buyuk kusur>'.")


def sor(model, yollar, konu):
    parts = [{"text": ISTEM + " Konu: " + konu}]
    for y in yollar:
        parts.append({"inline_data": {"mime_type": "image/jpeg" if y.endswith("jpg") else "image/png",
                                      "data": base64.b64encode(open(y, "rb").read()).decode()}})
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    req = urllib.request.Request(url, json.dumps({"contents": [{"parts": parts}]}).encode(),
                                 {"Content-Type": "application/json", "x-goog-api-key": KEY})
    try:
        with urllib.request.urlopen(req, timeout=280) as r:
            j = json.load(r)
        return j["candidates"][0]["content"]["parts"][0]["text"].strip()
    except urllib.error.HTTPError as e:
        return f"HATA {e.code}: {e.read().decode()[:300].replace(KEY, '***')}"
    except (TimeoutError, OSError) as e:
        return f"HATA zaman asimi/ag: {type(e).__name__}"


model = sys.argv[1] if len(sys.argv) > 1 else "gemini-2.5-flash"
out = []
out.append("kravat 3 kare (1s,5s,8s): " + sor(model, [f"{R}\\t47\\kr_{t}.jpg" for t in (1, 5, 8)], "ipek kravat, 10 sn salinimli turntable"))
out.append("altin 1 kare: " + sor(model, [f"{R}\\t42_altin2\\k_0120.png"], "altin kol dugmesi, stüdyo render"))
txt = "\n".join(out)
open(f"{R}\\t47\\hakem.txt", "w", encoding="utf-8").write(f"model={model}\n{txt}\n")
print(txt)
