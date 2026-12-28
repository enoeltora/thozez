# Your brain runs on 20 watts - bright studio look
import bpy, bmesh, math, sys, os, json, random
from mathutils import Vector, Euler
A = sys.argv[sys.argv.index("--") + 1:]; MODE = A[0]
OUT = "/home/claude/key/frames"; FPS = 30; TOTAL = 20.8; TEX = "/home/claude/key/tex/"
WORDS = json.load(open("/home/claude/key/narration_words.json"))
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
ADV = {'A': 0.806, 'B': 0.773, 'C': 0.737, 'D': 0.826, 'E': 0.673, 'F': 0.644, 'G': 0.769, 'H': 0.804, 'I': 0.35, 'J': 0.574, 'K': 0.765, 'L': 0.617, 'M': 0.954, 'N': 0.804, 'O': 0.848, 'P': 0.743, 'Q': 0.848, 'R': 0.745, 'S': 0.657, 'T': 0.654, 'U': 0.784, 'V': 0.786, 'W': 1.206, 'X': 0.762, 'Y': 0.71, 'Z': 0.687, '0': 0.692, '1': 0.418, '2': 0.608, '3': 0.614, '4': 0.712, '5': 0.619, '6': 0.661, '7': 0.645, '8': 0.678, '9': 0.661, ' ': 0.3, '%': 0.917, '+': 0.62, ',': 0.304, '.': 0.304}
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
FONT = bpy.data.fonts.load("/home/claude/key/type.ttf")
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
CEN = root("centre"); pedestal("ped", CEN, 1.12, 0.3)
def LM(n, col, rough, metal, em=(1.0, 0.012, 0.03)): return M(n, col, rough, metal, em, 0.0)
KP = LM("kp", (0.9, 0.9, 0.93), 0.16, 0.9); DP = LM("dp", (0.72, 0.72, 0.76), 0.2, 0.9); SPR = LM("spr", (0.82, 0.82, 0.86), 0.2, 0.9); KM = LM("km", (0.9, 0.9, 0.93), 0.18, 0.9); FRM = LM("frm", (0.8, 0.8, 0.84), 0.2, 0.9)
BOWR = M("bowr", (0.62, 0.008, 0.016), 0.16, 0.0, (1, 0.01, 0.02), 0.12); BOWK = M("bowk", (0.03, 0.03, 0.035), 0.2)
GH = M("gh", (0.9, 0.93, 1.0), 0.04, 0.0, (1, 0.9, 0.9), 0.0, alpha=0.12); GP_ = M("gpl", (1.0, 0.5, 0.52), 0.05, 0.0, (1, 0.05, 0.08), 0.04, alpha=0.13)
ZC, RP = 1.22, 0.42; ZS = ZC + RP; X0, X1 = -0.72, 0.92; PX = [-0.46, -0.17, 0.12, 0.41, 0.70]; PR = 0.078
HR_ = [ZS - 0.31, ZS - 0.45, ZS - 0.35, ZS - 0.50, ZS - 0.39]; KL = [ZS - h for h in HR_]; HW = [ZS - 0.45, ZS - 0.32, ZS - 0.48, ZS - 0.36, ZS - 0.50]; FLO = 1.05; DL = 0.30; TOPZ = 2.62
def prof(u, H):
    if u > 0.98: return FLO
    z = min([1.44] + [h + max(0, abs(u - x) - 0.032) for h, x in zip(H, PX)]); return max(FLO, min(z, 1.10 + (0.98 - u) * 1.0))
# housing: glass block + glass shell, silver end plates and rails, screws
BODY = root("body"); BODY.parent = CEN; L_ = X1 - X0; XM = (X0 + X1) / 2
rrect_prism("bible", L_, TOPZ - ZS - 0.06, 0.40, 0.05, GH, BODY).location = (XM, 0, (TOPZ + ZS) / 2 + 0.05)
cyl("shell", 0.53, L_, (XM, 0, ZC), GH, BODY, (0, math.pi / 2, 0), 96)
rrect_prism("cap", L_ + 0.10, 0.09, 0.48, 0.04, FRM, BODY).location = (XM, 0, TOPZ + 0.05)
for x in PX: cyl("scr", 0.062, 0.03, (x, 0, TOPZ + 0.11), FRM, BODY, verts=32); box("slt", (0.085, 0.016, 0.012), (x, 0, TOPZ + 0.124), BLACKM, BODY, rot=(0, 0, 0.5 + x))
for sx, x in ((-1, X0 - 0.03), (1, X1 + 0.03)):
    ring(f"er{sx}", 0.515, 0.045, (x, 0, ZC), FRM, BODY, (0, math.pi / 2, 0))
    for y in (-0.21, 0.21): cyl("post", 0.028, TOPZ - ZC - 0.46, (x, y, (TOPZ + ZC + 0.46) / 2), FRM, BODY, verts=24)
for k in range(5): ring("rb", 0.532, 0.007, (X0 + 0.02 + (L_ - 0.04) * k / 4, 0, ZC), FRM, BODY, (0, math.pi / 2, 0))
rrect_prism("std", 0.9, ZC - 0.53 - 0.33, 0.34, 0.04, CASEK, BODY).location = (XM, 0, (0.30 + ZC - 0.55) / 2 + 0.01)
# plug: turns with the key and the lower pins
PLG = root("plg"); PLG.parent = CEN; PLG.location = (0, 0, ZC); ZP = -ZC
cyl("plug", RP - 0.012, L_ + 0.02, (XM, 0, 0), GP_, PLG, (0, math.pi / 2, 0), 96); FACE_ = ring("pf", RP - 0.04, 0.028, (X0 - 0.075, 0, 0), FRM, PLG, (0, math.pi / 2, 0)); ring("pf2", RP - 0.04, 0.028, (X1 + 0.075, 0, 0), FRM, PLG, (0, math.pi / 2, 0))
def kpin(n, L):
    vs, fs = [], []; pr = [(0.0, 0.0), (0.012, 0.002), (PR - 0.004, 0.066), (PR, 0.078), (PR, L - 0.012), (PR - 0.012, L), (0.0, L)]; N = 40
    for r_, z_ in pr:
        for j in range(N): a = 2 * math.pi * j / N; vs.append((r_ * math.cos(a), r_ * math.sin(a), z_))
    for i in range(len(pr) - 1):
        for j in range(N): j2 = (j + 1) % N; fs.append((i * N + j, i * N + j2, (i + 1) * N + j2, (i + 1) * N + j))
    return mesh_obj(n, vs, fs, KP, PLG)
KPIN = [kpin(f"kp{i}", KL[i]) for i in range(5)]
def dpin(n):
    r = root(n); r.parent = CEN
    for a, h, z in ((PR, 0.10, 0.05), (PR * 0.62, 0.12, 0.15), (PR, 0.10, 0.25)): c = cyl(n + "c", a, h, (0, 0, z), DP, r, verts=40); m = c.modifiers.new("b", "BEVEL"); m.width = 0.008; m.segments = 2; m.limit_method = "ANGLE"
    return r
DPIN = [dpin(f"dp{i}") for i in range(5)]
sp0 = [Vector((0.056 * math.cos(2 * math.pi * 7 * k / 168), 0.056 * math.sin(2 * math.pi * 7 * k / 168), k / 168)) for k in range(169)]
SPRG = []
for i in range(5): o = tube_path(f"sp{i}", sp0, 0.0105, SPR, CEN); SPRG.append(o)
def set_spring(o, x, z0, z1):
    for k, p in enumerate(o.data.splines[0].points): q = sp0[k]; p.co = (x + q.x, q.y, z0 + (z1 - z0) * q.z, 1)
# keys
def key(n, H, bow):
    r = root(n); r.parent = PLG; us = np.linspace(X0 - 0.06, 0.98, 190); top = [(u, prof(u, H)) for u in us]; bot = [(0.98, FLO - 0.0), (0.93, 0.985), (X0 - 0.06, 0.985)]; P = top + bot; t = 0.034; N = len(P)
    bm = bmesh.new(); f0 = [bm.verts.new((x, -t, z + ZP)) for x, z in P]; f1 = [bm.verts.new((x, t, z + ZP)) for x, z in P]
    bm.faces.new(f0[::-1]); bm.faces.new(f1)
    for i in range(N): j = (i + 1) % N; bm.faces.new((f0[i], f0[j], f1[j], f1[i]))
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(n); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(n + "b", me); bpy.context.collection.objects.link(o); link(o, r, KM)
    box(n + "grv", (1.5, 0.012, 0.03), (0.08, -0.036, 1.07 + ZP), FRM, r); rrect_prism(n + "sh", 0.14, 0.50, 0.075, 0.03, KM, r).location = (X0 - 0.20, 0, 1.22 + ZP)
    bw = rrect_prism(n + "bow", 0.58, 0.74, 0.12, 0.24, bow, r, 14); bw.location = (X0 - 0.52, 0, 1.22 + ZP); ring(n + "hole", 0.075, 0.016, (X0 - 0.66, -0.063, 1.22 + ZP), SILV, r, (math.pi / 2, 0, 0)); cyl(n + "hd", 0.07, 0.006, (X0 - 0.66, -0.062, 1.22 + ZP), BLACKM, r, (math.pi / 2, 0, 0), 32)
    return r
KR = key("kr", HR_, BOWR); KW = key("kw", HW, BOWK)
LINE = box("line", (L_ + 0.3, 0.012, 0.018), (XM, -0.47, ZS), M("linem", (1, 0.1, 0.1), 0.3, 0.0, (1.0, 0.02, 0.04), 6.0), CEN)
T5P = Type3D("t5p", "5 PINS", CEN, (0, 0.55, 2.95), 0.70, TYPEW); T1C = Type3D("t1c", "1 CODE", CEN, (0, -1.38, 0.02), 0.56, TYPEK)
TJM = Type3D("tjm", "JAMMED", CEN, (0, -1.38, 0.02), 0.52, ORNG); T1L = Type3D("t1l", "1 LINE", CEN, (0, 0.55, 2.95), 0.70, TYPEW); TCL = Type3D("tcl", "CLICK", CEN, (0, -1.38, 0.02), 0.62, TYPEK)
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
w_ = wt; S1 = w_("inside") - 0.45; S2 = w_("the", 1) - 0.4; S3 = w_("but") - 0.35; S4 = w_("one") - 0.3; S5 = w_("now") - 0.25; S6 = w_("that") - 0.3
print("CUES", S1, S2, S3, S4, S5, S6)
FRONT = ((-1.35, -6.35, 2.2), (-0.16, 0, 1.7))
SHOTS = [
 (0.0, FRONT[0], (-2.2, -6.3, 2.1), FRONT[1], (-0.25, 0, 1.62), 40, 8, C_A),
 (S1, (0.9, -4.6, 2.2), (0.2, -4.0, 2.0), (0.1, 0, 1.86), (0.12, 0, 1.84), 42, 9, C_D),
 (S2, (-1.2, -6.2, 2.0), (-0.3, -5.6, 1.9), (-0.15, 0, 1.62), (-0.05, 0, 1.62), 40, 9, C_B),
 (S3, (-1.5, -5.6, 2.1), (-0.3, -5.0, 1.95), (-0.1, 0, 1.7), (0.05, 0, 1.72), 40, 9, C_D),
 (S4, (0.5, -3.5, 1.95), (0.1, -3.3, 1.85), (0.12, 0, 1.98), (0.12, 0, 1.94), 40, 10, C_A),
 (S5, (-2.4, -5.8, 2.2), (-1.8, -5.9, 2.0), (-0.1, 0, 1.62), (-0.1, 0, 1.62), 40, 8, C_C),
 (S6, (-0.4, -6.6, 2.2), FRONT[0], (-0.05, 0, 1.68), FRONT[1], 40, 8, C_A),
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
        c = Vector((r * math.cos(a), r * math.sin(a), c0.z + (c.z - c0.z) * w + 0.10 * math.sin(math.pi * w))); g = g0.lerp(g, w); lens = l0 + (lens - l0) * w; fst = f0 + (fst - f0) * w
    k0 = SHOTS[max(0, i - 1)][7]; k1 = SHOTS[i][7]; col = tuple(tuple(a + (b - a) * w for a, b in zip(p, q)) for p, q in zip(k0, k1))
    return c, g, lens, fst, col
def blur_vec(t):
    if t < 0.05 or t + 1 / FPS >= TOTAL: return (0.0, 0.0)
    c, g, lens, *_ = shot(t); c2, g2, l2, *_ = shot(t + 1 / FPS); q = (g2 - c2).to_track_quat("-Z", "Y").to_matrix().transposed()
    p = q @ (g - c2); f = l2 / 36 * 1920; z = max(0.3, -p.z); return (round(f * p.x / z, 1), round(-f * p.y / z, 1))
def punch(t, t0, d=0.45): u = (t - t0) / d; return 0.0 if u <= 0 else back(u)
def E_(x): x = np.clip(x, 0, 1); return x * x * x * (x * (6 * x - 15) + 10)
def rotz(P, a, c=(0, 0)): ca, sa = math.cos(a), math.sin(a); x, y = P[:, 0] - c[0], P[:, 1] - c[1]; return np.stack([c[0] + ca * x - sa * y, c[1] + sa * x + ca * y, P[:, 2]], 1)

def f_(x): return float(E_(x))
def bump_(t, t0, d): u = (t - t0) / d; return math.sin(math.pi * u) ** 2 if 0 < u < 1 else 0.0
def slide(t):   # key offsets: right key, wrong key
    if t < S2: r = -3.9 * f_((t - 1.55) / 1.6)
    elif t < 17: r = -3.9 * (1 - f_((t - S3 - 0.27) / 1.3))
    else: r = 0.0
    a = -3.9 * (1 - f_((t - S2 + 0.1) / 1.45)); b = -3.9 * f_((t - w_("jammed") - 0.12) / 0.62); return r, (a + b if S2 - 0.3 < t < S3 + 0.9 else -3.9)
def turn(t):
    wr = math.radians(2.4) * (math.sin((t - w_("still")) * 22) if 0 < t - w_("still") < 0.62 else 0) * bump_(t, w_("still"), 0.62)
    return wr + math.radians(90) * f_((t - w_("so") + 0.05) / 0.75) * (1 - f_((t - w_("agreeing")) / 0.9))
def tint(m, e, g):
    """e = red glow, g = how far it steps back to matte grey"""
    b = m.node_tree.nodes["Principled BSDF"]; c = base_[m.name]; k = 0.16
    b.inputs["Base Color"].default_value = tuple((c[i] + (k - c[i]) * g) * (1 - 0.6 * e) + (0.8 if i == 0 else 0.01) * 0.6 * e for i in range(3)) + (1,); b.inputs["Metallic"].default_value = (0.35 if m.name == "km" else 0.75) * (1 - g) * (1 - 0.7 * e); b.inputs["Roughness"].default_value = 0.18 + 0.4 * g; b.inputs["Emission Strength"].default_value = 1.25 * e
base_ = {m.name: tuple(m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value)[:3] for m in (KP, DP, SPR, KM, FRM)}
def win(t, a, b, d=0.35): return f_((t - a) / d) * (1 - f_((t - b) / d))
def pose(t):
    c, g, lens, fst, col = shot(t)
    for g_ in GRADS: g_.inputs[1].default_value = (*col[0], 1); g_.inputs[2].default_value = (*col[1], 1)
    bg.inputs[1].default_value = 0.62
    sr, sw = slide(t); KR.location.x = sr; KW.location.x = sw; hide(KR, sr < -3.85); hide(KW, sw < -3.85); PLG.rotation_euler.x = turn(t)
    for i in range(5):
        z = FLO
        for s_, H in ((sr, HR_), (sw, HW)):
            if s_ > -3.5: z = max(z, prof(PX[i] - s_, H))
        KPIN[i].location = (PX[i], 0, z + ZP); top = z + KL[i]
        if abs(turn(t)) > math.radians(3): top = ZS
        DPIN[i].location = (PX[i], 0, top + 0.002); set_spring(SPRG[i], PX[i], top + DL + 0.012, TOPZ - 0.0)
    e_code = win(t, w_("secret") - 0.1, S1 + 0.2); e_pin = win(t, w_("five") - 0.2, w_("pushed") - 0.1) + win(t, S2 + 0.7, S3) * 0.8 + win(t, w_("five", 1) - 0.1, w_("once") + 0.2); e_spr = win(t, w_("pushed") - 0.1, w_("and") - 0.1); e_jam = win(t, w_("they") - 0.1, S2 + 0.3)
    line = win(t, w_("one") - 0.2, S5 + 0.3); gr = min(1, e_code * 0.75 + win(t, w_("five") - 0.2, S2 + 0.4) + line * 0.8)
    tint(KM, min(1, e_code), gr * (1 - e_code)); tint(KP, min(1, e_pin), gr * (1 - min(1, e_pin)) * (1 - 0.6 * line)); tint(SPR, e_spr, gr * (1 - e_spr)); tint(DP, min(1, e_jam + win(t, w_("still") - 0.1, S3)), gr * (1 - e_jam)); tint(FRM, 0.0, gr)
    LINE.scale = (max(0.001, line), 1, 1); LINE.hide_render = line < 0.01
    if t < 10: T5P.show(t, -1, S1 + 0.05, instant=True); T1C.show(t, -1, S1 + 0.05, instant=True)
    else: T5P.show(t, S6 + 0.6, fall=1.0, st=0.05); T1C.show(t, S6 + 1.35, fall=0.8, st=0.04)
    TJM.show(t, w_("still") - 0.15, S3 + 0.1, fall=0.9, st=0.04); T1L.show(t, w_("exact") - 0.15, S5 + 0.1, fall=1.0, st=0.05) if False else [setattr(o, "hide_render", True) for o, _ in T1L.ch]; TCL.show(t, w_("turns") + 0.25, S6 + 1.0, fall=0.9, st=0.05)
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
    os.makedirs("/home/claude/key/test", exist_ok=True)
    for tt in A[1:]:
        t = float(tt); pose(t); sc.render.filepath = f"/home/claude/key/test/t_{t:05.2f}.png"
        t0 = time.time(); bpy.ops.render.render(write_still=True); print("T", t, round(time.time() - t0, 2))
elif MODE == "render":
    os.makedirs(OUT, exist_ok=True); os.makedirs("/home/claude/key/anch", exist_ok=True)
    for fi in range(int(A[1]), int(A[2])):
        path = f"{OUT}/f_{fi:05d}.png"
        if os.path.exists(path): continue
        pose(fi / FPS); json.dump({'v': blur_vec(fi / FPS)}, open(f"/home/claude/key/anch/a_{fi:05d}.json", "w"))
        sc.render.filepath = path; bpy.ops.render.render(write_still=True)
