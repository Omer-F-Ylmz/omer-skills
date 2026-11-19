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
    c = cv2.approxPolyDP(c, 1.2, True)[:, 0, :]
    X = c[:, 0]; Y = c[:, 1]; cv2.imwrite(dbg.replace(".kontur.png", ".tex.png"), im[Y.min():Y.max() + 1, X.min():X.max() + 1])  # UV = silüet bbox -> doku da bbox'a kirpilir
    ov = im.copy(); cv2.polylines(ov, [c.reshape(-1, 1, 2)], True, (0, 255, 0), 2); cv2.imwrite(dbg, ov)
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
    vs = [bm.verts.new(((x - (x0 + x1) / 2) * s, 0.0, -(y - (y0 + y1) / 2) * s)) for x, y in pts]
    f = bm.faces.new(vs[::-1])  # on yuz normali -Y
    if f.normal.y > 0: f.normal_flip()
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new("duz"); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("duz", me); bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    sub = o.modifiers.new("sub", "SUBSURF"); sub.subdivision_type = "SIMPLE"; sub.levels = 4; sub.render_levels = 4
    bd = o.modifiers.new("bend", "SIMPLE_DEFORM"); bd.deform_method = "BEND"; bd.deform_axis = "X"; bd.angle = math.radians(bend)
    so = o.modifiers.new("sol", "SOLIDIFY"); so.thickness = th * boy; so.offset = 0.0; so.use_rim = True
    bv = o.modifiers.new("bev", "BEVEL"); bv.width = 0.002 * boy; bv.segments = 2; bv.limit_method = "ANGLE"
    bpy.ops.object.convert(target="MESH")
    # UV: x->u, z->v silüet bbox'ina gore (turntable5 projeksiyonuyla ayni)
    me = o.data; bm = bmesh.new(); bm.from_mesh(me)
    mn = Vector((min(v.co.x for v in bm.verts), 0, min(v.co.z for v in bm.verts))); mx = Vector((max(v.co.x for v in bm.verts), 0, max(v.co.z for v in bm.verts)))
    uv = bm.loops.layers.uv.verify()
    for fc in bm.faces:
        for l in fc.loops:
            p = l.vert.co; l[uv].uv = ((p.x - mn.x) / (mx.x - mn.x), (p.z - mn.z) / (mx.z - mn.z))
    bm.to_mesh(me); bm.free()
    bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", use_selection=False)
    print("TRIS", len(me.polygons), "BBOX", [round(v, 4) for v in o.dimensions])

if "bpy" in sys.modules or "--build" in sys.argv:
    kur(sys.argv[sys.argv.index("--") + 1:])
else:
    foto, glb = sys.argv[1], sys.argv[2]
    th = sys.argv[3] if len(sys.argv) > 3 else "0.008"; bend = sys.argv[4] if len(sys.argv) > 4 else "6"; boy = sys.argv[5] if len(sys.argv) > 5 else "0.5"
    t = time.time(); js = glb + ".kontur.json"
    w, h, pts = maske(foto, glb + ".kontur.png"); json.dump({"w": w, "h": h, "pts": pts}, open(js, "w"))
    t1 = time.time() - t
    r = subprocess.run([BLENDER, "-b", "-P", os.path.abspath(__file__), "--", js, glb, th, bend, boy, "--build"], capture_output=True, text=True, timeout=300, env=dict(os.environ))
    print([l for l in r.stdout.splitlines() if l.startswith("TRIS")], r.returncode, r.stderr[-300:])
    print("kontur", len(pts), "nokta; maske %.1f s, toplam %.1f s" % (t1, time.time() - t))
