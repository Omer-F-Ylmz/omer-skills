"""EK-5: ilk kareyi stuedyo sahnesine hazirla (RMBG-2.0 maske + koyu stuedyo zemin + parlak zemin yansimasi).
  python tools/ilk_kare_studyo.py <giris-gorsel> <cikis.png>
Kendi ComfyUI'sini (port 8188) acip kapatir; 8188 aciksa cikar. Venv python ile calistir.
"""
import json, os, subprocess, sys, time, urllib.request, uuid, shutil
import numpy as np
from PIL import Image, ImageFilter
import psutil

CUI = r"C:\AI\ComfyUI"; PY = CUI + r"\.venv\Scripts\python.exe"; U = "http://127.0.0.1:8188"
LOG = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "rapor", "hiz-h3", "ilk_kare.log")


def acik():
    try: urllib.request.urlopen(U + "/system_stats", timeout=3); return True
    except Exception: return False


def maske(src, ad):
    inp = os.path.join(CUI, "input", ad + "_src.png"); Image.open(src).convert("RGB").save(inp)
    g = {"1": {"class_type": "LoadImage", "inputs": {"image": ad + "_src.png"}},
         "2": {"class_type": "RMBG", "inputs": {"image": ["1", 0], "model": "RMBG-2.0", "process_res": 1024, "sensitivity": 1.0, "mask_blur": 0, "mask_offset": 0, "invert_output": False, "refine_foreground": False, "unload_model": True, "background": "Alpha", "background_color": "#222222"}},
         "3": {"class_type": "SaveImage", "inputs": {"images": ["2", 2], "filename_prefix": "ilkkare/" + ad + "_mask"}}}
    r = urllib.request.Request(U + "/prompt", json.dumps({"prompt": g, "client_id": uuid.uuid4().hex}).encode(), {"Content-Type": "application/json"})
    pid = json.load(urllib.request.urlopen(r))["prompt_id"]
    for _ in range(180):
        h = json.load(urllib.request.urlopen(f"{U}/history/{pid}"))
        if pid in h and h[pid].get("status", {}).get("status_str") == "error": raise SystemExit("RMBG hata, log: " + LOG)
        if pid in h and h[pid].get("outputs"):
            im = h[pid]["outputs"]["3"]["images"][0]
            return os.path.join(CUI, "output", im["subfolder"], im["filename"])
        time.sleep(1)
    raise SystemExit("RMBG zaman asimi")


def stuedyo(src, mask, cikis):
    im = Image.open(src).convert("RGB"); w, h = im.size
    m = Image.open(mask).convert("L").resize((w, h)).filter(ImageFilter.GaussianBlur(1.2))
    ys, xs = np.mgrid[0:h, 0:w]
    cx, cy = w / 2, h * 0.38
    d = np.sqrt(((xs - cx) / (w * 0.75)) ** 2 + ((ys - cy) / (h * 0.62)) ** 2)
    spot = np.clip(1 - d, 0, 1) ** 1.6
    bg = np.zeros((h, w, 3), np.float32)
    bg[:] = (10, 9, 8)
    bg += spot[..., None] * np.array([70, 52, 30], np.float32)  # sicak spot
    bg = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8))
    # nesne bbox -> alt kenardan parlak zemin yansimasi
    a = np.array(m); ys_, xs_ = np.where(a > 128)
    if len(ys_):
        y1 = ys_.max(); y0 = ys_.min(); hh = y1 - y0
        fl = Image.new("RGB", (w, h - y1 - 1), (0, 0, 0)) if y1 + 1 < h else None
        if fl is not None:
            ref = im.crop((0, max(0, y1 - (h - y1)), w, y1 + 1)).transpose(Image.FLIP_TOP_BOTTOM)
            rm = m.crop((0, max(0, y1 - (h - y1)), w, y1 + 1)).transpose(Image.FLIP_TOP_BOTTOM)
            fade = np.linspace(0.35, 0, ref.size[1], dtype=np.float32)[:, None]
            rm = Image.fromarray((np.array(rm).astype(np.float32) * fade).astype(np.uint8))
            bg.paste(ref, (0, y1 + 1), rm)
    bg.paste(im, (0, 0), m)
    bg.save(cikis)
    return cikis


if __name__ == "__main__":
    src, out = sys.argv[1], sys.argv[2]
    p = None
    if not acik():
        p = subprocess.Popen([PY, "main.py", "--listen", "127.0.0.1", "--port", "8188", "--disable-auto-launch", "--lowvram", "--disable-pinned-memory"],
                             cwd=CUI, stdout=open(LOG, "w", encoding="utf-8"), stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, creationflags=0x08000000,
                             env={**os.environ, "PYTHONIOENCODING": "utf-8"})
        t = time.time()
        while not acik():
            if time.time() - t > 300: raise SystemExit("sunucu acilmadi")
            time.sleep(2)
    try:
        mk = maske(src, os.path.splitext(os.path.basename(out))[0])
        print(stuedyo(src, mk, out))
    finally:
        if p:
            pr = psutil.Process(p.pid)
            for c in pr.children(recursive=True): c.kill()
            pr.kill()
