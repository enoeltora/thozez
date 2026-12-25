# Your brain runs on 20 watts - bright studio look
import bpy, bmesh, math, sys, os, json, random
from mathutils import Vector, Euler
A = sys.argv[sys.argv.index("--") + 1:]; MODE = A[0]
OUT = "/home/claude/red/frames"; FPS = 30; TOTAL = 26.2; TEX = "/home/claude/red/tex/"
WORDS = json.load(open("/home/claude/red/narration_words.json"))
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
FONT = bpy.data.fonts.load("/home/claude/red/type.ttf")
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
# ---- brain: folded surface from noise zero-crossings (gyri / sulci), split hemispheres, cerebellum, stem ----
def brain_mesh():
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=7, radius=1.0)
    for v in bm.verts:
        p = v.co.normalized(); sd = 1 if p.x >= 0 else -1
        q = Vector((abs(p.x) * 1.0, p.y * 1.15, p.z)) * 2.5 + Vector((sd * 7.3, 1.7, 3.1))
        wv = noise.noise_vector(q * 0.8) * 0.55; n = noise.noise(q + wv); n2 = noise.noise(q * 1.7 + wv * 1.5 + Vector((9, 4, 2)))
        groove = math.exp(-(n / 0.085) ** 2) * 0.115 + math.exp(-(n2 / 0.07) ** 2) * 0.05
        mid = math.exp(-(p.x / 0.05) ** 2) * 0.2 * max(0.0, min(1.0, p.z * 2 + 0.7))
        r = 1.0 + 0.03 * noise.noise(q * 0.5) - groove - mid
        x, y, z = p.x * r * 0.74, p.y * r * 1.0, p.z * r * 0.78
        if z < -0.28: z = -0.28 + (z + 0.28) * 0.42
        # temporal lobes bulge low on the sides
        x *= 1 + 0.12 * math.exp(-((p.z + 0.25) / 0.25) ** 2) * math.exp(-((p.y + 0.1) / 0.5) ** 2)
        v.co = (x, y, z)
    me = bpy.data.meshes.new("brain"); bm.to_mesh(me); bm.free()
    for f in me.polygons: f.use_smooth = True
    me.materials.append(PINK); return me
BRM = brain_mesh()
def brain(name, parent, loc, s, rz):
    r = root(name); r.parent = parent; r.location = loc; r.rotation_euler = (0, 0, rz); r.scale = (s, s, s)
    o = bpy.data.objects.new(name + "m", BRM); bpy.context.collection.objects.link(o); o.parent = r
    for k in range(7):
        c = ring(f"{name}cb{k}", 0.30 - 0.035 * abs(k - 3), 0.045, (0, 0.62, -0.40 - 0.05 * (k - 3)), PINKD, r); c.scale = (1.15, 0.8, 1)
    sph(name + "cbc", 0.27, (0, 0.62, -0.4), PINKD, r)
    st = cyl(name + "st", 0.12, 0.5, (0, 0.32, -0.55), PINKD, r, (0.35, 0, 0), 24)
    return r

ZD = {"bulb": -90, "cubes": -18, "tunnel": 54, "clock": 126, "pc": 198}
def Z(k): return root("z_" + k, zone_at(ZD[k]), math.radians(ZD[k] + 90))
# ================= CEN: the brain on a cream pedestal, giant "20" =================
CEN = root("centre")
pedestal("ped", CEN, 1.0, 0.34); pedestal("ped2", CEN, 0.72, 0.2, (0, 0, 0.34), OFFW)
BR0 = brain("br0", CEN, (0, 0, 1.12), 0.72, math.radians(62))
T20 = Type3D("t20", "20", CEN, (0, 0.75, 1.8), 1.75, TYPEW)
TWA = Type3D("twa", "WATTS", CEN, (0, -1.2, 0.02), 0.66, TYPEK)
TAL = Type3D("tal", "ALWAYS", CEN, (0, 0.7, 1.95), 0.72, TYPEW)
TON = Type3D("ton", "ON", CEN, (0, -1.3, 0.02), 0.95, ORNG)
random.seed(5); SPK = []
for k in range(34):
    a, b_ = random.uniform(0, 2 * math.pi), random.uniform(-0.1, 1.3)
    SPK.append((sph(f"sp{k}", 0.022, (0.76 * math.cos(a) * math.cos(b_), 1.02 * math.sin(a) * math.cos(b_), 0.8 * math.sin(b_)), SPARKM, BR0), random.uniform(0, 6.28), random.uniform(3, 7)))
# ================= bulb =================
Z1 = Z("bulb"); pedestal("bp", Z1, 0.95, 0.34)
BU = root("bu"); BU.parent = Z1; BU.location = (0, 0, 0.34)
GOLDB = M("goldb", (0.95, 0.66, 0.28), 0.2, 1.0)
cyl("bbase", 0.2, 0.34, (0, 0, 0.17), GOLDB, BU, verts=48)
for k in range(5): ring(f"bth{k}", 0.205, 0.022, (0, 0, 0.06 + 0.065 * k), GOLDB, BU, (0.06, 0, 0))
gp = [(0.19, 0.34), (0.2, 0.42), (0.27, 0.56), (0.4, 0.74), (0.5, 0.95), (0.52, 1.1), (0.48, 1.28), (0.37, 1.44), (0.2, 1.54), (0.0, 1.57)]
gv, gf = [], []
for r_, z_ in gp:
    for j in range(48): a = 2 * math.pi * j / 48; gv.append((r_ * math.cos(a), r_ * math.sin(a), z_))
for i in range(len(gp) - 1):
    for j in range(48): j2 = (j + 1) % 48; gf.append((i * 48 + j, i * 48 + j2, (i + 1) * 48 + j2, (i + 1) * 48 + j))
gl = mesh_obj("bglass", gv, gf, AMBER, BU); sb = gl.modifiers.new("s", "SUBSURF"); sb.levels = 1; sb.render_levels = 1
for sx in (-1, 1): cyl(f"bw{sx}", 0.012, 0.6, (sx * 0.1, 0, 0.62), BRASS, BU, (0, sx * 0.12, 0), 8)
FIL = tube_path("fil", [Vector((-0.14 + 0.28 * k / 60, 0.04 * math.cos(k * 0.9), 0.93 + 0.05 * math.sin(k * 0.9) + 0.1 * math.sin(math.pi * k / 60))) for k in range(61)], 0.013, FIRE, BU)
bpy.ops.object.light_add(type="POINT"); BL = bpy.context.object; BL.data.color = (1.0, 0.6, 0.25); BL.data.shadow_soft_size = 0.3; BL.data.use_shadow = False; BL.parent = BU; BL.location = (0, 0, 1.0)
RAYS = []
for k in range(14):   # radial burst behind the bulb
    a = 2 * math.pi * k / 14; o = box(f"ray{k}", (0.06, 0.06, 0.24), (0, 0, 0), OFFW, Z1, 0.03); RAYS.append((o, a))
T60 = Type3D("t60", "60 W", Z1, (0, 0.4, 2.4), 0.9, TYPEW)
TOB = Type3D("tob", "OLD BULB", Z1, (0, -1.2, 0.02), 0.46, TYPEK)
# ================= cubes: 100 blocks, 2 light up (weight), then 20 (energy) =================
Z2 = Z("cubes"); cb = box("cbsrc", (0.17, 0.17, 0.17), (0, 0, -50), CREAM, None, 0.03); random.seed(8)
CUBES = []
for i in range(10):
    for j in range(10):
        k = j * 10 + i; o = dup(cb, Z2, (0, 0, 0), CREAM)
        CUBES.append((o, Vector((-0.855 + 0.19 * i, 0, 0.12 + 0.19 * j)), Vector((random.uniform(-3, 3), random.uniform(-3, 2), random.uniform(1, 5))), random.uniform(0, 0.35)))
ORDER = list(range(100)); LIT = [44, 55, 45, 54, 34, 65, 46, 53, 35, 64, 43, 56, 33, 66, 36, 63, 24, 75, 25, 74]
T2 = Type3D("t2", "2%", Z2, (0, 0.1, 2.08), 1.2, TYPEW)
T20P = Type3D("t20p", "20%", Z2, (0, 0.1, 2.08), 1.2, TYPEW)
TWE = Type3D("twe", "OF YOUR WEIGHT", Z2, (0, -1.1, 0.02), 0.265, TYPEK, track=0.004)
TEN = Type3D("ten", "OF YOUR ENERGY", Z2, (0, -1.1, 0.02), 0.265, TYPEK, track=0.004)
# ================= tunnel of tiles with nerve cells =================
Z3 = Z("tunnel"); tl = box("tlsrc", (0.56, 0.6, 0.09), (0, 0, -50), CREAM, None, 0.035); TILES = []
for i in range(14):
    for j in range(16):
        a = 2 * math.pi * (j + 0.5 * (i % 2)) / 16; R_ = 1.62
        o = dup(tl, Z3, (R_ * math.cos(a), -3.4 + 0.68 * i, 1.72 + R_ * math.sin(a)), CREAM, (0, -a + math.pi / 2, 0)); TILES.append((o, i, j))
def neuron(name, parent, loc, s, seed):
    s = 0.6; d_ = math.hypot(loc[0], loc[2] - 1.72); q0 = min(1.0, 1.08 / d_); loc = (loc[0] * q0, loc[1], 1.72 + (loc[2] - 1.72) * q0)
    r = root(name); r.parent = parent; r.location = loc; r.scale = (s, s, s); rn = random.Random(seed)
    sph(name + "s", 0.13, (0, 0, 0), NEUR, r); sph(name + "c", 0.07, (0, -0.09, 0), FIRE, r)
    for k in range(9):
        d = Vector((rn.gauss(0, 1), rn.gauss(0, 1), rn.gauss(0, 1))).normalized(); p = Vector((0, 0, 0)); pts = [p.copy()]
        for m in range(7): d = (d + 0.35 * Vector((rn.gauss(0, 1), rn.gauss(0, 1), rn.gauss(0, 1)))).normalized(); p = p + d * 0.085; pts.append(p.copy())
        tp = tube_path(f"{name}d{k}", pts, 0.028, NEUR, r)
        for m, q_ in enumerate(tp.data.splines[0].points): q_.radius = 1.25 - 0.14 * m
        sph(f"{name}e{k}", 0.028, tuple(pts[-1]), FIRE, r)
    return r
NEU = [neuron(f"nu{k}", Z3, l_, s_, 20 + k) for k, (l_, s_) in enumerate((((-0.75, -0.6, 2.35), 0.85), ((0.8, 0.5, 1.0), 0.8), ((-0.7, 1.7, 1.05), 0.9), ((0.85, 2.7, 2.45), 0.9), ((-0.95, 4.2, 2.5), 0.9), ((0.95, 5.0, 1.0), 0.9)))]
T86 = Type3D("t86", "86", Z3, (0, 7.2, 1.72), 1.85, TYPEB)
TBI = Type3D("tbi", "BILLION", Z3, (0, 7.0, 1.08), 0.62, TYPEK)
# ================= stopwatch and a counter =================
Z4 = Z("clock"); pedestal("cp", Z4, 0.95, 0.3)
SW = root("sw"); SW.parent = Z4; SW.location = (0, 0, 1.12)
o = cyl("swb", 0.74, 0.24, (0, 0, 0), SILV, SW, (math.pi / 2, 0, 0), 96); m_ = o.modifiers.new("b", "BEVEL"); m_.width = 0.06; m_.segments = 4; m_.limit_method = "ANGLE"; o.data.use_auto_smooth = True
cyl("swf", 0.62, 0.03, (0, -0.125, 0), OFFW, SW, (math.pi / 2, 0, 0), 96)
for k in range(60):
    a = 2 * math.pi * k / 60; big = k % 5 == 0
    box(f"swt{k}", (0.022 if big else 0.009, 0.012, 0.1 if big else 0.045), (0.54 * math.sin(a), -0.146, 0.54 * math.cos(a)), CASEK, SW, 0, (0, a, 0))
HANDP = root("handp"); HANDP.parent = SW; HANDP.location = (0, -0.17, 0); box("swh", (0.03, 0.015, 0.62), (0, 0, 0.18), ORNG, HANDP, 0.008); cyl("swc", 0.05, 0.03, (0, 0, 0), ORNG, HANDP, (math.pi / 2, 0, 0), 24)
cyl("swk", 0.1, 0.16, (0, 0, 0.83), BRASS, SW, verts=32); ring("swr", 0.14, 0.03, (0, 0, 1.0), BRASS, SW, (math.pi / 2, 0, 0))
for sx in (-1, 1): cyl(f"swk{sx}", 0.055, 0.14, (sx * 0.56, 0, 0.6), BRASS, SW, (0, sx * 0.75, 0), 24)
CNT = glyph("0", 0.82, TYPEW, 0.1, Z4); CNT.location = (0, 0.35, 2.4)
TYE = Type3D("tye", "YEARS", Z4, (0, -1.2, 0.02), 0.64, ORNG)
# ================= gaming PC next to the brain =================
Z5 = Z("pc"); pedestal("pp", Z5, 0.98, 0.26, (-0.22, 0.25, 0))
PC = root("pcr"); PC.parent = Z5; PC.location = (-0.22, 0.25, 0.26)
PC.scale = (1.1, 1.1, 1.1); box("pcb", (0.82, 1.0, 1.42), (0, 0, 0.73), CASEK, PC, 0.05); box("pcf", (0.7, 0.02, 1.3), (0, -0.505, 0.73), DSTEEL, PC, 0.03)
FANS = []
for k in range(3):
    zf = 0.31 + 0.42 * k; ring(f"fr{k}", 0.18, 0.02, (0, -0.53, zf), (RGB1, RGB2, RGB1)[k], PC, (math.pi / 2, 0, 0))
    f = root(f"fan{k}"); f.parent = PC; f.location = (0, -0.53, zf); cyl(f"fh{k}", 0.05, 0.04, (0, 0, 0), OFFW, f, (math.pi / 2, 0, 0), 20); FANS.append(f)
    for j in range(7):
        a = 2 * math.pi * j / 7; box(f"fb{k}{j}", (0.055, 0.012, 0.11), (0.105 * math.sin(a), 0, 0.105 * math.cos(a)), OFFW, f, 0.004, (0.3, a, 0))
box("pcs", (0.02, 0.8, 0.05), (0.415, 0, 1.2), RGB2, PC, 0.01)
SM = root("sm"); SM.parent = Z5; SM.location = (0.76, -0.92, 0); pedestal("smp", SM, 0.42, 0.42, (0, 0, 0), OFFW)
BR5 = brain("br5", SM, (0, 0, 0.72), 0.36, math.radians(60))
T500 = Type3D("t500", "500 W", Z5, (-0.1, 0.6, 1.98), 0.95, TYPEW)
T20W = Type3D("t20w", "20 W", SM, (0, -0.55, 0.02), 0.36, TYPEK)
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

# world colours per scene (linear): orange, red, yellow, coral, orange, red, plum
# (floor colour, colour high on the wall): red dominant, fading into black
C_OR, C_RD, C_YE, C_CO, C_BL, C_PL = ((0.62, 0.008, 0.014), (0.10, 0.002, 0.004)), ((0.055, 0.004, 0.006), (0.42, 0.004, 0.010)), ((0.70, 0.010, 0.016), (0.30, 0.003, 0.007)), None, ((0.05, 0.004, 0.006), (0.36, 0.004, 0.009)), ((0.30, 0.004, 0.009), (0.012, 0.002, 0.003))
C_TU = ((0.42, 0.005, 0.010), (0.06, 0.002, 0.003)); C_PC = ((0.60, 0.008, 0.014), (0.07, 0.002, 0.003))
W2 = 2.32; W3 = 4.45; W4 = 6.72; W5 = 9.25; W6 = 12.5; W7 = 16.95; W8 = 19.75; W9 = 22.3
SHOTS = [
 (0.0, "CEN", (0.35, -5.3, 1.75), (0.15, -4.75, 1.7), (0, 0, 1.62), (0, 0, 1.6), 40, 5.0, C_OR),
 (W2, "Z1", (-0.5, -5.2, 1.5), (0.3, -4.7, 1.5), (0, 0, 1.55), (0, 0, 1.55), 40, 4.5, C_RD),
 (W3, "Z2", (0.7, -5.6, 1.9), (0.2, -5.1, 1.75), (0, 0, 1.5), (0, 0, 1.5), 40, 5.0, C_YE),
 (W4, "Z2", (-1.7, -4.7, 1.3), (-0.8, -4.9, 1.5), (0, 0, 1.5), (0, 0, 1.5), 40, 5.0, C_YE),
 (W5, "Z3", (0.0, -4.6, 1.9), (0.0, 2.7, 1.75), (0, 0.2, 1.75), (0, 7.2, 1.68), 34, 5.0, C_TU),
 (W6, "Z4", (0.9, -5.2, 1.6), (-0.3, -4.8, 1.6), (0, 0, 1.55), (0, 0, 1.6), 40, 5.0, C_BL),
 (W7, "Z5", (-0.9, -5.4, 1.5), (-0.3, -5.1, 1.5), (0, 0, 1.4), (0, 0, 1.4), 40, 5.0, C_PC),
 (W8, "Z5", (0.9, -3.3, 1.1), (0.8, -2.9, 1.05), (0.66, -0.92, 0.78), (0.68, -0.92, 0.76), 40, 3.6, C_PC),
 (W9, "CEN", (-2.0, -5.0, 2.0), (-0.2, -4.7, 1.7), (0, 0, 1.6), (0, 0, 1.6), 40, 5.0, C_PL),
]
for _i, _s in enumerate(SHOTS):   # lift everything clear of the app buttons at the bottom
    if _s[1] == "Z3": continue
    _l = list(_s); dz = {1: 0.1, 2: 0.16, 3: 0.16, 5: 0.08, 7: 0.18}.get(_i, 0.3); ZF = 1.16 if _i in (1, 5) else 1.08
    for _k in (4, 5): _l[_k] = (_l[_k][0], _l[_k][1], _l[_k][2] - dz)
    for _k in (2, 3): _l[_k] = tuple(ZF * v if j < 2 else v for j, v in enumerate(_l[_k]))
    SHOTS[_i] = tuple(_l)
ROOTS = {"CEN": CEN, "Z1": Z1, "Z2": Z2, "Z3": Z3, "Z4": Z4, "Z5": Z5}
KIDS = {k: list(r.children_recursive) for k, r in ROOTS.items()}
TR = 0.62   # fast whip glide between scenes, never a cut
def _pose_at(i, t):
    s = SHOTS[i]; t1 = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else TOTAL
    u = clamp((t - s[0]) / max(0.01, t1 - s[0])); u = 1 - (1 - u) ** 1.7 if s[1] != "Z3" else u * u * (3 - 2 * u)
    R = ROOTS[s[1]].matrix_world
    return R @ Vector(s[2]).lerp(Vector(s[3]), u), R @ Vector(s[4]).lerp(Vector(s[5]), u), s[6], s[7], s[1]
def shot(t):
    i = max(k for k in range(len(SHOTS)) if SHOTS[k][0] <= t); c, g, lens, fst, z = _pose_at(i, t); zs = {z}; w = 1.0
    if i > 0 and t < SHOTS[i][0] + TR:
        w = ease((t - SHOTS[i][0]) / TR) ; c0, g0, l0, f0, z0 = _pose_at(i - 1, SHOTS[i][0] - 1e-3)
        arc = math.sin(math.pi * w); c = c0.lerp(c, w); g = g0.lerp(g, w)
        if z0 != z: c = c + Vector((c.x, c.y, 0)).normalized() * (1.6 * arc) + Vector((0, 0, 0.5 * arc))
        lens = l0 + (lens - l0) * w; fst = max(f0, fst); zs.add(z0)
    k0 = SHOTS[max(0, i - 1)][8]; k1 = SHOTS[i][8]
    col = tuple(tuple(a + (b - a) * w for a, b in zip(p, q)) for p, q in zip(k0, k1)) if i > 0 else k1
    return c, g, lens, fst, zs, col
def blur_vec(t):
    """screen motion of the aim point between two frames, in 1080x1920 px (for motion blur in the comp)"""
    if t < 0.05 or t + 1 / FPS >= TOTAL: return (0.0, 0.0)
    c, g, lens, *_ = shot(t); c2, g2, l2, *_ = shot(t + 1 / FPS); q = (g2 - c2).to_track_quat("-Z", "Y").to_matrix().transposed()
    p = q @ (g - c2); f = l2 / 36 * 1920; z = max(0.3, -p.z); return (round(f * p.x / z, 1), round(-f * p.y / z, 1))
def punch(t, t0, d=0.45): u = (t - t0) / d; return 0.0 if u <= 0 else back(u)
def pose(t):
    ANCH.clear(); c, g, lens, fst, zs, col = shot(t); bpy.context.view_layer.update()
    for g_ in GRADS: g_.inputs[1].default_value = (*col[0], 1); g_.inputs[2].default_value = (*col[1], 1)
    bg.inputs[1].default_value = 0.62
    late = t > 21
    # ---- brain hero
    BR0.rotation_euler.z = math.radians(62) + 0.22 * t if not late else math.radians(40) + 0.3 * (t - 22)
    BR0.location.z = 1.12 + 0.02 * math.sin(t * 2.4); pl = 0.5 + 0.5 * math.sin(t * 5.0)
    emis(PINK, (0.05 + 0.05 * pl) if not late else (0.28 + 0.3 * pl))
    for o, ph, sp in SPK:
        v = max(0.0, math.sin(t * sp + ph)) ** 6; o.scale = (0.3 + v,) * 3; o.hide_render = v < 0.05
    T20.show(t, -1, 20, instant=not late); TWA.show(t, -1, 20, instant=not late)
    TAL.show(t, wt("never") - 0.3); TON.show(t, wt("switches") - 0.05, st=0.12)
    if late:
        for T_ in (T20, TWA):
            for o, _ in T_.ch: o.hide_render = True
    # ---- bulb
    fl = 1.0 if t > W2 + 0.55 else (0.15 if int(t * 17) % 3 else 0.9)
    emis(FIRE, 7.0 * (fl if t < 5 else 1)); BL.data.energy = 55 * fl if "Z1" in zs else 0; emis(AMBER, 0.6 * fl)
    BU.rotation_euler.z = 0.5 * t
    rb = punch(t, W2 + 0.55)
    for k, (o, a) in enumerate(RAYS):
        R_ = 0.55 + 0.27 * rb + 0.05 * math.sin(t * 9 + k * math.pi); a2 = a + 0.35 * (t - W2)
        o.location = (R_ * math.sin(a2), 0.3, 1.38 + R_ * math.cos(a2)); o.rotation_euler = (0, a2, 0); s_ = max(0.001, rb); o.scale = (s_, s_, s_)
    T60.show(t, wt("old") - 0.35); TOB.show(t, wt("light") - 0.3, st=0.03)
    # ---- cubes
    en = t >= wt("20%") - 0.15 and True
    for k, (o, home, far, dl) in enumerate(CUBES):
        u = eout((t - (W3 - 0.35) - dl) / 0.75); o.location = far.lerp(home, u); o.rotation_euler = ((1 - u) * 5, (1 - u) * 4, 0)
        n = LIT.index(k) if k in LIT else -1; t0 = 99
        if n in (0, 1): t0 = wt("2%") - 0.05 + 0.1 * n
        elif n >= 2: t0 = wt("20%") - 0.1 + 0.045 * n
        p = punch(t, t0, 0.35); o.location.y -= 0.17 * p; omat(o, (LITC) if p > 0.02 else CREAM); s_ = 1 + 0.12 * p; o.scale = (s_, s_, s_)
    T2.show(t, wt("2%") - 0.25, wt("20%") - 0.45); TWE.show(t, wt("your", 1) - 0.35, wt("20%") - 0.45, fall=0.8, st=0.015)
    T20P.show(t, wt("20%") - 0.25); TEN.show(t, wt("your", 2) - 0.35, fall=0.8, st=0.015)
    # ---- tunnel
    if "Z3" in zs:
        for o, i, j in TILES:
            h = (i * 7 + j * 13) % 11; wv = (t * 9 - i) % 9
            omat(o, RIM if wv < 1.0 and h < 4 else (GLS if h in (0, 5, 9) else (TYPER if h in (3, 8) else (SILV if h in (1, 6, 10) else CREAM))))
        for k, n in enumerate(NEU): n.rotation_euler = (0.4 * t + k, 0.3 * t, 0.5 * t)
    T86.show(t, wt("86") - 0.25, st=0.1); TBI.show(t, wt("billion") - 0.25, st=0.04)
    # ---- stopwatch
    HANDP.rotation_euler.y = (t - W6) * 2.2 + 26 * clamp((t - 13.8) / 2.6) ** 2
    SW.rotation_euler.z = 0.25 * math.sin((t - W6) * 1.3); SW.location.z = 1.12 + 0.03 * math.sin(t * 3)
    v = int(2725 * ease((t - 13.5) / 2.5)) if t > 13.5 else int(clamp(t - W6, 0, 1) * 3)
    s_txt = f"{min(v, 2700):,}" + ("+" if v >= 2700 else "")
    if CNT.data.body != s_txt: CNT.data.body = s_txt
    p = 1 + 0.12 * math.exp(-max(0, t - 16.0) * 6) * (t > 16.0); q = eout((t - W6 - 0.2) / 0.3); CNT.scale = (p * q + 0.001,) * 3; CNT.hide_render = q <= 0
    TYE.show(t, wt("years") - 0.75)
    # ---- PC vs brain
    for k, f in enumerate(FANS): f.rotation_euler.y = t * (9 + k)
    d = eout((t - W7 - 0.1) / 0.5); PC.location.z = 0.26 + 1.6 * (1 - d) if t < W7 + 0.6 else 0.26
    T500.show(t, wt("500") - 0.25); a = punch(t, wt("your", 3) - 0.35, 0.5); SM.scale = (max(0.001, a),) * 3
    BR5.rotation_euler.z = math.radians(60) + 0.6 * (t - 19); T20W.show(t, wt("20", 1) - 0.6, st=0.08)
    # ---- only the active scene is visible (clean studio)
    for k, kids in KIDS.items():
        if k not in zs:
            for o in kids: o.hide_render = True
        else:
            for o in kids:
                if o.type != "FONT" and not o.name.startswith("sp"): o.hide_render = False
    side = (g - c).cross(Vector((0, 0, 1))).normalized(); KEY.location = c - side * 1.6 + Vector((0, 0, 1.9)); kd = g - KEY.location
    KEY.rotation_euler = kd.to_track_quat("-Z", "Y").to_euler(); KEY.data.energy = 4.6 * max(4.0, kd.length) ** 2
    look(c, g); CAM.data.lens = lens; CAM.data.dof.aperture_fstop = fst; ANCH["_c"] = tuple(g)
def anchors_px():
    from bpy_extras.object_utils import world_to_camera_view
    bpy.context.view_layer.update(); out = {}
    for k, v in ANCH.items():
        c = world_to_camera_view(sc, CAM, Vector(v))
        if c.z > 0: out[k] = [round(c.x * 1080, 1), round((1 - c.y) * 1920, 1)]
    return out

if MODE == "test":
    import time
    os.makedirs("/home/claude/red/test", exist_ok=True)
    for tt in A[1:]:
        t = float(tt); pose(t); sc.render.filepath = f"/home/claude/red/test/t_{t:05.2f}.png"
        t0 = time.time(); bpy.ops.render.render(write_still=True); print("T", t, round(time.time() - t0, 2))
elif MODE == "render":
    os.makedirs(OUT, exist_ok=True); os.makedirs("/home/claude/red/anch", exist_ok=True)
    for fi in range(int(A[1]), int(A[2])):
        path = f"{OUT}/f_{fi:05d}.png"
        if os.path.exists(path): continue
        pose(fi / FPS); json.dump({'v': blur_vec(fi / FPS)}, open(f"/home/claude/red/anch/a_{fi:05d}.json", "w"))
        sc.render.filepath = path; bpy.ops.render.render(write_still=True)
