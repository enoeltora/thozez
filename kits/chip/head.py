# "More Switches Than People" — miniature diorama, macro camera, hard cuts.
import bpy, bmesh, math, sys, os, json, random
from mathutils import Vector, Euler
A = sys.argv[sys.argv.index("--") + 1:]; MODE = A[0]
OUT = "/home/claude/chip/frames"; FPS = 30; TOTAL = 31.9; TEX = "/home/claude/chip/tex/"
WORDS = json.load(open("/home/claude/chip/narration_words.json"))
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
ee = sc.eevee; ee.taa_render_samples = 4; ee.use_gtao = True; ee.gtao_distance = 0.6; ee.gtao_factor = 1.2
ee.use_bloom = True; ee.bloom_intensity = 0.04; ee.bloom_threshold = 1.0; ee.bloom_radius = 5.5
ee.use_ssr = False; ee.use_ssr_refraction = False; ee.use_soft_shadows = True; ee.shadow_cube_size = "512"; ee.shadow_cascade_size = "1024"
sc.view_settings.view_transform = "Filmic"; sc.view_settings.look = "Medium High Contrast"
sc.render.image_settings.file_format = "PNG"; sc.render.use_persistent_data = True
W_ = bpy.data.worlds.new("w"); sc.world = W_; W_.use_nodes = True
bg = W_.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.010, 0.008, 0.007, 1); bg.inputs[1].default_value = 1.0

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
FLOOR = M("floor", (0.032, 0.028, 0.026), 0.62)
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
