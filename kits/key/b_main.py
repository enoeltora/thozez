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
