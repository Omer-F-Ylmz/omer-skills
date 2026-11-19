"""Uc giris yolu, tek komut -> TRELLIS.2 3D (glb).
  python tools/gorsel_yazi_3d.py <gorsel> "<metin>"   foto + yazi -> FLUX.2 klein duzenleme -> 3D
  python tools/gorsel_yazi_3d.py <gorsel>             foto -> 3D (FLUX atlanir)
  python tools/gorsel_yazi_3d.py yalniz "<metin>"     yalniz yazi -> FLUX.2 klein uretim -> 3D
Secenekler: --ad <ad> --seed N --t2 "<olc_t2 argumanlari>" --sadece-gorsel (3D'siz, yalniz FLUX ciktisi)
Adimlar: ComfyUI ana (8188) kendi surecimiz acilir, FLUX isi bitince kapanir (VRAM); sonra tools/olc_t2.py 8190'da 3D'yi kosar.
Cikti: C:\\AI\\ComfyUI-T2\\input\\<ad>.png (hazirlanan gorsel) + rapor/hiz-t2/sonuc.tsv satiri + 4 aci render.
"""
import argparse, json, os, shutil, subprocess, sys, time, urllib.request, urllib.error, uuid

ROOT = r"C:\Projeler\omer-skills"
CUI = r"C:\AI\ComfyUI"
PYM = os.path.join(CUI, ".venv", "Scripts", "python.exe")
PYT = r"C:\AI\venv-t2\Scripts\python.exe"
T2IN = r"C:\AI\ComfyUI-T2\input"
PORT = 8188
U = f"http://127.0.0.1:{PORT}"
# PROMPT-1: klein distilled CFG=1 -> negatif istem tamamen atilir; "no X" yazmak X'i cagirir. Hepsi olumlu, ozne once.
ON = ("Studio product photograph for 3D reconstruction. The object stands alone, centered, "
      "occupying about three quarters of the frame with clear margin on every side, seen in three-quarter view from slightly above. "
      "Clean uniform light grey seamless backdrop, evenly lit and spotless. Large soft diffused key light with gentle fill, "
      "neutral 5500K white balance, true-to-life accurate colors, balanced exposure with detail in highlights and shadows, "
      "shadowless backdrop with only a faint soft contact shadow under the object. Tack-sharp focus across the whole object, crisp clean edges, "
      "fine physically accurate surface texture and material detail, smooth clean geometry, plain unmarked surfaces. "
      "Shot on a 100mm macro lens at f/11, high resolution.")


def api(yol, veri=None, t=30):
    r = urllib.request.Request(U + yol, data=None if veri is None else json.dumps(veri).encode(), headers={"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(r, timeout=t))


def acik():
    try:
        urllib.request.urlopen(U + "/system_stats", timeout=3); return True
    except urllib.error.HTTPError:
        return True
    except Exception:
        return False


def graf(metin, seed, ref=None):
    g = {
        "1": {"class_type": "UnetLoaderGGUF", "inputs": {"unet_name": "flux-2-klein-9b-Q5_K_M.gguf"}},
        "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen_3_8b_fp8mixed.safetensors", "type": "flux2", "device": "default"}},
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": "flux2-vae.safetensors"}},
        "4": {"class_type": "CLIPTextEncode", "inputs": {"text": metin, "clip": ["2", 0]}},
        "5": {"class_type": "CLIPTextEncode", "inputs": {"text": "", "clip": ["2", 0]}},
        "7": {"class_type": "EmptyFlux2LatentImage", "inputs": {"width": 1024, "height": 1024, "batch_size": 1}},
        "8": {"class_type": "Flux2Scheduler", "inputs": {"steps": 4, "width": 1024, "height": 1024}},
        "9": {"class_type": "KSamplerSelect", "inputs": {"sampler_name": "euler"}},
        "10": {"class_type": "RandomNoise", "inputs": {"noise_seed": seed}},
        "12": {"class_type": "VAEDecode", "inputs": {"samples": ["13", 0], "vae": ["3", 0]}},
        "14": {"class_type": "SaveImage", "inputs": {"images": ["12", 0], "filename_prefix": "gy3d/gorsel"}},
    }
    pos, neg, lat = ["4", 0], ["5", 0], ["7", 0]
    if ref:
        g["20"] = {"class_type": "LoadImage", "inputs": {"image": ref}}
        g["21"] = {"class_type": "ImageScale", "inputs": {"image": ["20", 0], "upscale_method": "lanczos", "width": 1024, "height": 1024, "crop": "center"}}
        g["22"] = {"class_type": "VAEEncode", "inputs": {"pixels": ["21", 0], "vae": ["3", 0]}}
        g["23"] = {"class_type": "ReferenceLatent", "inputs": {"conditioning": ["4", 0], "latent": ["22", 0]}}
        g["24"] = {"class_type": "ReferenceLatent", "inputs": {"conditioning": ["5", 0], "latent": ["22", 0]}}
        pos, neg = ["23", 0], ["24", 0]
    g["11"] = {"class_type": "CFGGuider", "inputs": {"model": ["1", 0], "positive": pos, "negative": neg, "cfg": 1.0}}
    g["13"] = {"class_type": "SamplerCustomAdvanced", "inputs": {"noise": ["10", 0], "guider": ["11", 0], "sampler": ["9", 0], "sigmas": ["8", 0], "latent_image": lat}}
    return g


def flux(metin, ad, seed, ref):
    if acik():
        sys.exit("8188 zaten acik (benim degil); kapatmadan kosmuyorum")
    log = open(os.path.join(ROOT, "rapor", "hiz-t2", f"{ad}_flux.log"), "w", encoding="utf-8")
    p = subprocess.Popen([PYM, "main.py", "--port", str(PORT), "--listen", "127.0.0.1", "--disable-auto-launch"], cwd=CUI, stdout=log,
                         stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, creationflags=0x08000000, env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    try:
        t = time.time()
        while not acik():
            if p.poll() is not None or time.time() - t > 300: sys.exit("ana ComfyUI acilmadi")
            time.sleep(2)
        if ref:  # LoadImage ana ComfyUI input'unda arar
            shutil.copy(ref, os.path.join(CUI, "input", f"{ad}_ref" + os.path.splitext(ref)[1]))
            ref = f"{ad}_ref" + os.path.splitext(ref)[1]
        t0 = time.time()
        pid = api("/prompt", {"prompt": graf(metin, seed, ref), "client_id": uuid.uuid4().hex})["prompt_id"]
        while True:
            h = api(f"/history/{pid}")
            if pid in h: break
            if time.time() - t0 > 600: sys.exit("FLUX zaman asimi")
            time.sleep(2)
        st = h[pid]["status"]
        if st.get("status_str") != "success": sys.exit("FLUX hata: " + json.dumps(st)[:500])
        im = next(i for o in h[pid]["outputs"].values() for i in o.get("images", []))
        src = os.path.join(CUI, "output", im.get("subfolder", ""), im["filename"])
        print(f"FLUX tamam {time.time() - t0:.0f}s ({time.time() - t:.0f}s sunucu dahil) -> {src}")
        return src
    finally:
        try:
            import psutil
            pr = psutil.Process(p.pid)
            for c in pr.children(recursive=True): c.kill()
            pr.kill()
        except Exception:
            p.kill()
        # ComfyUI alt sureci yetim kalabiliyor: portu dinleyeni kapat (baslangicta 8188 bos oldugu dogrulandi)
        subprocess.run([sys.executable, os.path.join(ROOT, ".kos", "kopru", "port_kapat.py"), str(PORT)], capture_output=True)


def kirp(im, oran):
    """Nesneyi (kose rengine uzak pikseller) kareye kirp; nesne kenarin `oran` kadari olsun."""
    from PIL import Image, ImageChops
    bg = Image.new("RGB", im.size, im.getpixel((2, 2)))
    kutu = ImageChops.difference(im, bg).convert("L").point(lambda v: 255 if v > 24 else 0).getbbox()
    if not kutu: return im
    k = max(kutu[2] - kutu[0], kutu[3] - kutu[1]); s = int(k / oran)
    cx, cy = (kutu[0] + kutu[2]) // 2, (kutu[1] + kutu[3]) // 2
    tuval = Image.new("RGB", (s, s), im.getpixel((2, 2)))
    tuval.paste(im, (s // 2 - cx, s // 2 - cy))
    return tuval.resize((1024, 1024), Image.LANCZOS)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kirp", type=float, default=0, help="nesne orani (ornek 0.85)")
    ap.add_argument("girdi", nargs="+", help='<gorsel> ["metin"]  |  yalniz "metin"')
    ap.add_argument("--ad", default="gy3d_" + time.strftime("%H%M%S")); ap.add_argument("--seed", type=int, default=12345)
    ap.add_argument("--t2", default=""); ap.add_argument("--sadece-gorsel", action="store_true")
    a = ap.parse_args()
    g = a.girdi
    if g[0] == "yalniz" and len(g) >= 2: ref, metin = None, " ".join(g[1:])
    elif os.path.isfile(g[0]): ref, metin = g[0], " ".join(g[1:])
    else: sys.exit('kullanim: gorsel_yazi_3d.py <gorsel> ["metin"]  |  yalniz "metin"')
    if ref and not metin:
        hedef = ref
    else:
        istem = (f"Edit the object in the reference image: {metin}. Keep its shape, proportions, colors and materials identical everywhere else. " if ref else f"{metin}. ") + ON
        hedef = flux(istem, a.ad, a.seed, ref)
    dst = os.path.join(T2IN, a.ad + ".png")
    from PIL import Image
    im = Image.open(hedef).convert("RGB")
    if a.kirp:
        im = kirp(im, a.kirp)
    im.save(dst)
    if a.sadece_gorsel: print("gorsel:", dst); return
    cmd = [PYT, os.path.join(ROOT, "tools", "olc_t2.py"), "--ad", a.ad, "--resim", a.ad + ".png"] + a.t2.split()
    sys.exit(subprocess.run(cmd).returncode)


if __name__ == "__main__":
    main()
