from mathutils import noise
from mathutils import Matrix
ADV = {'A': 0.806, 'B': 0.773, 'C': 0.737, 'D': 0.826, 'E': 0.673, 'F': 0.644, 'G': 0.769, 'H': 0.804, 'I': 0.35, 'J': 0.574, 'K': 0.765, 'L': 0.617, 'M': 0.954, 'N': 0.804, 'O': 0.848, 'P': 0.743, 'Q': 0.848, 'R': 0.745, 'S': 0.657, 'T': 0.654, 'U': 0.784, 'V': 0.786, 'W': 1.206, 'X': 0.762, 'Y': 0.71, 'Z': 0.687, '0': 0.692, '1': 0.418, '2': 0.608, '3': 0.614, '4': 0.712, '5': 0.619, '6': 0.661, '7': 0.645, '8': 0.678, '9': 0.661, ' ': 0.3, '%': 0.917, '+': 0.62, ',': 0.304, '.': 0.304, '~': 0.62}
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
FONT = bpy.data.fonts.load("/home/claude/moon/type.ttf")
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
