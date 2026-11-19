"""TUR 9 turntable (kamera sabit, nesne doner; solidify+bevel+bump, arka yuz astar). Ek arg: [motor EEVEE|CYCLES] [ornek]
TUR 8 turntable: TRELLIS GLB geometri + foto UV projeksiyonu (desen birebir), studyo HDRI + yansimali zemin, +-sal derece salinim.
Kullanim: blender -b -P blender_turntable2.py -- <glb> <foto_crop.png> <cikis_klasor> [kare=240] [sal_derece=50] [W=1152] [H=2048] [kare_ilk=1] [kare_son=n]
"""
import bpy, sys, math, os
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]
glb, tex, out = a[0], a[1], a[2]
n = int(a[3]) if len(a) > 3 else 240
sal = float(a[4]) if len(a) > 4 else 50.0
W = int(a[5]) if len(a) > 5 else 1152
H = int(a[6]) if len(a) > 6 else 2048
f0 = int(a[7]) if len(a) > 7 else 1
f1 = int(a[8]) if len(a) > 8 else n
ENG = a[9] if len(a) > 9 else "EEVEE"
SAMP = int(a[10]) if len(a) > 10 else 24
GOLD = os.environ.get("ALTIN") == "1"  # TUR 12: duz PBR altin (metallic=1), kesme/solidify yok, guclu HDRI yansimasi
USEGLB = os.environ.get("USEGLB") == "1"
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
objs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
mn = Vector((min(p[i] for p in pts) for i in range(3))); mx = Vector((max(p[i] for p in pts) for i in range(3)))
ctr, size = (mn + mx) / 2, mx - mn
for o in objs: o.location -= ctr
bpy.context.view_layer.update()
zmin = mn.z - ctr.z  # gercek en alt nokta (zemin buna oturur)
if os.environ.get("KENAR") == "1" and not (GOLD or USEGLB):  # TUR 19: voxel remesh + smooth, katmanlar/kenar seridi birlesir; UV sonra yansitilir
    vx = float(os.environ.get("VOX", "0.002")) * size.z
    for o in objs:
        bpy.context.view_layer.objects.active = o
        rm0 = o.modifiers.new("rm0", "REMESH"); rm0.mode = "VOXEL"; rm0.voxel_size = vx
        bpy.ops.object.modifier_apply(modifier="rm0")
        sm0 = o.modifiers.new("sm0", "SMOOTH"); sm0.factor = 1.0; sm0.iterations = int(os.environ.get("SMIT", "15"))
        bpy.ops.object.modifier_apply(modifier="sm0")
        o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons)); o.data.update()
if os.environ.get("TOP") == "1" and not (GOLD or USEGLB):  # TUR 21: ust %35 ayri kopya, buyuk voxel remesh+smooth (ust uste paneller tek katman); alt kisim aynen
    import bmesh as _bm
    zcut = (mx.z - ctr.z) - float(os.environ.get("TOPF", "0.35")) * size.z
    tv = float(os.environ.get("TOPV", "0.012")) * size.z
    for o in list(objs):
        up = o.copy(); up.data = o.data.copy(); bpy.context.scene.collection.objects.link(up)
        for obj_, keep_out in ((o, True), (up, False)):  # o: z<zcut+tampon kalir; up: z>zcut kalir
            bm_ = _bm.new(); bm_.from_mesh(obj_.data)
            if keep_out:
                _bm.ops.bisect_plane(bm_, geom=bm_.verts[:] + bm_.edges[:] + bm_.faces[:], plane_co=(0, 0, zcut), plane_no=(0, 0, 1), clear_outer=True)
            else:
                _bm.ops.bisect_plane(bm_, geom=bm_.verts[:] + bm_.edges[:] + bm_.faces[:], plane_co=(0, 0, zcut), plane_no=(0, 0, 1), clear_inner=True)
            bm_.to_mesh(obj_.data); bm_.free()
        # ust parca: kesit hizasindaki alt govde bbox'indan tek duz sert kutu (siluet korunur, katmanlar yok)
        bl = _bm.new(); bl.from_mesh(o.data)
        ring = [v.co for v in bl.verts if abs(v.co.z - zcut) < float(os.environ.get("TOPBAND", "0.03")) * size.z] or [v.co for v in bl.verts]
        x0, x1 = min(p.x for p in ring), max(p.x for p in ring); y0, y1 = min(p.y for p in ring), max(p.y for p in ring); bl.free()
        if os.environ.get("TOPPCT"):  # TUR 23: kesit genisligi/kalinligi yuzdelik kirpma (uc noktalar kutuyu sisiriyor)
            q = float(os.environ["TOPPCT"]); xs = sorted(p.x for p in ring); ys = sorted(p.y for p in ring); k = int(len(xs) * q)
            x0, x1 = xs[k], xs[-1 - k]; y0, y1 = ys[k], ys[-1 - k]
        zt = mx.z - ctr.z; th = max(y1 - y0, 0.012 * size.z)
        if os.environ.get("TOPTH"): th = float(os.environ["TOPTH"]) * size.z  # TUR 23: kutu kalinligi (boy orani); alt govde kesit kalinligina esitle
        print("TOPDIM ring x %.4f y %.4f n %d th %.4f size %s" % (x1 - x0, y1 - y0, len(ring), th, tuple(size)))
        bq = _bm.new(); _bm.ops.create_cube(bq, size=1.0)
        ov = float(os.environ.get("TOPOV", "0")) * size.z  # TUR 23: kutu kesitten asagi bu kadar gomulur (basamak kapanir)
        _bm.ops.scale(bq, vec=(x1 - x0, th, zt - zcut + ov), verts=bq.verts)
        _bm.ops.translate(bq, vec=((x0 + x1) / 2, (y0 + y1) / 2, (zt + zcut - ov) / 2), verts=bq.verts)
        bq.to_mesh(up.data); bq.free()
        up.data.polygons.foreach_set("use_smooth", [False] * len(up.data.polygons)); up.data.update()
        objs.append(up)
if GOLD:  # genis nesne: kadraj/isik en buyuk boyuta gore, yuzeyler yumusak
    size = Vector((max(size),) * 3)
    for o in objs:
        o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons)); o.data.update()
        vox = float(os.environ.get("VOX", "0.003"))  # TUR 14: voxel remesh (delik/ters normal kapanir) + smooth
        rm = o.modifiers.new("rm", "REMESH"); rm.mode = "VOXEL"; rm.voxel_size = vox * size.z; rm.use_smooth_shade = True
        sm_ = o.modifiers.new("sm", "SMOOTH"); sm_.factor = 1.0; sm_.iterations = int(os.environ.get("SMIT", "25"))
# foto UV (x -> u, z -> v), bbox'a gore
img = bpy.data.images.load(tex)
mat = bpy.data.materials.new("kumas"); mat.use_nodes = True
nt = mat.node_tree; bsdf = nt.nodes["Principled BSDF"]
tn = nt.nodes.new("ShaderNodeTexImage"); tn.image = img
mx_ = nt.nodes.new("ShaderNodeMix"); mx_.data_type = "RGBA"; mx_.blend_type = "MULTIPLY"
mx_.inputs[0].default_value = 1.0; mx_.inputs[7].default_value = (1.0, 1.0, 1.0, 1)
nt.links.new(tn.outputs[0], mx_.inputs[6])
geo = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ")
nt.links.new(geo.outputs["Normal"], sp.inputs[0])
neg = nt.nodes.new("ShaderNodeMath"); neg.operation = "MULTIPLY"; neg.inputs[1].default_value = -1.0
nt.links.new(sp.outputs[1], neg.inputs[0])
mrf = nt.nodes.new("ShaderNodeMapRange"); mrf.inputs[1].default_value = 0.35; mrf.inputs[2].default_value = 0.75
mrb = nt.nodes.new("ShaderNodeMapRange"); mrb.inputs[1].default_value = 0.35; mrb.inputs[2].default_value = 0.75
for m_ in (mrf, mrb): m_.inputs[3].default_value = 0.0; m_.inputs[4].default_value = 1.0
nt.links.new(neg.outputs[0], mrf.inputs[0]); nt.links.new(sp.outputs[1], mrb.inputs[0])
mk = nt.nodes.new("ShaderNodeMix"); mk.data_type = "RGBA"; _ec = float(os.environ.get("EDGECOL", "0.012")); mk.inputs[6].default_value = (_ec, _ec, _ec * 1.15, 1)  # TUR 39: kenar/yan yuz rengi (0.05 ~ antrasit; 0.012 saf siyah gibi)
if os.environ.get("SIDETEX") == "1": mk.inputs[0].default_value = 1.0  # TUR 24: yan yuzler de on yuz deseni/kumasi (siyah kalin yan yuz giderilir)
else: nt.links.new(mrf.outputs[0], mk.inputs[0])
nt.links.new(mx_.outputs[2], mk.inputs[7])
# arka yuz: koyu astar + ince dokuma
nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 900.0; nz.inputs["Detail"].default_value = 2.0
bk = nt.nodes.new("ShaderNodeMix"); bk.data_type = "RGBA"; _bg = float(os.environ.get("BKGAIN", "1.0")); bk.inputs[6].default_value = (0.018 * _bg, 0.019 * _bg, 0.026 * _bg, 1); bk.inputs[7].default_value = (0.035 * _bg, 0.036 * _bg, 0.046 * _bg, 1)  # TUR 39: BKGAIN>1 -> arka/kenar koyu antrasit
nt.links.new(nz.outputs["Fac"], bk.inputs[0])
mk2 = nt.nodes.new("ShaderNodeMix"); mk2.data_type = "RGBA"
nt.links.new(mrb.outputs[0], mk2.inputs[0]); nt.links.new(mk.outputs[2], mk2.inputs[6]); nt.links.new(bk.outputs[2], mk2.inputs[7])
nt.links.new(mk2.outputs[2], bsdf.inputs["Base Color"])
# kumas bump: foto parlakligi + ince dokuma
bn = nt.nodes.new("ShaderNodeBump"); bn.inputs["Strength"].default_value = 0.35; bn.inputs["Distance"].default_value = 0.002
nt.links.new(tn.outputs[0], bn.inputs["Height"]); nt.links.new(bn.outputs[0], bsdf.inputs["Normal"])
if os.environ.get("WEAVE"):  # TUR 29: CC0 kumas dokuma normal haritasi (ambientCG), UV'de tekrarli; foto-bump'in altina zincirlenir
    wi = nt.nodes.new("ShaderNodeTexImage"); wi.image = bpy.data.images.load(os.environ["WEAVE"]); wi.image.colorspace_settings.name = "Non-Color"
    wc = nt.nodes.new("ShaderNodeTexCoord"); wm = nt.nodes.new("ShaderNodeMapping"); _ws = float(os.environ.get("WEAVESCALE", "14"))
    wm.inputs["Scale"].default_value = (_ws, _ws * 2.0, _ws)
    nt.links.new(wc.outputs["UV"], wm.inputs[0]); nt.links.new(wm.outputs[0], wi.inputs[0])
    wn = nt.nodes.new("ShaderNodeNormalMap"); wn.inputs["Strength"].default_value = float(os.environ.get("WEAVESTR", "0.6"))
    nt.links.new(wi.outputs[0], wn.inputs["Color"]); nt.links.new(wn.outputs[0], bn.inputs["Normal"])
bsdf.inputs["Roughness"].default_value = float(os.environ.get("ROUGH", "0.68"))
_sw = float(os.environ.get("SHEENW", "1.0")); _sl = float(os.environ.get("SPECL", "0.15"))  # TUR 39: yan acida acik gri kaymasi -> sheen/speküler dusur
for k, v in (("Sheen Weight", _sw), ("Sheen Roughness", 0.5), ("Specular IOR Level", _sl)):
    if k in bsdf.inputs: bsdf.inputs[k].default_value = v
if os.environ.get("EDGE") == "1" and not GOLD:  # TUR 20: kenar yuzlerinde (|normal Y| kucuk) mat, sheen/speküler yok -> cam serit
    ed = nt.nodes.new("ShaderNodeMath"); ed.operation = "ADD"
    nt.links.new(mrf.outputs[0], ed.inputs[0]); nt.links.new(mrb.outputs[0], ed.inputs[1]); ed.use_clamp = True
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
    nt.links.new(ed.outputs[0], inv.inputs[1])
    rg = nt.nodes.new("ShaderNodeMath"); rg.operation = "MULTIPLY_ADD"; rg.inputs[1].default_value = 0.3; rg.inputs[2].default_value = 0.68
    nt.links.new(inv.outputs[0], rg.inputs[0]); nt.links.new(rg.outputs[0], bsdf.inputs["Roughness"])
    sh = nt.nodes.new("ShaderNodeMath"); sh.operation = "SUBTRACT"; sh.inputs[0].default_value = 1.0
    nt.links.new(inv.outputs[0], sh.inputs[1]); nt.links.new(sh.outputs[0], bsdf.inputs["Sheen Weight"])
    sp_ = nt.nodes.new("ShaderNodeMath"); sp_.operation = "MULTIPLY"; sp_.inputs[1].default_value = _sl
    sh.inputs[0].default_value = _sw
    nt.links.new(sh.outputs[0], sp_.inputs[0]); nt.links.new(sp_.outputs[0], bsdf.inputs["Specular IOR Level"])
if GOLD:
    for k_ in ("Base Color", "Normal"):
        for l_ in list(bsdf.inputs[k_].links): nt.links.remove(l_)
    bsdf.inputs["Base Color"].default_value = (1.0, 0.77, 0.34, 1)
    bsdf.inputs["Metallic"].default_value = 1.0; bsdf.inputs["Roughness"].default_value = 0.22
    bsdf.inputs["Sheen Weight"].default_value = 0.0; bsdf.inputs["Specular IOR Level"].default_value = 0.5
import bmesh
for o in objs:
    me = o.data
    if USEGLB:  # TUR 13: GLB'nin kendi 4096 dokusu, projeksiyon/solidify yok
        for m_ in o.data.materials:
            bs_ = m_.node_tree.nodes.get("Principled BSDF")
            if bs_: bs_.inputs["Roughness"].default_value = 0.65; bs_.inputs["Metallic"].default_value = 0.0
        continue
    o.data.materials.clear(); o.data.materials.append(mat)
    if GOLD: continue
    bm = bmesh.new(); bm.from_mesh(me)
    # TUR 11: kirik ust ucu duz kes (bbox/UV sabit kalir, desen kaymaz)
    zc = (mx.z - ctr.z) - 0.035 * size.z
    if os.environ.get("NOCUT") != "1": bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, zc), plane_no=(0, 0, 1), clear_outer=True)
    if os.environ.get("RECALC") == "1": bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])  # TUR 16: cam testi, normaller disari
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        for l in f.loops:
            p = l.vert.co
            l[uv].uv = ((p.x - (mn.x - ctr.x)) / size.x, (p.z - (mn.z - ctr.z)) / size.z)
    bm.to_mesh(me); bm.free()
for o in ([] if (GOLD or USEGLB or os.environ.get("SOL") == "0") else objs):  # TUR 18: SOL=0 -> solidify/bevel yok (m3_orta kenar seridi testi)
    sm = o.modifiers.new("sol", "SOLIDIFY"); sm.thickness = 0.012 * size.z; sm.offset = 0.0; sm.use_rim = True
    bv = o.modifiers.new("bev", "BEVEL"); bv.width = 0.003 * size.z; bv.segments = 2; bv.limit_method = "ANGLE"
# turntable: nesneler pivot'a bagli, kamera sabit
pivot = bpy.data.objects.new("pivot", None); bpy.context.scene.collection.objects.link(pivot)
for o in objs: o.parent = pivot
sc = bpy.context.scene
# stüdyo: HDRI aydinlatma + gradyan arka plan + yansimali koyu zemin
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
wt = w.node_tree; wt.nodes.clear()
env = wt.nodes.new("ShaderNodeTexEnvironment")
env.image = bpy.data.images.load(os.path.join(os.path.dirname(bpy.app.binary_path), "5.2", "datafiles", "studiolights", "world", "studio.exr"))
bg = wt.nodes.new("ShaderNodeBackground"); bg.inputs["Strength"].default_value = 3.0 if GOLD else 0.25
lp = wt.nodes.new("ShaderNodeLightPath"); mix = wt.nodes.new("ShaderNodeMixShader")
tc = wt.nodes.new("ShaderNodeTexCoord"); sep = wt.nodes.new("ShaderNodeSeparateXYZ")
ramp = wt.nodes.new("ShaderNodeValToRGB")
_bl = float(os.environ.get("BGLIFT", "1"))  # TUR 49: kamera isini gorunen fon (kravat kazancina dokunmaz)
ramp.color_ramp.elements[0].color = (0.045 * _bl, 0.047 * _bl, 0.056 * _bl, 1); ramp.color_ramp.elements[1].color = (0.045 * _bl, 0.047 * _bl, 0.056 * _bl, 1)
ramp.color_ramp.elements[0].position = 0.35; ramp.color_ramp.elements[1].position = 0.75
bg2 = wt.nodes.new("ShaderNodeBackground"); out_ = wt.nodes.new("ShaderNodeOutputWorld")
wt.links.new(tc.outputs["Generated"], sep.inputs[0]); wt.links.new(sep.outputs[2], ramp.inputs[0])
wt.links.new(ramp.outputs[0], bg2.inputs[0]); wt.links.new(env.outputs[0], bg.inputs[0])
wt.links.new(lp.outputs["Is Camera Ray"], mix.inputs[0]); wt.links.new(bg.outputs[0], mix.inputs[1]); wt.links.new(bg2.outputs[0], mix.inputs[2])
wt.links.new(mix.outputs[0], out_.inputs[0])
# cyclorama (seamless fon)
import math as _m
Z = size.z; z0 = (zmin - 0.002 * Z) if (GOLD or os.environ.get("ZERO") == "1") else (-size.z / 2 - 0.02 * size.z); r = 2.5 * Z
prof = [(-10 * Z, z0), (3 * Z - r, z0)]
for k in range(1, 13):
    t = _m.pi / 2 * k / 12; prof.append((3 * Z - r + r * _m.sin(t), z0 + r - r * _m.cos(t)))
prof.append((3 * Z, z0 + r + 12 * Z))
vs, fs = [], []
for (y, z) in prof:
    vs += [(-60 * Z, y, z), (60 * Z, y, z)]
for q in range(len(prof) - 1):
    a_ = 2 * q; fs.append((a_, a_ + 1, a_ + 3, a_ + 2))
me = bpy.data.meshes.new("cyc"); me.from_pydata(vs, [], fs); me.update()
fl = bpy.data.objects.new("cyc", me); sc.collection.objects.link(fl)
for p_ in me.polygons: p_.use_smooth = True
fm = bpy.data.materials.new("zemin"); fm.use_nodes = True
fb = fm.node_tree.nodes["Principled BSDF"]; _fk = float(os.environ.get("FLOORK", "0.01")); fb.inputs["Base Color"].default_value = (_fk, _fk, _fk * 1.15, 1); fb.inputs["Roughness"].default_value = 0.8  # FLOORK: zemin yansima/aydinlanma payi (ufuk cizgisi testi)
if GOLD: fb.inputs["Base Color"].default_value = (0.008, 0.008, 0.01, 1)
fb.inputs["Specular IOR Level"].default_value = 0.05
# dikey gradyan: dunya Z'sine bagli (zemin-duvar gecisinde sureklilik, ek cizgisi yok)
fn = fm.node_tree
gp = fn.nodes.new("ShaderNodeTexCoord"); gs = fn.nodes.new("ShaderNodeSeparateXYZ")
gm = fn.nodes.new("ShaderNodeMapRange"); gm.interpolation_type = "SMOOTHSTEP"; gm.inputs[1].default_value = 0.0; gm.inputs[2].default_value = 1.0
gm.inputs[3].default_value = 0.0; gm.inputs[4].default_value = 1.0; gm.clamp = True
gr = fn.nodes.new("ShaderNodeValToRGB")
gr.color_ramp.elements[0].color = (0.13, 0.14, 0.17, 1); gr.color_ramp.elements[1].color = (0.045, 0.047, 0.056, 1)
fn.links.new(gp.outputs["Window"], gs.inputs[0]); fn.links.new(gs.outputs[1], gm.inputs[0])
fn.links.new(gm.outputs[0], gr.inputs[0]); fn.links.new(gr.outputs[0], fb.inputs["Emission Color"])
fb.inputs["Emission Strength"].default_value = float(os.environ.get("CYCEMIT") or "1")  # TUR 49: gorunen fon (cyclorama gradyan emisyonu) kravat kazancindan bagimsiz; 1 = eski davranis
fl.data.materials.append(fm)
# yumusak anahtar isik
LD = float(os.environ.get("LIGHTD", "1"))  # TUR 31: anahtar isik mesafesi carpani (uzaklasinca dikey gradyan duzlesir, enerji LD^2)
bpy.ops.object.light_add(type="SPOT", location=(size.z * 0.8 * LD, -size.z * 1.0 * LD, size.z * float(os.environ.get("LIGHTH", "0.6")) * LD)); L = bpy.context.object  # TUR 32: anahtar isik yuksekligi (alt koyulugu)
L.data.energy = 90 * (size.z ** 2) * LD * LD; L.data.spot_size = math.radians(float(os.environ.get("LIGHTS", "55"))); L.data.spot_blend = float(os.environ.get("LIGHTB", "1.0")); L.data.shadow_soft_size = size.z * 0.12
L.rotation_euler = (Vector((0, 0, 0)) - L.location).to_track_quat("-Z", "Y").to_euler()
bpy.ops.object.light_add(type="SPOT", location=(-size.z * 0.9, size.z * 1.2, size.z * 0.5)); RL = bpy.context.object
RL.data.energy = 120 * (size.z ** 2); RL.data.spot_size = math.radians(45); RL.data.spot_blend = 1.0; RL.data.shadow_soft_size = size.z * 0.6
RL.data.color = (0.8, 0.9, 1.0)
RL.rotation_euler = (Vector((0, 0, 0)) - RL.location).to_track_quat("-Z", "Y").to_euler()
if os.environ.get("ISIKKUR") == "1" and not GOLD:  # TUR 36: el ayari spotlar yerine isik_kur('urun') uc nokta alan isigi (karsilastirma)
    bpy.data.objects.remove(L); bpy.data.objects.remove(RL)
    sys.path.insert(0, r"C:\Projeler\omer-skills\skills\blender-uretim\references"); import isik_kur
    isik_kur.kur("urun", boyut_m=size.z)
if GOLD:  # softbox: ust + iki yan, govdeye yansiyacak cevre
    for loc_, en_, sz_ in (((0, -0.3 * Z, 1.4 * Z), 400, 1.2 * Z), ((1.3 * Z, -0.8 * Z, 0.3 * Z), 250, 0.9 * Z), ((-1.3 * Z, -0.8 * Z, 0.3 * Z), 250, 0.9 * Z)):
        bpy.ops.object.light_add(type="AREA", location=loc_); A = bpy.context.object
        A.data.energy = 0.3 * en_ * Z * Z; A.data.size = sz_
        A.rotation_euler = (Vector((0, 0, 0)) - A.location).to_track_quat("-Z", "Y").to_euler()
_fl = float(os.environ.get("FILL", "0"))  # TUR 31: alt on dolgu isigi (kravat dikey parlaklik gradyani)
if _fl > 0 and not GOLD:
    bpy.ops.object.light_add(type="AREA", location=(0, -size.z * 1.6, -size.z * 0.1)); FA = bpy.context.object
    FA.data.energy = _fl * size.z ** 2; FA.data.size = size.z * 1.2
    FA.rotation_euler = (Vector((0, 0, size.z * 0.25)) - FA.location).to_track_quat("-Z", "Y").to_euler()
# kamera
cam =bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 32 if GOLD else 85; cam.data.sensor_width = 36
R = size.z; dist = R * (2.3 if GOLD else 2.9)
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.render.image_settings.file_format = "PNG"; sc.render.filepath = os.path.join(out, "k_")
if ENG == "CYCLES":
    sc.render.engine = "CYCLES"; sc.cycles.samples = SAMP; sc.cycles.use_adaptive_sampling = True; sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
        pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices()
        for d in pr.devices: d.use = True
        sc.cycles.device = "GPU"
    except Exception as e: print("cycles gpu?", e)
else:
    sc.render.engine = "BLENDER_EEVEE"
    try:
        sc.eevee.use_raytracing = True; sc.eevee.taa_render_samples = SAMP
    except Exception as e: print("eevee?", e)
sc.view_settings.view_transform = os.environ.get("VIEW", "Khronos PBR Neutral" if GOLD else "Standard")  # TUR 48: altinda Khronos daha doygun (Standard soluk sampanya); kravatta AgX/Khronos kazanc vermedi ->  Standard; PROMPT-1: A/B "Khronos PBR Neutral" (urun rengi sadik, parlak noktada sert kirpma yok) / "AgX"
if os.environ.get("LOOK"): sc.view_settings.look = os.environ["LOOK"]
sc.view_settings.exposure = float(os.environ.get("EXPO", "0.3" if GOLD else "0"))  # TUR 28: foto renk/parlaklik eslemesi
_tg = float(os.environ.get("TEXGAIN", "1")); mx_.inputs[7].default_value = (_tg, _tg, _tg, 1)
if os.environ.get("VGAIN"):  # TUR 32: ust,orta,alt dogrusal kazanc (UV V uzerinden) -> isik dusumunu telafi, foto bolgesel parlakligi
    _vg = [float(x) for x in os.environ["VGAIN"].split(",")]
    vc = nt.nodes.new("ShaderNodeTexCoord"); vs = nt.nodes.new("ShaderNodeSeparateXYZ"); vr = nt.nodes.new("ShaderNodeValToRGB")
    vr.color_ramp.elements[0].position = 0.0; vr.color_ramp.elements[0].color = (_vg[2] * _tg,) * 3 + (1,)
    vr.color_ramp.elements[1].position = 1.0; vr.color_ramp.elements[1].color = (_vg[0] * _tg,) * 3 + (1,)
    ve = vr.color_ramp.elements.new(0.5); ve.color = (_vg[1] * _tg,) * 3 + (1,)
    nt.links.new(vc.outputs["UV"], vs.inputs[0]); nt.links.new(vs.outputs[1], vr.inputs[0]); nt.links.new(vr.outputs[0], mx_.inputs[7])
if os.environ.get("CONTACT", "1") == "1" and not GOLD:  # TUR 28: uc altinda yumusak temas golgesi (radyal gradyan, zemine dogru)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, z0 + 0.0005 * Z)); cs = bpy.context.object
    cs.scale = (0.14 * Z, 0.14 * Z, 1); cm = bpy.data.materials.new("temas"); cm.use_nodes = True; cm.surface_render_method = "BLENDED"; cn = cm.node_tree
    for n_ in list(cn.nodes): cn.nodes.remove(n_)
    tc_ = cn.nodes.new("ShaderNodeTexCoord"); gr_ = cn.nodes.new("ShaderNodeTexGradient"); gr_.gradient_type = "SPHERICAL"
    mp_ = cn.nodes.new("ShaderNodeMapping"); mp_.inputs["Location"].default_value = (-0.5, -0.5, 0); cr_ = cn.nodes.new("ShaderNodeValToRGB")
    cr_.color_ramp.elements[0].position = 0.5; cr_.color_ramp.elements[0].color = (1, 1, 1, 1); cr_.color_ramp.elements[1].position = 1.0; cr_.color_ramp.elements[1].color = (0.35, 0.35, 0.35, 1)
    em_ = cn.nodes.new("ShaderNodeEmission"); em_.inputs["Color"].default_value = (0, 0, 0, 1)
    tr_ = cn.nodes.new("ShaderNodeBsdfTransparent"); mxs = cn.nodes.new("ShaderNodeMixShader"); ou_ = cn.nodes.new("ShaderNodeOutputMaterial")
    cn.links.new(tc_.outputs["UV"], mp_.inputs[0]); cn.links.new(mp_.outputs[0], gr_.inputs[0]); cn.links.new(gr_.outputs["Fac"], cr_.inputs[0])
    cn.links.new(cr_.outputs[0], mxs.inputs[0]); cn.links.new(em_.outputs[0], mxs.inputs[1]); cn.links.new(tr_.outputs[0], mxs.inputs[2]); cn.links.new(mxs.outputs[0], ou_.inputs[0])
    cs.data.materials.append(cm)
sc.frame_start, sc.frame_end = f0, f1
cam.location = (0, -dist, dist * 0.12)
cam.rotation_euler = (Vector((0, 0, -size.z * 0.02)) - cam.location).to_track_quat("-Z", "Y").to_euler()
for f in range(1, n + 1):
    t = math.sin(2 * math.pi * (f - 1) / n)
    pivot.rotation_euler = (0, 0, math.radians(sal) * t)
    pivot.keyframe_insert("rotation_euler", frame=f)
if os.environ.get("DEDUP") == "1":  # TUR 26: ayni aci = ayni kare; benzersiz acilari bir kez render et, kalanlari kopyala
    import shutil
    seen = {}
    for f in range(f0, f1 + 1):
        key = round(math.sin(2 * math.pi * (f - 1) / n), 9) + 0.0
        dst = os.path.join(out, "k_%04d.png" % f)
        if key in seen: shutil.copyfile(seen[key], dst); continue
        sc.frame_set(f); sc.render.filepath = dst[:-4]; bpy.ops.render.render(write_still=True); seen[key] = dst
    print("DEDUP unique", len(seen), "of", f1 - f0 + 1)
elif os.environ.get("DEDUP") == "2" and f0 == 1 and f1 == n and n % 4 == 0:  # animasyon modu 2 surekli aralik: k=0..n/4 ve k=n/2+1..3n/4, kalani kopya
    import shutil
    q = n // 4; fn = lambda k: os.path.join(out, "k_%04d.png" % (k + 1))
    for a_, b_ in ((1, q + 1), (n // 2 + 2, 3 * n // 4 + 1)):
        sc.frame_start, sc.frame_end = a_, b_; bpy.ops.render.render(animation=True)
    for k in range(n):
        if q < k < n // 2: src = n // 2 - k
        elif k == n // 2: src = 0
        elif k > 3 * n // 4: src = 3 * n // 2 - k
        else: continue
        shutil.copyfile(fn(src), fn(k))
    print("DEDUP2 done")
else:
    bpy.ops.render.render(animation=True)
print("TT2_OK")
