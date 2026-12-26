# Your brain runs on 20 watts - bright studio look
import bpy, bmesh, math, sys, os, json, random
from mathutils import Vector, Euler
A = sys.argv[sys.argv.index("--") + 1:]; MODE = A[0]
OUT = "/home/claude/face/frames"; FPS = 30; TOTAL = 26.6; TEX = "/home/claude/face/tex/"
WORDS = json.load(open("/home/claude/face/narration_words.json"))
def wt(word, nth=0):
    hits = [w for w in WORDS if w[0].lower().strip(".,?:!") == word]; return hits[nth][1] if len(hits) > nth else 0.0
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return x * x * x * (x * (6 * x - 15) + 10)
def eout(x): x = clamp(x); return 1 - (1 - x) ** 3
def back(x):
    x = clamp(x); c1 = 1.5; c3 = c1 + 1; return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 720, 1280; sc.render.fps = FPS
ee = sc.eevee; ee.taa_render_samples = 6; ee.use_gtao = True; ee.gtao_distance = 0.6; ee.gtao_factor = 1.2
ee.use_bloom = True; ee.bloom_intensity = 0.04; ee.bloom_threshold = 1.6; ee.bloom_radius = 5.5
ee.use_ssr = False; ee.use_ssr_refraction = False; ee.use_soft_shadows = True; ee.shadow_cube_size = "512"; ee.shadow_cascade_size = "1024"
sc.view_settings.view_transform = "Standard"
sc.render.image_settings.file_format = "PNG"; sc.render.use_persistent_data = True
W_ = bpy.data.worlds.new("w"); sc.world = W_; W_.use_nodes = True
bg = W_.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.9, 0.28, 0.07, 1); bg.inputs[1].default_value = 0.55

# ---------------- materials ----------------
def M(name, col, rough=0.5, metal=0.0, emit=None, es=0.0, alpha=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if emit: b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = es
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha; m.blend_method = "BLEND"; m.shadow_method = "NONE"; m.show_transparent_back = False
    return m
def TM(name, path, es=1.0, rough=0.4):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(path); tx.interpolation = "Smart"
    nt.links.new(tx.outputs[0], b.inputs["Base Color"]); nt.links.new(tx.outputs[0], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = es; b.inputs["Roughness"].default_value = rough; return m
GRAPH = M("graph", (0.035, 0.035, 0.04), 0.28, 0.85)
STEEL = M("steel", (0.45, 0.45, 0.48), 0.32, 1.0)
DSTEEL = M("dsteel", (0.12, 0.12, 0.13), 0.4, 0.9)
FLOOR = M("floor", (0.9, 0.2, 0.03), 0.5)
REDP = M("redp", (0.55, 0.025, 0.03), 0.38)
REDG = M("redg", (0.9, 0.05, 0.06), 0.4, 0.0, (1.0, 0.06, 0.08), 7.0)
WHITE = M("white", (0.78, 0.78, 0.78), 0.55)
GREYP = M("greyp", (0.36, 0.36, 0.37), 0.6)
GOLD = M("gold", (1.0, 0.62, 0.22), 0.22, 1.0)
CASH = M("cash", (0.70, 0.71, 0.66), 0.65)
WOOD = M("wood", (0.30, 0.16, 0.08), 0.7)
GLASS = M("glass", (0.85, 0.9, 0.95), 0.03, 0.0, alpha=0.16)
CARD = M("card", (0.42, 0.27, 0.15), 0.8)
BLACKM = M("blackm", (0.01, 0.01, 0.012), 0.35)
HAZ = M("haz", (0.8, 0.05, 0.06), 0.5, 0.0, (1.0, 0.1, 0.1), 0.6)

# ---------------- primitives ----------------
def link(o, parent=None, mat=None):
    if mat:
        o.data.materials.clear(); o.data.materials.append(mat)
    if parent: o.parent = parent
    return o
def box(name, size, loc=(0, 0, 0), mat=WHITE, parent=None, bevel=0.0, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel > 0:
        md = o.modifiers.new("b", "BEVEL"); md.width = bevel; md.segments = 3; md.limit_method = "ANGLE"
    bpy.ops.object.shade_smooth() if bevel > 0 else None
    return link(o, parent, mat)
def cyl(name, r, d, loc=(0, 0, 0), mat=WHITE, parent=None, rot=(0, 0, 0), verts=40):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d, location=loc, rotation=rot, vertices=verts); o = bpy.context.object; o.name = name
    bpy.ops.object.shade_smooth(); return link(o, parent, mat)
def sph(name, r, loc=(0, 0, 0), mat=WHITE, parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=24, ring_count=12); o = bpy.context.object; o.name = name
    bpy.ops.object.shade_smooth(); return link(o, parent, mat)
def plane(name, w, h, loc, mat, parent=None, rot=(math.pi / 2, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.name = name; o.scale = (w, h, 1)
    return link(o, parent, mat)
def root(name, loc=(0, 0, 0), rz=0.0):
    e = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(e); e.location = loc; e.rotation_euler = (0, 0, rz); return e
def rrect_prism(name, w, h, d, r, mat, parent=None, seg=8):
    P = []
    for cx, cz, a0 in ((w / 2 - r, h / 2 - r, 0), (-(w / 2 - r), h / 2 - r, 90), (-(w / 2 - r), -(h / 2 - r), 180), (w / 2 - r, -(h / 2 - r), 270)):
        for k in range(seg + 1):
            a = math.radians(a0 + 90 * k / seg); P.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    n = len(P); vs = [(x, -d / 2, z) for x, z in P] + [(x, d / 2, z) for x, z in P]
    fs = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    md = o.modifiers.new("b", "BEVEL"); md.width = 0.02; md.segments = 3; md.limit_method = "ANGLE"
    for p in me.polygons: p.use_smooth = False
    return link(o, parent, mat)

# person mesh (shared): body capsule + head, ~0.22 tall
def person_mesh():
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=14, radius1=0.036, radius2=0.03, depth=0.13, matrix=__import__("mathutils").Matrix.Translation((0, 0, 0.085)))
    bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=8, radius=0.033, matrix=__import__("mathutils").Matrix.Translation((0, 0, 0.19)))
    bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.016, radius2=0.014, depth=0.04, matrix=__import__("mathutils").Matrix.Translation((0.016, 0, 0.012)))
    bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.016, radius2=0.014, depth=0.04, matrix=__import__("mathutils").Matrix.Translation((-0.016, 0, 0.012)))
    me = bpy.data.meshes.new("person"); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(WHITE); return me
PM = person_mesh()
PEOPLE = []
def person(loc, parent=None, mat=WHITE, rz=None):
    o = bpy.data.objects.new("p", PM); bpy.context.collection.objects.link(o); o.location = loc
    o.rotation_euler = (0, 0, rz if rz is not None else random.uniform(-math.pi, math.pi))
    o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = mat
    if parent: o.parent = parent
    PEOPLE.append(o); return o

def TMA(name, path, es=1.0):  # texture with alpha (coin faces)
    m = TM(name, path, es); nt = m.node_tree; b = nt.nodes["Principled BSDF"]; tx = [n for n in nt.nodes if n.type == "TEX_IMAGE"][0]
    nt.links.new(tx.outputs["Alpha"], b.inputs["Alpha"]); m.blend_method = "CLIP"; m.shadow_method = "CLIP"; return m
SILVER = M("silver", (0.75, 0.75, 0.78), 0.25, 1.0)
CONC = M("conc", (0.42, 0.4, 0.38), 0.85)
WARM = M("warm", (1.0, 0.75, 0.45), 0.4, 0.0, (1.0, 0.62, 0.3), 5.0)
GHOST = M("ghost", (0.9, 0.9, 0.95), 0.1, 0.0, (1.0, 0.95, 0.95), 0.6, alpha=0.18)
# --- EV palette: one electric accent (cyan), copper, heat orange ---
CYAN = M("cyan", (0.1, 0.75, 0.95), 0.3, 0.0, (0.15, 0.75, 1.0), 6.0)
CYAND = M("cyand", (0.05, 0.25, 0.32), 0.3, 0.0, (0.1, 0.5, 0.7), 0.8)
COPPER = M("copper", (0.80, 0.42, 0.22), 0.3, 1.0)
COPG = M("copg", (0.9, 0.5, 0.25), 0.3, 0.6, (0.2, 0.8, 1.0), 4.0)
HEAT = M("heat", (1.0, 0.45, 0.1), 0.5, 0.0, (1.0, 0.4, 0.08), 14.0, alpha=0.6)
TIRE = M("tire", (0.012, 0.012, 0.014), 0.75)
CELLW = M("cellw", (0.72, 0.72, 0.74), 0.35, 0.3)
BODYG = M("bodyg", (0.85, 0.88, 0.92), 0.05, 0.0, alpha=0.22)
ASPH = M("asph", (0.05, 0.05, 0.055), 0.85)
SHELL = M("shell", (0.84, 0.84, 0.82), 0.32, 0.0)
FABRIC = M("fabric", (0.36, 0.36, 0.37), 0.95, 0.0)
VISOR = M("visor", (0.01, 0.01, 0.012), 0.06, 0.6)
EYE = M("eye", (0.8, 0.9, 1.0), 0.3, 0.0, (0.75, 0.9, 1.0), 5.0)
EYEOFF = M("eyeoff", (0.05, 0.05, 0.06), 0.3)
SCAN = M("scan", (0.2, 0.7, 1.0), 0.3, 0.0, (0.3, 0.75, 1.0), 2.5, alpha=0.18)
TENDON = M("tendon", (0.9, 0.88, 0.8), 0.6)
ZSLAB = M("zslab", (0.03, 0.03, 0.034), 0.55, 0.2)
# --- fusion palette: plasma pink (topic colour), sea teal (muted), sun orange ---
PLASMA = M("plasma", (1.0, 0.4, 0.8), 0.3, 0.0, (1.0, 0.32, 0.72), 9.0, alpha=0.55)
PLCORE = M("plcore", (1.0, 0.8, 0.95), 0.3, 0.0, (1.0, 0.62, 0.9), 22.0)
PLFIL = M("plfil", (1.0, 0.6, 0.9), 0.3, 0.0, (1.0, 0.5, 0.85), 16.0)
WATER = M("water", (0.06, 0.3, 0.36), 0.05, 0.0, (0.02, 0.12, 0.15), 0.4, alpha=0.62)
SUNM = M("sunm", (1.0, 0.55, 0.15), 0.4, 0.0, (1.0, 0.45, 0.1), 9.0)
COAL = M("coal", (0.015, 0.015, 0.017), 0.3, 0.2)
BEAM = M("beam", (1.0, 0.1, 0.1), 0.3, 0.0, (1.0, 0.08, 0.08), 18.0, alpha=0.7)
WINOFF = M("winoff", (0.05, 0.05, 0.06), 0.4)
WINON = M("winon", (1.0, 0.8, 0.5), 0.4, 0.0, (1.0, 0.72, 0.4), 6.0)
STEAM = M("steam", (0.95, 0.95, 0.95), 0.6, 0.0, (1, 1, 1), 0.3, alpha=0.45)
FLASH = M("flash", (1, 0.9, 0.95), 0.3, 0.0, (1.0, 0.75, 0.9), 14.0, alpha=0.6)
PROT = M("prot", (0.75, 0.04, 0.05), 0.35, 0.0, (1.0, 0.05, 0.06), 1.2)
NEUT = M("neut", (0.85, 0.85, 0.84), 0.35)
DGLASS = M("dglass", (0.85, 0.9, 0.95), 0.02, 0.0, alpha=0.11)
# --- ANC palette: red = noise, white = anti-noise, muted teal = calm/silence, muted sky blue globe ---
NOISE = M("noise", (0.7, 0.04, 0.05), 0.35, 0.0, (1.0, 0.06, 0.06), 2.5)
ANTI = M("anti", (0.9, 0.9, 0.88), 0.35, 0.0, (1, 1, 1), 1.2)
CALM = M("calm", (0.12, 0.34, 0.36), 0.4, 0.0, (0.2, 0.6, 0.62), 0.6)
AIRP = M("airp", (0.85, 0.85, 0.85), 0.3, 0.0, (0.9, 0.9, 1.0), 0.4)
GLOBE = M("globe", (0.1, 0.22, 0.28), 0.5)
CUSH = M("cush", (0.06, 0.06, 0.07), 0.85)
DGLASS = M("dglass3", (0.85, 0.9, 0.95), 0.02, 0.0, alpha=0.12)
RINGW = M("ringw", (1, 1, 1), 0.3, 0.0, (1, 1, 1), 1.2, alpha=0.3)
# --- microwave palette: red = microwaves/heat, muted warm orange = food, muted blue = cold ---
FOOD = M("food", (0.55, 0.26, 0.09), 0.6)
FOODHOT = M("foodhot", (0.45, 0.05, 0.04), 0.55, 0.0, (1.0, 0.1, 0.05), 0.0)
COLD = M("cold", (0.12, 0.24, 0.36), 0.5, 0.0, (0.2, 0.4, 0.6), 0.3)
OXY = M("oxy", (0.6, 0.04, 0.05), 0.35, 0.0, (1, 0.08, 0.06), 0.0)
HYD = M("hyd", (0.82, 0.82, 0.82), 0.45)
CHOC = M("choc", (0.16, 0.07, 0.03), 0.5)
WRAP = M("wrap", (0.7, 0.05, 0.06), 0.4)
POP = M("pop", (0.95, 0.93, 0.85), 0.7)
LIGHT = M("light", (1, 0.95, 0.85), 0.3, 0.0, (1, 0.92, 0.75), 6.0)
PLUSM = M("plusm", (0.9, 0.05, 0.06), 0.4, 0.0, (1, 0.06, 0.06), 4.0)
MINUSM = M("minusm", (0.85, 0.85, 0.85), 0.4, 0.0, (1, 1, 1), 1.5)
ALU = M("alu", (0.62, 0.62, 0.64), 0.4, 0.0)
# --- cold palette: muted ice blue = cold/electrolyte, white = ions, red = electrons/danger, warm orange = heat ---
ICE = M("ice", (0.35, 0.55, 0.65), 0.1, 0.0, (0.3, 0.55, 0.7), 0.15, alpha=0.35)
FROST = M("frost", (0.75, 0.85, 0.92), 0.4, 0.0, (0.6, 0.8, 1.0), 0.6)
ION = M("ion", (0.95, 0.95, 0.95), 0.3, 0.0, (1, 1, 1), 3.0)
SCREEN = M("screen", (0.9, 0.92, 0.95), 0.2, 0.0, (0.85, 0.9, 1.0), 2.0)
BARM = M("barm", (0.9, 0.9, 0.9), 0.3, 0.0, (1, 1, 1), 4.0)
HONEY = M("honey", (0.7, 0.38, 0.05), 0.15, 0.0, (0.5, 0.25, 0.02), 0.3, alpha=0.8)
SWELL = M("swell", (0.6, 0.6, 0.62), 0.3, 0.4)
random.seed(3)
bpy.ops.mesh.primitive_plane_add(size=120, location=(0, 0, 0)); link(bpy.context.object, None, FLOOR)
RING = 7.0
def zone_at(deg, r=RING): a = math.radians(deg); return Vector((r * math.cos(a), r * math.sin(a), 0))
bpy.ops.object.light_add(type="SUN"); SUNL = bpy.context.object; SUNL.data.energy = 1.5; SUNL.data.angle = math.radians(14)
SUNL.data.color = (1.0, 0.93, 0.84); SUNL.rotation_euler = (math.radians(50), 0, math.radians(-35))
for deg, col, en in ((-60, (1, 0.86, 0.74), 780), (60, (0.88, 0.92, 1.0), 560), (180, (1, 0.82, 0.7), 560)):
    bpy.ops.object.light_add(type="AREA"); L = bpy.context.object; L.data.size = 9; L.data.energy = en; L.data.color = col
    p = zone_at(deg, 15); L.location = (p.x, p.y, 9); d = Vector((0, 0, 1.0)) - L.location; L.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
def slab(name, parent, w=4.8, d=3.2, h=0.12, r=0.3):
    o = rrect_prism(name, w, d, h, r, ZSLAB, parent); o.rotation_euler = (math.pi / 2, 0, 0); o.location = (0, 0, h / 2)
    box(name + "rim", (w - 0.2, 0.04, 0.02), (0, -d / 2 + 0.02, h), REDG, parent)
def piv(name, parent, loc):
    p = root(name); p.parent = parent; p.location = loc; return p
def mesh_obj(name, vs, fs, mat, parent=None, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.update()
    for p in me.polygons: p.use_smooth = smooth
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return link(o, parent, mat)
def torus_arc(name, R, r, a0, a1, mat, parent=None, th=0.03, nu=48, nv=24):
    """hollow torus section from angle a0..a1 (deg) with wall thickness th and capped ends (cutaway)"""
    vs = []; fs = []
    for layer, rr in enumerate((r, r - th)):
        for i in range(nu + 1):
            u = math.radians(a0 + (a1 - a0) * i / nu)
            for j in range(nv):
                v = 2 * math.pi * j / nv
                vs.append(((R + rr * math.cos(v)) * math.cos(u), (R + rr * math.cos(v)) * math.sin(u), rr * math.sin(v)))
    off = (nu + 1) * nv
    for layer in (0, 1):
        b = layer * off
        for i in range(nu):
            for j in range(nv):
                a, c = b + i * nv + j, b + i * nv + (j + 1) % nv
                f = (a, c, c + nv, a + nv); fs.append(f if layer == 0 else f[::-1])
    for i in (0, nu):
        for j in range(nv):
            a, c = i * nv + j, i * nv + (j + 1) % nv
            f = (a, c, off + c, off + a); fs.append(f if i == nu else f[::-1])
    return mesh_obj(name, vs, fs, mat, parent)
def tube_path(name, pts, rad, mat, parent=None, closed=False):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = rad; cu.bevel_resolution = 3
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for k, p in enumerate(pts): sp.points[k].co = (*p, 1)
    sp.use_cyclic_u = closed
    o = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(o); o.data.materials.append(mat)
    if parent: o.parent = parent
    return o

def ring(name, R, r, loc, mat, parent, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=64, minor_segments=10, location=loc)
    o = link(bpy.context.object, parent, mat); o.rotation_euler = rot
    for p in o.data.polygons: p.use_smooth = True
    return o
from mathutils import noise
from mathutils import Matrix
ADV = {'A': 0.806, 'B': 0.773, 'C': 0.737, 'D': 0.826, 'E': 0.673, 'F': 0.644, 'G': 0.769, 'H': 0.804, 'I': 0.35, 'J': 0.574, 'K': 0.765, 'L': 0.617, 'M': 0.954, 'N': 0.804, 'O': 0.848, 'P': 0.743, 'Q': 0.848, 'R': 0.745, 'S': 0.657, 'T': 0.654, 'U': 0.784, 'V': 0.786, 'W': 1.206, 'X': 0.762, 'Y': 0.71, 'Z': 0.687, '0': 0.692, '1': 0.418, '2': 0.608, '3': 0.614, '4': 0.712, '5': 0.619, '6': 0.661, '7': 0.645, '8': 0.678, '9': 0.661, ' ': 0.3, '%': 0.917, '+': 0.62, ',': 0.304}
CREAM = M("cream", (0.86, 0.86, 0.88), 0.2, 0.15)
OFFW = M("offw", (0.95, 0.95, 0.96), 0.18)
PINK = M("pink", (0.92, 0.47, 0.47), 0.2, 0.0, (1.0, 0.18, 0.16), 0.03)
PINKD = M("pinkd", (0.78, 0.25, 0.28), 0.28)
TYPEW = M("typew", (0.97, 0.97, 0.98), 0.16, 0.0, (1, 1, 1), 0.2)
TYPEB = M('typeb', (0.98, 0.95, 0.9), 0.3, 0.0, (1, 0.94, 0.86), 0.55)
TYPER = M("typer", (0.7, 0.01, 0.018), 0.16, 0.0, (0.9, 0.01, 0.02), 0.15)
TYPEK = M("typek", (0.95, 0.95, 0.96), 0.2, 0.0, (1, 1, 1), 0.12)
FIRE = M("fire", (1.0, 0.75, 0.3), 0.3, 0.0, (1.0, 0.62, 0.18), 7.0)
SPARKM = M("sparkm", (1.0, 0.3, 0.3), 0.3, 0.0, (1.0, 0.12, 0.12), 10.0)
LITC = M("litc", (0.85, 0.01, 0.02), 0.18, 0.0, (1.0, 0.015, 0.03), 1.1)
AMBER = M("amber", (1.0, 0.72, 0.3), 0.02, 0.0, (1.0, 0.5, 0.1), 0.6, alpha=0.3)
BRASS = M("brass", (0.82, 0.82, 0.85), 0.16, 1.0)
ORNG = M("orng", (0.75, 0.01, 0.02), 0.2, 0.0, (1.0, 0.02, 0.03), 0.5)
CASEK = M("casek", (0.03, 0.03, 0.04), 0.18)
RGB1 = M("rgb1", (0.1, 0.5, 1.0), 0.3, 0.0, (0.03, 0.35, 1.0), 2.0)
RGB2 = M("rgb2", (0.3, 0.9, 1.0), 0.3, 0.0, (0.1, 0.8, 1.0), 1.6)
NEUR = M("neur", (0.75, 0.02, 0.03), 0.2, 0.0, (1.0, 0.03, 0.04), 0.9)
FLOORB = FLOOR.node_tree.nodes["Principled BSDF"]
# ---- seamless studio cove (lathe): flat floor that curves up into the wall ----
prof = [(12.0 + 0.5 * k, 0.002) for k in range(9)] + [(16 + 6 * math.sin(math.radians(a)), 6 - 6 * math.cos(math.radians(a))) for a in range(6, 91, 6)] + [(22, 30)]
vs, fs = [], []; NS = 96
for r_, z_ in prof:
    for j in range(NS): a = 2 * math.pi * j / NS; vs.append((r_ * math.cos(a), r_ * math.sin(a), z_))
for i in range(len(prof) - 1):
    for j in range(NS): j2 = (j + 1) % NS; fs.append((i * NS + j, i * NS + j2, (i + 1) * NS + j2, (i + 1) * NS + j))
COVEM = FLOOR.copy(); COVEM.name = "covem"; COVEM.shadow_method = "NONE"; COVEB = COVEM.node_tree.nodes["Principled BSDF"]
mesh_obj("cove", vs, fs, COVEM)
PEDM = M("pedm", (0.012, 0.012, 0.014), 0.12, 0.3); RIM = M("rim", (1, 0.1, 0.1), 0.3, 0.0, (1.0, 0.012, 0.03), 1.7)
bpy.ops.object.light_add(type="AREA"); KEY = bpy.context.object; KEY.data.size = 3.2; KEY.data.color = (1.0, 0.97, 0.95); KEY.data.use_shadow = False
SILV = M("silv", (0.86, 0.86, 0.89), 0.14, 1.0); GLS = M("gls", (0.9, 0.94, 1.0), 0.03, 0.0, (0.8, 0.85, 1.0), 0.05, alpha=0.24)
# world used for reflections: soft white studio strips over dark red, so silver and glass have something to reflect
nt = W_.node_tree; tc = nt.nodes.new("ShaderNodeTexCoord"); sx = nt.nodes.new("ShaderNodeSeparateXYZ"); rp = nt.nodes.new("ShaderNodeValToRGB"); mr = nt.nodes.new("ShaderNodeMapRange")
mr.inputs[1].default_value = -1; nt.links.new(tc.outputs["Generated"], sx.inputs[0]); nt.links.new(sx.outputs[2], mr.inputs[0]); nt.links.new(mr.outputs[0], rp.inputs[0]); nt.links.new(rp.outputs[0], bg.inputs[0])
cr = rp.color_ramp; cr.elements[0].position = 0.0; cr.elements[0].color = (0.05, 0.004, 0.006, 1); cr.elements[1].position = 1.0; cr.elements[1].color = (0.9, 0.9, 0.95, 1)
for ps, c_ in ((0.47, (0.16, 0.01, 0.015, 1)), (0.56, (0.3, 0.03, 0.035, 1)), (0.61, (1.5, 1.45, 1.45, 1)), (0.7, (1.5, 1.45, 1.45, 1)), (0.76, (0.25, 0.06, 0.07, 1))): e = cr.elements.new(ps); e.color = c_
# floor / wall gradient by height
GRADS = []
for m_ in (FLOOR, COVEM):
    n_ = m_.node_tree; b_ = n_.nodes["Principled BSDF"]; ge = n_.nodes.new("ShaderNodeNewGeometry"); sp_ = n_.nodes.new("ShaderNodeSeparateXYZ"); mp = n_.nodes.new("ShaderNodeMapRange"); mx = n_.nodes.new("ShaderNodeMixRGB")
    mp.interpolation_type = "SMOOTHSTEP"; mp.inputs[1].default_value = 0.0; mp.inputs[2].default_value = 9.0
    n_.links.new(ge.outputs["Position"], sp_.inputs[0]); n_.links.new(sp_.outputs[2], mp.inputs[0]); n_.links.new(mp.outputs[0], mx.inputs[0])
    n_.links.new(mx.outputs[0], b_.inputs["Base Color"]); n_.links.new(mx.outputs[0], b_.inputs["Emission Color"]); b_.inputs["Emission Strength"].default_value = 0.25; b_.inputs["Roughness"].default_value = 0.45; b_.inputs["Specular IOR Level"].default_value = 0.05; GRADS.append(mx)
def dup(src, parent, loc, mat=None, rot=(0, 0, 0), s=1.0):
    o = src.copy(); bpy.context.collection.objects.link(o); o.parent = parent; o.location = loc; o.rotation_euler = rot; o.scale = (s, s, s)
    if mat:
        o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = mat
    return o
def omat(o, m):
    if o.material_slots[0].material != m: o.material_slots[0].material = m
FONT = bpy.data.fonts.load("/home/claude/face/type.ttf")
def glyph(ch, size, mat, ext, parent):
    size = size * 0.625 / KADV
    bpy.ops.object.text_add(location=(0, 0, 0)); o = bpy.context.object; d = o.data
    d.body = ch; d.size = size; d.extrude = ext; d.bevel_depth = size * 0.018; d.bevel_resolution = 2; d.align_x = "CENTER"; d.font = FONT; d.resolution_u = 8
    d.materials.append(mat); o.parent = parent; o.rotation_euler = (math.pi / 2, 0, 0); return o
def _w(txt):
    bpy.ops.object.text_add(); o = bpy.context.object; o.data.body = txt; o.data.font = FONT; bpy.context.view_layer.update(); w = o.dimensions.x; bpy.data.objects.remove(o); return w
KADV = (_w("HHHHH") - _w("HHHH")) / ADV["H"]; print("KADV", KADV)
class Type3D:
    """extruded word; every letter is its own object so letters can drop in one after another"""
    def __init__(s, name, txt, parent, loc, size, mat, ext=None, track=0.0):
        s.r = root(name); s.r.parent = parent; s.r.location = loc; s.ch = []; s.size = size
        ext = ext if ext is not None else size * 0.13
        w = [ADV[c] * size * 0.638 + track for c in txt]; x = -sum(w) / 2
        for c, a in zip(txt, w):
            if c != " ": s.ch.append((glyph(c, size, mat, ext, s.r), x + a / 2))
            x += a
    def show(s, t, t0, t1=99, fall=1.6, st=0.05, instant=False):
        for k, (o, x) in enumerate(s.ch):
            u = (t - t0 - k * st) / 0.55
            if instant: u = 9
            v = (t - t1 - k * 0.02) / 0.22
            hd = u <= 0 or v >= 1; o.hide_render = hd
            if hd: continue
            if u < 0.5: z = fall * (1 - (u / 0.5) ** 2); q = 1.12
            elif u < 0.8: q_ = (u - 0.5) / 0.3; z = fall * 0.10 * 4 * q_ * (1 - q_); q = 0.86 + 0.14 * q_
            elif u < 1.0: q_ = (u - 0.8) / 0.2; z = fall * 0.02 * 4 * q_ * (1 - q_); q = 1.0
            else: z = 0; q = 1.0
            e = 1 - max(0, v) ** 2
            o.location = (x, 0, z); o.scale = (e / math.sqrt(q) , e * q, e)
def pedestal(name, parent, r=1.05, h=0.32, loc=(0, 0, 0), mat=None):
    c = cyl(name, r, h, (loc[0], loc[1], loc[2] + h / 2), SILV if mat else PEDM, parent, verts=96); ring(name + 'rm', r + 0.004, 0.014, (loc[0], loc[1], loc[2] + (h - 0.06 if not mat else 0.03)), RIM, parent)
    m = c.modifiers.new("b", "BEVEL"); m.width = 0.045; m.segments = 4; m.limit_method = "ANGLE"; c.data.use_auto_smooth = True
    return c
import numpy as np
from mathutils.bvhtree import BVHTree
rng = np.random.default_rng(4); ND = 10000
CEN = root("centre"); HZ = 1.42
pedestal("ped", CEN, 1.0, 0.3)
# ---------------- head: open-licence canonical face mesh + skull + neck, fused by voxel remesh ----------------
def load_face(S=0.094):
    V, F_ = [], []
    for l in open("/home/claude/face/face.obj"):
        q = l.split()
        if not q: continue
        if q[0] == "v": x, y, z = map(float, q[1:4]); V.append((x * S, -(z - 2.0) * S, y * S))
        if q[0] == "f": F_.append(tuple(int(k.split("/")[0]) - 1 for k in q[1:4]))
    return V, F_
FV, FF = load_face(); fa = np.array(FV); print("FACE", fa.min(0), fa.max(0))
HEADM = M("headm", (0.05, 0.006, 0.009), 0.4, 0.25); HEADM.blend_method = "HASHED"; HEADM.shadow_method = "HASHED"
fo = mesh_obj("facem", FV, FF, HEADM); m_ = fo.modifiers.new("s", "SUBSURF"); m_.levels = 2; m_.render_levels = 2
m_ = fo.modifiers.new("so", "SOLIDIFY"); m_.thickness = 0.3; m_.offset = -1
def ell(n, r, loc, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=loc, segments=96, ring_count=64); o = link(bpy.context.object, None, HEADM); o.scale = r; o.rotation_euler = rot; return o
parts = [fo, ell("sk", (0.68, 0.83, 0.77), (0, 0.38, 0.38)), ell("jw", (0.555, 0.555, 0.54), (0, 0.225, -0.31)), cyl("nk", 0.36, 0.95, (0, 0.38, -0.9), HEADM, None, (0.12, 0, 0), 48)]
for sx in (-1, 1): parts.append(ell(f"er{sx}", (0.065, 0.15, 0.215), (sx * 0.71, 0.29, 0.045), (0.15, 0, sx * 0.35)))
bpy.context.view_layer.update(); bm = bmesh.new(); dg = bpy.context.evaluated_depsgraph_get()
for o in parts:
    e = o.evaluated_get(dg); me = e.to_mesh(); me.transform(o.matrix_world); bm.from_mesh(me)
me = bpy.data.meshes.new("head"); bm.to_mesh(me); bm.free()
for o in parts: bpy.data.objects.remove(o)
HEAD = bpy.data.objects.new("head", me); bpy.context.collection.objects.link(HEAD); HEAD.data.materials.append(HEADM); HEAD.data.polygons.foreach_set("material_index", [0] * len(me.polygons))
m_ = HEAD.modifiers.new("r", "REMESH"); m_.mode = "VOXEL"; m_.voxel_size = 0.018; m_.use_smooth_shade = True
m_ = HEAD.modifiers.new("sm", "SMOOTH"); m_.factor = 0.5; m_.iterations = 7
bpy.context.view_layer.update(); e = HEAD.evaluated_get(bpy.context.evaluated_depsgraph_get()); me2 = bpy.data.meshes.new_from_object(e)
bpy.data.objects.remove(HEAD); HEAD = bpy.data.objects.new("head", me2); bpy.context.collection.objects.link(HEAD)
for p in me2.polygons: p.use_smooth = True
me2.materials.clear(); me2.materials.append(HEADM)
# flat cut of the neck on the pedestal
bm = bmesh.new(); bm.from_mesh(me2); r_ = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0.305 - HZ), plane_no=(0, 0, -1), clear_outer=True); bm.to_mesh(me2); bm.free()
HR = root("hr"); HR.parent = CEN; HR.location = (0, 0, HZ); HR.rotation_euler = (0, 0, math.radians(-12)); HEAD.parent = HR
# ---------------- phone (generic) ----------------
PHONE0 = Vector((-0.76, -1.75, 1.05)); PH = root("ph"); PH.parent = CEN; PH.location = PHONE0
d_ = Vector((0, -0.2, 1.5)) - PHONE0; PH.rotation_euler = (math.atan2(d_.z, math.hypot(d_.x, d_.y)), 0, math.atan2(d_.y, d_.x) - math.pi / 2)
SCRM = M("scrm", (0.02, 0.004, 0.006), 0.08, 0.0, (0.8, 0.01, 0.02), 0.35); LENS = M("lensm", (0.01, 0.01, 0.02), 0.05, 0.4)
rrect_prism("phb", 0.5, 1.02, 0.065, 0.09, SILV, PH); rrect_prism("phs", 0.46, 0.98, 0.012, 0.075, SCRM, PH).location = (0, 0.036, 0); rrect_prism("phk", 0.45, 0.97, 0.012, 0.072, CASEK, PH).location = (0, -0.036, 0)
rrect_prism("phn", 0.17, 0.04, 0.008, 0.019, BLACKM, PH).location = (0, 0.045, 0.43)
PROJ = cyl("php", 0.011, 0.006, (0.05, 0.05, 0.43), REDG, PH, (math.pi / 2, 0, 0), 20); cyl("phc", 0.012, 0.006, (-0.05, 0.05, 0.43), LENS, PH, (math.pi / 2, 0, 0), 20)
for k, (x, z) in enumerate(((-0.13, 0.36), (-0.13, 0.22))): cyl(f"phl{k}", 0.055, 0.02, (x, -0.048, z), LENS, PH, (math.pi / 2, 0, 0), 32); ring(f"phr{k}", 0.055, 0.007, (x, -0.055, z), SILV, PH, (math.pi / 2, 0, 0))
bpy.context.view_layer.update(); PJ = PH.matrix_world @ Vector((0.05, 0.056, 0.43))
# ---------------- dot targets ----------------
def tris(o):
    bpy.context.view_layer.update(); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh(); me.calc_loop_triangles(); w = np.array(o.matrix_world)
    v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3) @ w[:3, :3].T + w[:3, 3]
    t = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); return v, t.reshape(-1, 3)
def sample(o, n, off=0.008):
    v, t = tris(o); a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]; nr = np.cross(b - a, c - a); ar = np.linalg.norm(nr, axis=1); k = rng.choice(len(t), n, p=ar / ar.sum())
    u, w = rng.random(n), rng.random(n); f = u + w > 1; u[f], w[f] = 1 - u[f], 1 - w[f]
    return a[k] + (b[k] - a[k]) * u[:, None] + (c[k] - a[k]) * w[:, None] + nr[k] / ar[k][:, None] * off
v, t = tris(HEAD); BV = BVHTree.FromPolygons([tuple(x) for x in v], [tuple(int(j) for j in x) for x in t])
ax = (Vector((0, 0, 1.5)) - PJ).normalized(); rt = ax.cross(Vector((0, 0, 1))).normalized(); up = rt.cross(ax); hits = []
st = 0.0078
for i in range(-110, 111):
    for j in range(-110, 111):
        x, y = (i + 0.5 * (j % 2)) * st, j * st * 0.87
        if x * x + y * y > 0.62: continue
        d = (ax + rt * (x + rng.normal(0, 0.0009)) + up * (y + rng.normal(0, 0.0009))).normalized(); h = BV.ray_cast(PJ, d)
        if h[0] is not None and h[0].z > 0.7: hits.append(h[0] + h[1] * 0.006 * (1 if h[1].dot(d) < 0 else -1))
hits = np.array([tuple(h) for h in hits]); print("HITS", len(hits))
FACE = hits[rng.permutation(len(hits))[:ND]] if len(hits) >= ND else np.vstack([hits, hits[rng.integers(0, len(hits), ND - len(hits))]])
rng.shuffle(FACE)
# digits: two panels (scan / saved)
half = ND // 2; DIG = np.load("/home/claude/face/dig.npy"); HALF = np.arange(ND) < half
# padlock
LK = root("lk"); LK.parent = CEN; LK.location = (0, 0, 1.38)
LBODY = M("lbody", (0.72, 0.01, 0.02), 0.15, 0.0, (1.0, 0.01, 0.02), 0.12)
lb = rrect_prism("lkb", 1.12, 0.94, 0.38, 0.16, LBODY, LK); cyl("lkh", 0.085, 0.03, (0, -0.2, 0.07), BLACKM, LK, (math.pi / 2, 0, 0)); box("lkh2", (0.07, 0.03, 0.22), (0, -0.2, -0.06), BLACKM, LK, 0.01)
SH = root("sh"); SH.parent = LK; sp_ = [(-0.33, 0, 0.14)] + [(-0.33 * math.cos(math.pi * k / 24), 0, 0.72 + 0.33 * math.sin(math.pi * k / 24)) for k in range(25)] + [(0.33, 0, 0.5)]
shk = tube_path("shk", [Vector(p) for p in sp_], 0.075, SILV, SH); shk.data.bevel_resolution = 8; shk.data.use_fill_caps = True
for sx in (-1, 1): cyl(f"lkc{sx}", 0.1, 0.03, (sx * 0.33, 0, 0.475), BLACKM, LK, verts=32)
nb = int(ND * 0.62); LOCKP = np.vstack([sample(lb, nb), sample(shk, ND - nb)]); ISSH = np.arange(ND) >= nb
bad = ISSH & (LOCKP[:, 2] < 1.38 + 0.5); LOCKP[bad] = LOCKP[rng.choice(np.nonzero(ISSH & ~bad)[0], bad.sum())]
# flat photo
FL = root("fl"); FL.parent = CEN; FL.location = (0, 0, 1.55)
rrect_prism("flf", 1.72, 2.06, 0.035, 0.05, OFFW, FL); rrect_prism("fli", 1.56, 1.9, 0.012, 0.03, CASEK, FL).location = (0, -0.022, 0)
v0 = np.array(HR.matrix_world.inverted()); FLAT = FACE @ v0[:3, :3].T + v0[:3, 3]; FLAT = np.stack([FLAT[:, 0] * 0.86, np.full(ND, -0.036), (FLAT[:, 2] - 0.05) * 0.86], 1)
FLAT[:, 2] = np.clip(FLAT[:, 2], -0.9, 0.9); FLAT[:, 0] = np.clip(FLAT[:, 0], -0.74, 0.74)
# one in a million: sphere of white dots, one red ball
k_ = np.arange(ND) + 0.5; ph_ = np.arccos(1 - 2 * k_ / ND); th_ = math.pi * (1 + 5 ** 0.5) * k_; SPH = np.stack([np.cos(th_) * np.sin(ph_), np.sin(th_) * np.sin(ph_), np.cos(ph_)], 1) * 0.86; rng.shuffle(SPH)
BALL = root("ball"); BALL.parent = CEN; BALL.location = (0, 0, 1.45); sph("ballc", 0.8, (0, 0, 0), HEADM.copy(), BALL).data.materials[0].blend_method = "OPAQUE"
ONE = sph("one", 0.085, (0.33, -0.80, 0.24), M("onem", (0.9, 0.01, 0.02), 0.2, 0.0, (1.0, 0.012, 0.03), 1.6), BALL)
# ---------------- the dots: one mesh of small octahedra, per-dot brightness and colour ----------------
OC = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float); OF = np.array([(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)])
DME = bpy.data.meshes.new("dots"); DME.from_pydata((rng.random((ND * 6, 3)) * 7 - 3.5).tolist(), [], (OF[None] + 6 * np.arange(ND)[:, None, None]).reshape(-1, 3).tolist()); DOTS = bpy.data.objects.new("dots", DME); bpy.context.collection.objects.link(DOTS)
CA = DME.color_attributes.new("dc", "FLOAT_COLOR", "POINT"); DM = bpy.data.materials.new("dm"); DM.use_nodes = True; n_ = DM.node_tree; n_.nodes.clear()
at = n_.nodes.new("ShaderNodeVertexColor"); at.layer_name = "dc"; em = n_.nodes.new("ShaderNodeEmission"); ou = n_.nodes.new("ShaderNodeOutputMaterial"); n_.links.new(at.outputs[0], em.inputs[0]); n_.links.new(em.outputs[0], ou.inputs[0]); DM.shadow_method = "NONE"; DME.materials.append(DM)
RND = rng.random(ND); RN3 = rng.normal(0, 1, (ND, 3)); RN3 /= np.linalg.norm(RN3, axis=1)[:, None]
def set_dots(P, col, r):
    r = np.broadcast_to(np.asarray(r, float), (ND,)); V = (P[:, None, :] + OC[None] * r[:, None, None]).astype(np.float32); DME.vertices.foreach_set("co", V.ravel())
    c = np.ones((ND, 6, 4), np.float32); c[..., :3] = col[:, None, :]; CA.data.foreach_set("color", c.ravel()); DME.update()
# ---------------- type ----------------
T30 = Type3D("t30", "30,000", CEN, (0, 1.0, 2.68), 0.9, TYPEW)
TDO = Type3D("tdo", "DOTS", CEN, (0, -1.22, 0.02), 0.62, TYPEK)
TIN = Type3D("tin", "INFRARED", CEN, (-1.45, -1.6, 0.02), 0.44, ORNG); TIN.r.rotation_euler = (0, 0, math.radians(-48))
T3D = Type3D("t3d", "3D MAP", CEN, (0, 1.0, 2.62), 0.8, TYPEW)
TMT = Type3D("tmt", "MATCH", CEN, (0, -1.22, 0.02), 0.62, TYPEK)
TFL = Type3D("tfl", "FLAT", CEN, (0, -1.22, 0.02), 0.72, ORNG)
T1I = Type3D("t1i", "1 IN", CEN, (0, 1.05, 2.78), 0.78, TYPEW)
T1M = Type3D("t1m", "1,000,000", CEN, (0, -1.22, 0.02), 0.5, TYPEW)
# ---------------- camera (lens + aperture per key) ----------------
bpy.ops.object.camera_add(); CAM = bpy.context.object; sc.camera = CAM
CAM.data.lens = 32; CAM.data.clip_end = 300; CAM.data.dof.use_dof = True; CAM.data.dof.aperture_fstop = 2.4
K = [(0.0, 0, 10, 2, 0, 0, 1, 30, 2.4), (1.0, 0, 10, 2, 0, 0, 1, 30, 2.4)]
def herm(t, idx):
    ts = [k[0] for k in K]; ps = [k[idx] for k in K]; n = len(K)
    if t <= ts[0]: return ps[0]
    if t >= ts[-1]: return ps[-1]
    i = max(j for j in range(n - 1) if ts[j] <= t)
    def tan(j):
        if j == 0 or j == n - 1: return 0.0
        h0, h1 = ts[j] - ts[j - 1], ts[j + 1] - ts[j]; d0, d1 = (ps[j] - ps[j - 1]) / h0, (ps[j + 1] - ps[j]) / h1
        if d0 * d1 <= 0: return 0.0
        w1, w2 = 2 * h1 + h0, h1 + 2 * h0; return (w1 + w2) / (w1 / d0 + w2 / d1)
    h = ts[i + 1] - ts[i]; u = (t - ts[i]) / h
    return ps[i] * (2 * u ** 3 - 3 * u ** 2 + 1) + tan(i) * h * (u ** 3 - 2 * u ** 2 + u) + ps[i + 1] * (-2 * u ** 3 + 3 * u ** 2) + tan(i + 1) * h * (u ** 3 - u ** 2)
def polar(a, r, z): a = math.radians(a); return Vector((r * math.cos(a), r * math.sin(a), z))
def zw(Zr, local): return Zr.matrix_world @ Vector(local)
def look(cl, tg):
    CAM.location = cl; d = Vector(tg) - Vector(cl); CAM.rotation_euler = d.to_track_quat("-Z", "Y").to_euler(); CAM.data.dof.focus_distance = d.length
def hide(o, h):
    o.hide_render = h
    for ch in o.children_recursive: ch.hide_render = h
def popscale(o, g, base=(1, 1, 1)):
    g = max(g, 0.0); o.scale = (base[0] * max(g, 0.001), base[1] * max(g, 0.001), base[2] * max(g, 0.001)); hide(o, g < 0.01)
def setmat(o, m):
    if o.data.materials[0] != m: o.data.materials[0] = m
def emis(mat, v): mat.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = v
ANCH = {}

C_A = ((0.30, 0.004, 0.008), (0.05, 0.002, 0.003)); C_B = ((0.05, 0.003, 0.005), (0.34, 0.004, 0.009)); C_C = ((0.50, 0.006, 0.011), (0.06, 0.002, 0.003)); C_D = ((0.12, 0.003, 0.006), (0.20, 0.003, 0.006))
w_ = wt
S2 = w_("invisible") - 0.15; S3 = w_("a") - 0.2; S4 = w_("builds") - 0.2; S5 = w_("then") - 0.1; S6 = w_("match") - 0.3; S7 = w_("a", 2) if False else w_("photo") - 0.45; S8 = w_("random") - 0.45; S9 = w_("so", 1) - 0.25
print("CUES", S2, S3, S4, S5, S6, S7, S8, S9)
FRONT = ((0.35, -6.3, 1.75), (-0.17, 0, 1.5))
SHOTS = [
 (0.0, FRONT[0], (0.1, -6.0, 1.7), FRONT[1], (-0.14, 0, 1.5), 40, 5.6, C_A),
 (S2, (-3.9, -4.4, 1.9), (-4.6, -3.6, 1.75), (-0.42, -0.75, 1.35), (-0.4, -0.7, 1.35), 40, 5.6, C_B),
 (S3, (-1.0, -2.75, 1.75), (0.15, -2.7, 1.7), (-0.1, -0.3, 1.84), (0.0, -0.3, 1.8), 44, 4.0, C_B),
 (S4, (2.6, -5.2, 1.9), (0.6, -5.7, 1.75), (0, 0, 1.55), (0, 0, 1.55), 40, 5.6, C_A),
 (S5, (-1.5, -5.5, 1.6), (0.7, -5.6, 1.6), (0, 0, 1.5), (0, 0, 1.5), 40, 5.6, C_D),
 (S6, (0.9, -5.6, 1.75), (0.2, -5.3, 1.65), (0, 0, 1.3), (0, 0, 1.35), 40, 5.6, C_C),
 (S7, (-0.6, -5.9, 1.7), (0.4, -5.6, 1.6), (0, 0, 1.35), (0, 0, 1.35), 40, 5.6, C_B),
 (S8, (1.0, -6.1, 1.7), (0.0, -5.7, 1.65), (0, 0, 1.5), (0, 0, 1.5), 40, 5.6, C_C),
 (S9, (-1.6, -5.7, 1.9), FRONT[0], (0, 0, 1.52), FRONT[1], 40, 5.6, C_A),
]
TR = 0.7
def _pose_at(i, t):
    s = SHOTS[i]; t1 = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else TOTAL; u = clamp((t - s[0]) / max(0.01, t1 - s[0])); u = 1 - (1 - u) ** 1.6
    return Vector(s[1]).lerp(Vector(s[2]), u), Vector(s[3]).lerp(Vector(s[4]), u), s[5], s[6]
def shot(t):
    i = max(k for k in range(len(SHOTS)) if SHOTS[k][0] <= t); c, g, lens, fst = _pose_at(i, t); w = 1.0
    if i > 0 and t < SHOTS[i][0] + TR:
        w = ease((t - SHOTS[i][0]) / TR); c0, g0, l0, f0 = _pose_at(i - 1, SHOTS[i][0] - 1e-3)
        r0, r1 = math.hypot(c0.x, c0.y), math.hypot(c.x, c.y); a0, a1 = math.atan2(c0.y, c0.x), math.atan2(c.y, c.x); r = r0 + (r1 - r0) * w; a = a0 + (a1 - a0) * w
        c = Vector((r * math.cos(a), r * math.sin(a), c0.z + (c.z - c0.z) * w + 0.12 * math.sin(math.pi * w))); g = g0.lerp(g, w); lens = l0 + (lens - l0) * w; fst = f0 + (fst - f0) * w
    k0 = SHOTS[max(0, i - 1)][7]; k1 = SHOTS[i][7]; col = tuple(tuple(a + (b - a) * w for a, b in zip(p, q)) for p, q in zip(k0, k1))
    return c, g, lens, fst, col
def blur_vec(t):
    if t < 0.05 or t + 1 / FPS >= TOTAL: return (0.0, 0.0)
    c, g, lens, *_ = shot(t); c2, g2, l2, *_ = shot(t + 1 / FPS); q = (g2 - c2).to_track_quat("-Z", "Y").to_matrix().transposed()
    p = q @ (g - c2); f = l2 / 36 * 1920; z = max(0.3, -p.z); return (round(f * p.x / z, 1), round(-f * p.y / z, 1))
def punch(t, t0, d=0.45): u = (t - t0) / d; return 0.0 if u <= 0 else back(u)
def E_(x): x = np.clip(x, 0, 1); return x * x * x * (x * (6 * x - 15) + 10)
def rotz(P, a, c=(0, 0)): ca, sa = math.cos(a), math.sin(a); x, y = P[:, 0] - c[0], P[:, 1] - c[1]; return np.stack([c[0] + ca * x - sa * y, c[1] + sa * x + ca * y, P[:, 2]], 1)
WHT = np.array([1.0, 0.95, 0.95]); RD = np.array([1.35, 0.04, 0.07]); PJN = np.array(tuple(PJ))
MO = [(S5, 1.0), (S6 - 0.1, 0.75), (S7, 0.8), (S8, 0.8), (S9, 0.95)]   # morph starts, durations
def lock_lift(t): return 0.2 * back(clamp((t - w_("opens") + 0.05) / 0.45)) if t > w_("opens") - 0.05 else 0.0
def fl_ang(t): return math.radians(-14) + math.radians(88) * float(E_((t - w_("because") + 0.1) / 0.75)) - math.radians(62) * float(E_((t - w_("flat") - 0.12) / 0.6))
def target(k, t):
    """positions, colours, radius of state k at time t"""
    n = np.ones((ND, 1))
    if k in (0, 5):
        P = FACE.copy(); br = np.full(ND, 1.7); red = np.zeros(ND)
        tw = 0.75 + 0.25 * np.sin(t * 4 + RND * 40); br = br * tw
        if k == 0 and t < S4 + 0.3:
            fly = (RND < 0.30) & (t > S2 - 0.2); u = (t * 0.75 + RND * 37.7) % 1.0; g0 = float(E_((t - S2 + 0.2) / 0.5)) * (1 - float(E_((t - S3) / 0.35)))
            P[fly] = PJN + (FACE[fly] - PJN) * (1 - (1 - u[fly, None]) * g0)
            see = 1 - 0.75 * float(E_((t - w_("never") + 0.1) / 0.4)) * (1 - float(E_((t - S3 - 0.15) / 0.45))); br = br * see
            red = red + float(E_((t - w_("infrared") + 0.15) / 0.4)) * (1 - 0.65 * float(E_((t - S3) / 0.5)))
            if t > S3: z0 = 2.55 - 1.9 * ((t - S3 - 0.25) / 2.3); br = br * (0.55 + 3.0 * np.exp(-((FACE[:, 2] - z0) / 0.07) ** 2) + 0.7 * (FACE[:, 2] > z0))
        if k == 0 and t > S4 - 0.1:
            q = float(E_((t - S4) / 0.5)); dep = np.clip((FACE[:, 1] + 0.75) / 1.0, 0, 1); red = red * (1 - q) + q * np.clip(dep * 1.5 - 0.1, 0, 1); br = br * (1 - q) + q * 1.7
            P = rotz(P, q * 0.55 * math.sin((t - S4) * 1.7))
        col = (WHT[None] * (1 - red[:, None]) + RD[None] * red[:, None]) * br[:, None]; return P, col, 0.0062
    if k == 1:
        s = 1 - float(E_((t - w_("against")) / 1.1)); P = DIG.copy(); P[HALF, 0] -= 0.0; P[~HALF, 1] += 0.75 * s; P[~HALF, 0] += 0.42 * s; P[~HALF, 2] += 0.3 * s
        P[HALF, 0] -= 0.12 * s; col = np.where(HALF[:, None], WHT * 1.7, RD * 1.6); g = 1 - s; col = col * (1 - g) + g * WHT * (1.7 + 1.2 * math.exp(-max(0, t - w_("against") - 1.0) * 5)); return P, col, 0.0075
    if k == 2:
        P = LOCKP.copy(); P[ISSH, 2] += lock_lift(t); return P, np.repeat(WHT[None] * 1.5, ND, 0), 0.0052
    if k == 3:
        P = rotz(FLAT, fl_ang(t)); P[:, 2] += 1.55; return P, np.repeat(WHT[None] * 1.4, ND, 0), 0.0066
    if k == 4:
        P = rotz(SPH, 0.35 * (t - S8)); P[:, 2] += 1.45; return P, np.repeat(WHT[None] * 1.25, ND, 0), 0.0075
def pose(t):
    c, g, lens, fst, col = shot(t)
    for g_ in GRADS: g_.inputs[1].default_value = (*col[0], 1); g_.inputs[2].default_value = (*col[1], 1)
    bg.inputs[1].default_value = 0.5
    k = sum(t >= m[0] for m in MO); P, C, R = target(k if k < 5 else 5, t)
    if k > 0:
        t0, du = MO[k - 1]; u = (t - t0) / du
        if u < 1.35:
            P0, C0, R0 = target(k - 1, t); w = E_((u * 1.35 - 0.35 * RND)); b = np.sin(np.pi * w)[:, None]
            Q = P0 + (P - P0) * w[:, None] + b * RN3 * 0.22; Q = rotz(Q, 0) ; ang = b[:, 0] * 0.55; ca, sa = np.cos(ang), np.sin(ang); Q = np.stack([Q[:, 0] * ca - Q[:, 1] * sa, Q[:, 0] * sa + Q[:, 1] * ca, np.maximum(Q[:, 2], 0.36)], 1)
            P = Q; C = C0 + (C - C0) * w[:, None]; R = R0 + (R - R0) * w
    set_dots(P, C, R)
    # solid head: there while the phone scans, dissolves for the 3D map, returns at the end
    a = 1 - float(E_((t - S4 - 0.05) / 0.5)) if t < S8 else float(E_((t - S9 - 0.65) / 0.55)); HEAD.hide_render = a < 0.01; HEADM.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = a
    # phone slides away with the map, back at the end
    s = float(E_((t - S4) / 0.6)) if t < S8 else 1 - float(E_((t - S9 - 0.1) / 0.8)); PH.location = PHONE0 + Vector((-3.2, -0.6, 0)) * s; hide(PH, s > 0.99)
    emis(REDG, 9 + 5 * math.sin(t * 12))
    # padlock grows inside its shell of dots
    p = eout((t - S6 - 0.42) / 0.4) * (1 - float(E_((t - S7 + 0.02) / 0.22))); LK.scale = (max(0.001, p * 0.985),) * 3; hide(LK, p < 0.02); SH.location.z = lock_lift(t)
    p = eout((t - S7 - 0.4) / 0.4) * (1 - float(E_((t - S8 + 0.02) / 0.22))); FL.scale = (max(0.001, p),) * 3; hide(FL, p < 0.02); FL.rotation_euler.z = fl_ang(t)
    p = eout((t - S8 - 0.4) / 0.4) * (1 - float(E_((t - S9 + 0.02) / 0.22))); BALL.scale = (max(0.001, p),) * 3; hide(BALL, p < 0.02); BALL.rotation_euler.z = 0.35 * (t - S8) - 0.55
    q = punch(t, w_("one") - 0.1, 0.4); ONE.scale = (max(0.001, q * (1 + 0.12 * math.sin(t * 7))),) * 3
    if t < 12: T30.show(t, -1, S2 + 0.05, instant=True); TDO.show(t, -1, S2 + 0.05, instant=True)
    else: T30.show(t, S9 + 0.75, st=0.06); TDO.show(t, S9 + 1.15, fall=0.8, st=0.05)
    TIN.show(t, w_("infrared") - 0.3, S3, fall=1.0, st=0.03); T3D.show(t, w_("3d") - 0.3, S5 + 0.05, st=0.05); TMT.show(t, w_("match") - 0.2, S7, fall=1.0)
    TFL.show(t, w_("flat") - 0.3, S8, fall=1.0, st=0.06); T1I.show(t, w_("less") - 0.1, S9, st=0.06); T1M.show(t, w_("million") - 0.45, S9, fall=1.0, st=0.03)
    side = (g - c).cross(Vector((0, 0, 1))).normalized(); KEY.location = c - side * 1.8 + Vector((0, 0, 1.9)); kd = g - KEY.location
    KEY.rotation_euler = kd.to_track_quat("-Z", "Y").to_euler(); KEY.data.energy = 3.2 * max(4.0, kd.length) ** 2
    look(c, g); CAM.data.lens = lens; CAM.data.dof.aperture_fstop = fst
def anchors_px():
    from bpy_extras.object_utils import world_to_camera_view
    bpy.context.view_layer.update(); out = {}
    for k, v in ANCH.items():
        c = world_to_camera_view(sc, CAM, Vector(v))
        if c.z > 0: out[k] = [round(c.x * 1080, 1), round((1 - c.y) * 1920, 1)]
    return out

ee.bloom_intensity = 0.06; ee.bloom_threshold = 1.3
if MODE == "test":
    import time
    os.makedirs("/home/claude/face/test", exist_ok=True)
    for tt in A[1:]:
        t = float(tt); pose(t); sc.render.filepath = f"/home/claude/face/test/t_{t:05.2f}.png"
        t0 = time.time(); bpy.ops.render.render(write_still=True); print("T", t, round(time.time() - t0, 2))
elif MODE == "render":
    os.makedirs(OUT, exist_ok=True); os.makedirs("/home/claude/face/anch", exist_ok=True)
    for fi in range(int(A[1]), int(A[2])):
        path = f"{OUT}/f_{fi:05d}.png"
        if os.path.exists(path): continue
        pose(fi / FPS); json.dump({'v': blur_vec(fi / FPS)}, open(f"/home/claude/face/anch/a_{fi:05d}.json", "w"))
        sc.render.filepath = path; bpy.ops.render.render(write_still=True)
