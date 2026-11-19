"""TUR 25: TRELLIS'siz prosedurel duz urun modeli (kravat vb.). foto -> maske (GrabCut) -> kontur -> Blender'da
silüet mesh + solidify + bevel + hafif bend -> GLB (UV = silüet bbox'i, turntable5 projeksiyonuyla ayni).
Kullanim: python tools/duz_urun_model.py <foto.png> <cikis.glb> [kalinlik=0.008] [bend_derece=6] [boy_m=0.5]
Ortam: MASKRECT=x0,y0,x1,y1 (GrabCut kutusu, piksel)  MASKTH=<0-255> (koyu esik, varsayilan GrabCut)
"""
import sys, os, json, subprocess, time
HERE = os.path.dirname(os.path.abspath(__file__))
BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"

def maske(foto, dbg):
    import cv2, numpy as np
    im = cv2.imread(foto); h, w = im.shape[:2]
    m = np.full((h, w), cv2.GC_PR_BGD, np.uint8)
    # tam kare cevre = kesin arka plan seridi 1 px degil; merkez seridi olasi on plan, orta cekirdek kesin on plan
    m[:, int(w * .15):int(w * .85)] = cv2.GC_PR_FGD
    m[:, int(w * .30):int(w * .86)] = cv2.GC_FGD
    sx = float(w) / 182.0; sy = float(h) / 1280.0  # kravat_crop duzeni: ust-sol parlak zemin seridi kesin arka plan
    m[:int(110 * sy), :int(24 * sx)] = cv2.GC_BGD; m[:int(275 * sy), :int(13 * sx)] = cv2.GC_BGD; m[:, int(174 * sx):] = cv2.GC_BGD
    bg = np.zeros((1, 65), np.float64); fg = np.zeros((1, 65), np.float64)
    cv2.grabCut(im, m, None, bg, fg, 6, cv2.GC_INIT_WITH_MASK)
    k = ((m == cv2.GC_FGD) | (m == cv2.GC_PR_FGD)).astype(np.uint8) * 255
    k = cv2.morphologyEx(k, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    k = cv2.erode(k, np.ones((11, 11), np.uint8))  # kenardaki foto zemin pikselleri (parlak serit) icin 5 px ic
    k = cv2.GaussianBlur(k, (0, 0), 6); k = ((k > 127) * 255).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(k)
    k = ((lab == 1 + int(np.argmax(st[1:, 4]))) * 255).astype(np.uint8)
    cnts, _ = cv2.findContours(k, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c = max(cnts, key=cv2.contourArea)
    # kenarlari satir bazinda olc, medyan+polinom ile duzgunlestir (basamak/tirtik gider), sivri V uc ekle
    ys_, xs_ = np.nonzero(k); y0, y1 = int(ys_.min()), int(ys_.max())
    rows = np.arange(y0, y1 + 1); L = np.array([np.nonzero(k[r])[0].min() for r in rows], float); R = np.array([np.nonzero(k[r])[0].max() for r in rows], float)
    deg = int(os.environ.get("EDGEDEG", "3"))
    def fit(v):
        from scipy.ndimage import median_filter
        v = median_filter(v, 41, mode="nearest"); return np.polyval(np.polyfit(rows, v, deg), rows)
    Lf, Rf = np.clip(fit(L), 0, w - 1), np.clip(fit(R), 0, w - 1)
    sim = os.environ.get("SIMETRIK", "0") == "1"  # TUR 35: merkez hatti + ust/alt genislik; kenarlar merkeze gore ayna, genislik ustten alta dogrusal
    if sim:
        Cph = (Lf + Rf) / 2; Cc = np.polyval(np.polyfit(rows, Cph, int(os.environ.get("CDEG", "2"))), rows)
        nb = max(5, len(rows) // 10); wb = float(np.median((Rf - Lf)[-nb:])); wt = wb * float(os.environ.get("TOPW", "0.85"))
        Wd = wt + (wb - wt) * (rows - rows[0]) / max(1, rows[-1] - rows[0]); Lf, Rf = Cc - Wd / 2, Cc + Wd / 2
    tip = float(os.environ.get("TIP", "0.75"))  # uc uzunlugu / genislik; 0 = duz kesik
    step = max(1, len(rows) // 40); idx = list(range(0, len(rows), step)) + [len(rows) - 1]
    left = [(Lf[i], rows[i]) for i in idx]; right = [(Rf[i], rows[i]) for i in idx]
    wid = Rf[-1] - Lf[-1]; ext = 0
    if tip > 0:
        ext = int(round(wid * tip)); xc = (Lf[-1] + Rf[-1]) / 2
        left.append((xc, y1 + ext)); 
    pts = np.array(left + right[::-1], float)
    X = pts[:, 0]; Y = pts[:, 1]
    x0_, x1_, ya, yb = int(np.floor(X.min())), int(np.ceil(X.max())), int(np.floor(Y.min())), int(np.ceil(Y.max()))
    pad = cv2.copyMakeBorder(im, 0, ext, 0, 0, cv2.BORDER_REFLECT_101) if ext else im  # uc dokusu: son satirlarin aynasi
    ky = int(float(os.environ.get("KNOTY", "0.335")) * h)  # duğüm katlama cizgisi: ustu, cizginin altindaki dokunun aynasiyla degisir (devamli desen, kivrim izi yok)
    TF = os.environ.get("TEXFIX", "3")
    if ky > 0 and TF in ("2", "3"):  # TEXFIX=2: ayna cizgisini nokta satirlari arasindaki bosluga kaydir, g=0 gercek yansima, bulaniklik yok
        gr_ = cv2.cvtColor(pad, cv2.COLOR_BGR2GRAY) if pad.ndim == 3 else pad
        cnt = np.convolve((gr_[:, int(Lf[-1]):int(Rf[-1])] > 180).sum(1).astype(float), np.ones(5) / 5, "same")
        cand = np.arange(max(8, ky - 30), min(ky + 30, len(cnt) // 2))
        rm = np.convolve(gr_[:, int(Lf[-1]):int(Rf[-1])].mean(1), np.ones(5) / 5, "same")  # fotodaki koyu katlama cizgisi (rm dusuk) ayna satiri olmasin
        ok = cand[rm[cand] >= 0.95 * np.median(rm[cand])]
        ky = int((ok if len(ok) else cand)[np.argmin(cnt[ok if len(ok) else cand])]); print("TEXFIX=%s ayna satiri" % TF, ky)
        pad = pad.copy()
        if TF == "3":  # TUR 38: ayna yerine periyodik kopya; nokta kafesinin vektoru (dy,dx) otokorelasyondan, n-kat tepe / n ile alt-piksel; her satir ozgun dokudan tek ornekleme (bulaniklik birikmez)
            from numpy.fft import rfft2, irfft2, fftshift
            rr = (gr_[ky + 20:ky + 470, int(w * .3):int(w * .8)] > 180).astype(np.float32); rr -= rr.mean()
            ac = fftshift(irfft2(abs(rfft2(rr, s=(rr.shape[0] * 2, rr.shape[1] * 2))) ** 2)); cy, cx = ac.shape[0] // 2, ac.shape[1] // 2
            _, dy1, dx1 = max((ac[cy + a, cx + b], a, b) for a in range(10, 80) for b in range(-40, 41)); dy, dx = float(dy1), float(dx1)
            nn = max(1, min(6, (rr.shape[0] - 40) // (2 * dy1)))
            ex, ey = nn * dx, nn * dy
            pk = max((ac[cy + int(round(ey)) + a, cx + int(round(ex)) + b], a, b) for a in range(-4, 5) for b in range(-4, 5))
            a_, b_ = pk[1], pk[2]; yy0, xx0 = cy + int(round(ey)) + a_, cx + int(round(ex)) + b_
            def sub(m1, c0, p1): d = m1 - 2 * c0 + p1; return 0.0 if d == 0 else 0.5 * (m1 - p1) / d
            dy = (int(round(ey)) + a_ + sub(ac[yy0 - 1, xx0], ac[yy0, xx0], ac[yy0 + 1, xx0])) / nn
            dx = (int(round(ex)) + b_ + sub(ac[yy0, xx0 - 1], ac[yy0, xx0], ac[yy0, xx0 + 1])) / nn
            print("TEXFIX=3 kafes vektoru dy %.2f dx %.2f (n=%d)" % (dy, dx, nn))
            Ww = pad.shape[1]; yy = np.arange(ky, dtype=np.float32); m0 = np.maximum(np.ceil((ky - yy) / dy), 1)
            def sm(k):  # k. kafes adimi kaydirmasiyla ornekle
                mm = m0 + k; return cv2.remap(pad, np.arange(Ww, dtype=np.float32)[None, :] + (mm * dx).astype(np.float32)[:, None], (yy + mm * dy).astype(np.float32)[:, None].repeat(Ww, 1), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
            pad[:ky] = np.median(np.stack([sm(0), sm(1), sm(2)]), 0).astype(np.uint8)  # 3 adim medyan: foto katlama cizgisi (her adimda 6 px kayar) silinir, kafes noktalari ust uste kalir
        else: pad[:ky] = pad[ky:2 * ky][::-1]
    elif ky > 0 and TF == "1":
        g = 14; src_ = pad[ky + g:ky + g + ky].copy()
        if len(src_) == ky: pad = pad.copy(); pad[:ky] = src_[::-1]; pad[ky - 3:ky + g] = cv2.GaussianBlur(pad[ky - 3:ky + g], (1, 5), 0)
    global UVW; UVW = 0
    if sim:  # doku: her satir foto merkez hattina hizali, sabit olcek (desen gerilmez); UV x = (x - satir merkezi)/UVW
        UVW = int(round(wb)) + 4; ysr = np.arange(ya, yb + 1, dtype=np.float32)
        yq = np.where(ysr < ky, 2 * ky - 1 - ysr, ysr) if ky > 0 and TF != "3" else ysr  # ayna bolgesi (y<ky): icerik asagidan aynalandi, merkez de oradan alinir (sag kenar zemin serit tasmasi)
        mx_ = (np.interp(yq, rows, Cph)[:, None] + (np.arange(UVW) - (UVW - 1) / 2)[None, :]).astype(np.float32)
        tex = cv2.remap(pad, mx_, np.repeat(ysr[:, None], UVW, 1), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
        cv2.imwrite(dbg.replace(".kontur.png", ".tex.png"), tex)
    else: cv2.imwrite(dbg.replace(".kontur.png", ".tex.png"), pad[ya:yb + 1, max(0, x0_):x1_ + 1])  # UV = silüet bbox -> doku da bbox'a kirpilir
    c = np.round(pts).astype(int)
    ov = pad.copy(); cv2.polylines(ov, [c.reshape(-1, 1, 2)], True, (0, 255, 0), 2); cv2.imwrite(dbg, ov)
    gy = np.linspace(rows[0], y1 + ext, int(os.environ.get("GROWS", "240")))
    gl = np.where(gy <= y1, np.interp(gy, rows, Lf), Lf[-1] + ((Lf[-1] + Rf[-1]) / 2 - Lf[-1]) * (gy - y1) / max(ext, 1))
    gr = np.where(gy <= y1, np.interp(gy, rows, Rf), Rf[-1] + ((Lf[-1] + Rf[-1]) / 2 - Rf[-1]) * (gy - y1) / max(ext, 1))
    fm_ = np.zeros_like(k)
    for i, r in enumerate(rows): fm_[r, int(round(Lf[i])):int(round(Rf[i])) + 1] = 255
    sp_ = np.zeros_like(k)
    for i, r in enumerate(rows): sp_[r, int(L[i]):int(R[i]) + 1] = 255  # maske ic delikleri doldurulmus hali
    print("IoU silüet: fit vs maske %.3f, fit vs maske(delik kapali) %.3f (tip haric)" % (((fm_ > 0) & (k > 0)).sum() / max(((fm_ > 0) | (k > 0)).sum(), 1), ((fm_ > 0) & (sp_ > 0)).sum() / max(((fm_ > 0) | (sp_ > 0)).sum(), 1)))
    c = pts
    global GRID; GRID = np.stack([gy, gl, gr], 1).tolist()
    return w, h, c.tolist()

def kur(arg):  # Blender icinde
    import bpy, bmesh, math
    from mathutils import Vector
    js = json.load(open(arg[0])); out = arg[1]; th = float(arg[2]); bend = float(arg[3]); boy = float(arg[4])
    w, h, pts = js["w"], js["h"], js["pts"]
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    s = boy / (y1 - y0)  # piksel -> metre
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bm = bmesh.new()
    if "grid" in js:  # duzgun satir x sutun izgara: temiz normaller, capraz kirisik yok
        M = int(os.environ.get("GCOLS", "16")); G = js["grid"]
        V = [[bm.verts.new(((l + (r - l) * j / M - (x0 + x1) / 2) * s, 0.0, -(y - (y0 + y1) / 2) * s)) for j in range(M + 1)] for y, l, r in G]
        for i in range(len(G) - 1):
            for j in range(M):
                q = [V[i][j], V[i][j + 1], V[i + 1][j + 1], V[i + 1][j]]
                q = [v for k_, v in enumerate(q) if k_ == 0 or v is not q[k_ - 1]]  # uc satirinda cakisan koseler
                try: bm.faces.new(q[::-1])
                except ValueError: pass
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-7)
        for f in bm.faces:
            if f.normal.y > 0: f.normal_flip()
    else:
        vs = [bm.verts.new(((x - (x0 + x1) / 2) * s, 0.0, -(y - (y0 + y1) / 2) * s)) for x, y in pts]
        f = bm.faces.new(vs[::-1])  # on yuz normali -Y
        if f.normal.y > 0: f.normal_flip()
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new("duz"); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("duz", me); bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    sub = o.modifiers.new("sub", "SUBSURF"); sub.subdivision_type = "SIMPLE"; sub.levels = 0 if "grid" in js else 4; sub.render_levels = sub.levels
    bd = o.modifiers.new("bend", "SIMPLE_DEFORM"); bd.deform_method = "BEND"; bd.deform_axis = "X"; bd.angle = math.radians(bend)
    so = o.modifiers.new("sol", "SOLIDIFY"); so.thickness = th * boy; so.offset = 0.0; so.use_rim = True
    bv = o.modifiers.new("bev", "BEVEL"); bv.width = float(os.environ.get("BEVW", "0.002")) * boy; bv.segments = int(os.environ.get("BEVSEG", "2")); bv.limit_method = "ANGLE"
    bpy.ops.object.convert(target="MESH")
    for p_ in o.data.polygons: p_.use_smooth = True
    bul = float(os.environ.get("BULGE", "0.005")) * boy  # hacim: orta hat boyunca sisme, kenarlarda 0
    if bul > 0:
        me0 = o.data; ax = [v.co.x for v in me0.vertices]; xa, xb = min(ax), max(ax); xm = (xa + xb) / 2; hw = (xb - xa) / 2
        for v in me0.vertices:
            q = 1 - ((v.co.x - xm) / hw) ** 2
            v.co.y += bul * max(-1.0, min(1.0, v.normal.y * 3)) * max(q, 0) ** 0.7  # on/arka yuz normal isaretiyle (bend y'yi kaydirir)
    wa = float(os.environ.get("WAVEA", "0")) * boy  # TUR 35: kumas kivrimi, boyuna cok dusuk genlikli dalga (y yonu), on/arka birlikte
    if wa > 0:
        import numpy as np; me1 = o.data; n1 = len(me1.vertices); co = np.empty(n1 * 3, np.float32); me1.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
        lam = 0.18 * boy; hw_ = (co[:, 0].max() - co[:, 0].min()) / 2 or 1  # TUR 38: foreach_get/set (Python dongusu 10 s tutuyordu)
        co[:, 1] += wa * np.sin(2 * np.pi * (co[:, 2] - co[:, 2].min()) / lam + 1.2 * co[:, 0] / hw_); me1.vertices.foreach_set("co", co.ravel()); me1.update()
    # UV: x->u, z->v silüet bbox'ina gore (turntable5 projeksiyonuyla ayni)
    me = o.data; bm = bmesh.new(); bm.from_mesh(me)
    mn = Vector((min(v.co.x for v in bm.verts), 0, min(v.co.z for v in bm.verts))); mx = Vector((max(v.co.x for v in bm.verts), 0, max(v.co.z for v in bm.verts)))
    uv = bm.loops.layers.uv.verify(); uvw = js.get("uvw", 0)
    if uvw: import numpy as np; Gy = [g[0] for g in js["grid"]]; Gc = [(g[1] + g[2]) / 2 for g in js["grid"]]
    for fc in bm.faces:
        for l in fc.loops:
            p = l.vert.co; vv = (p.z - mn.z) / (mx.z - mn.z)
            if uvw: yp = y0 + (1 - vv) * (y1 - y0); cxp = float(np.interp(yp, Gy, Gc)); l[uv].uv = (0.5 + (p.x / s + (x0 + x1) / 2 - cxp) / uvw, vv)
            else: l[uv].uv = ((p.x - mn.x) / (mx.x - mn.x), vv)
    bm.to_mesh(me); bm.free()
    bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", use_selection=False)
    print("TRIS", len(me.polygons), "BBOX", [round(v, 4) for v in o.dimensions])

if "bpy" in sys.modules or "--build" in sys.argv:
    kur(sys.argv[sys.argv.index("--") + 1:])
else:
    foto, glb = sys.argv[1], sys.argv[2]
    th = sys.argv[3] if len(sys.argv) > 3 else "0.008"; bend = sys.argv[4] if len(sys.argv) > 4 else os.environ.get("BEND", "6"); boy = sys.argv[5] if len(sys.argv) > 5 else "0.5"
    t = time.time(); js = glb + ".kontur.json"
    w, h, pts = maske(foto, glb + ".kontur.png"); json.dump({"w": w, "h": h, "pts": pts, "grid": GRID, "uvw": UVW}, open(js, "w"))
    t1 = time.time() - t
    r = subprocess.run([BLENDER, "-b", "-P", os.path.abspath(__file__), "--", js, glb, th, bend, boy, "--build"], capture_output=True, text=True, timeout=300, env=dict(os.environ))
    print([l for l in r.stdout.splitlines() if l.startswith("TRIS")], r.returncode, r.stderr[-300:])
    print("kontur", len(pts), "nokta; maske %.1f s, toplam %.1f s" % (t1, time.time() - t))
