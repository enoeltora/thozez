import numpy as np
rng = np.random.default_rng(49); ND = 10000
CEN = root("centre"); pedestal("ped", CEN, 1.0, 0.3)
WHT = np.array([1.0, 0.95, 0.95]); RD = np.array([1.35, 0.04, 0.07]); SEA = np.array([0.25, 0.75, 1.5])
EZ = 1.42; ER = 0.66
def unit(n): k = np.arange(n) + 0.5; p = np.arccos(1 - 2 * k / n); t = math.pi * (1 + 5 ** 0.5) * k; v = np.stack([np.cos(t) * np.sin(p), np.sin(t) * np.sin(p), np.cos(p)], 1); rng.shuffle(v); return v
def texsph(n, r, mat, par, seg=128): bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=seg, ring_count=seg // 2); o = link(bpy.context.object, par, mat); o.name = n; [setattr(p, "use_smooth", True) for p in o.data.polygons]; return o
def noise_mat(n, scale, stops, rough, bump=0.0, vor=None, det=9):
    m = M(n, (1, 1, 1), rough); nt = m.node_tree; b = nt.nodes["Principled BSDF"]; tc = nt.nodes.new("ShaderNodeTexCoord"); no = nt.nodes.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = scale; no.inputs["Detail"].default_value = det; no.inputs["Roughness"].default_value = 0.55
    nt.links.new(tc.outputs["Object"], no.inputs["Vector"]); cr = nt.nodes.new("ShaderNodeValToRGB"); e = cr.color_ramp.elements
    e[0].position, e[0].color = stops[0][0], (*stops[0][1], 1); e[1].position, e[1].color = stops[1][0], (*stops[1][1], 1)
    for p, c in stops[2:]: q = e.new(p); q.color = (*c, 1)
    nt.links.new(no.outputs["Fac"], cr.inputs[0]); nt.links.new(cr.outputs[0], b.inputs["Base Color"]); nt.links.new(cr.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 0.10
    if bump:
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; src = no.outputs["Fac"]
        if vor: v = nt.nodes.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = vor; v.feature = "SMOOTH_F1"; nt.links.new(tc.outputs["Object"], v.inputs["Vector"]); src = v.outputs["Distance"]
        nt.links.new(src, bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"])
    return m
EM = noise_mat("earth", 1.9, [(0.0, (0.004, 0.02, 0.10)), (1.0, (0.55, 0.5, 0.42)), (0.49, (0.01, 0.09, 0.30)), (0.515, (0.05, 0.22, 0.07)), (0.58, (0.09, 0.26, 0.07)), (0.66, (0.33, 0.27, 0.15))], 0.35, 0.25)
MM = noise_mat("moonm", 3.2, [(0.3, (0.32, 0.31, 0.32)), (0.65, (0.85, 0.84, 0.85))], 0.7, 0.55, 7.0)
AX = root("axis"); AX.parent = CEN; AX.location = (0, 0, EZ); SPIN = root("spin"); SPIN.parent = AX; texsph("earth", ER, EM, SPIN)
for s in (-1, 1): cyl(f"rod{s}", 0.022, 0.30, (0, 0, s * (ER + 0.16)), SILV, AX, verts=24); sph(f"tip{s}", 0.045, (0, 0, s * (ER + 0.33)), SPARKM if s > 0 else SILV, AX)
MOONR = root("moon"); MOONR.parent = CEN; MR = 0.21; texsph("moonb", MR, MM, MOONR, 96)
DIR = unit(ND); NM = 1600; MD = unit(NM)
# night disc: a full moon drawn in dots (dark seas left out), then a sky of stars
q = np.sqrt(rng.random(ND)) * 0.92; a = rng.uniform(0, 2 * np.pi, ND); DISC = np.stack([q * np.cos(a), rng.normal(0, 0.01, ND), 1.5 + q * np.sin(a)], 1); SEAN = np.array([noise.noise(Vector((p[0] * 3.4 + 2.2, 7.7, p[2] * 3.4))) for p in DISC]); DBR = np.where(SEAN > 0.16, 0.5, 1.5) * (0.8 + 0.3 * rng.random(ND))
STAR = np.stack([rng.uniform(-2.2, 2.2, ND), rng.uniform(0.6, 3.0, ND), rng.uniform(0.4, 4.4, ND)], 1); SBR = np.where(rng.random(ND) < 0.05, 1.6, 0.0)
OC = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float); OF = np.array([(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)])
DME = bpy.data.meshes.new("dots"); DME.from_pydata((rng.random((ND * 6, 3)) * 7 - 3.5).tolist(), [], (OF[None] + 6 * np.arange(ND)[:, None, None]).reshape(-1, 3).tolist()); DOTS = bpy.data.objects.new("dots", DME); bpy.context.collection.objects.link(DOTS)
CA = DME.color_attributes.new("dc", "FLOAT_COLOR", "POINT"); DM = bpy.data.materials.new("dm"); DM.use_nodes = True; n_ = DM.node_tree; n_.nodes.clear()
at = n_.nodes.new("ShaderNodeVertexColor"); at.layer_name = "dc"; em = n_.nodes.new("ShaderNodeEmission"); ou = n_.nodes.new("ShaderNodeOutputMaterial"); n_.links.new(at.outputs[0], em.inputs[0]); n_.links.new(em.outputs[0], ou.inputs[0]); DM.shadow_method = "NONE"; DME.materials.append(DM)
RND = rng.random(ND); RN3 = rng.normal(0, 1, (ND, 3)); RN3 /= np.linalg.norm(RN3, axis=1)[:, None]
def set_dots(P, col, r):
    r = np.broadcast_to(np.asarray(r, float), (ND,)); V = (P[:, None, :] + OC[None] * r[:, None, None]).astype(np.float32); DME.vertices.foreach_set("co", V.ravel())
    c = np.ones((ND, 6, 4), np.float32); c[..., :3] = col[:, None, :]; CA.data.foreach_set("color", c.ravel()); DME.update()


TNM = Type3D("tnm", "NO MOON", CEN, (0, 1.15, 2.74), 0.66, TYPEW); TTN = Type3D("ttn", "TONIGHT", CEN, (0, -1.25, 0.02), 0.48, TYPEK)
TTD = Type3D("ttd", "TIDES", CEN, (0, -1.25, 0.02), 0.6, TYPEK); T33 = Type3D("t33", "~33%", CEN, (0, 1.15, 2.70), 0.85, ORNG)
TDK = Type3D("tdk", "DARKER", CEN, (0, -1.25, 0.02), 0.52, TYPEK); TWB = Type3D("twb", "WOBBLE", CEN, (0, -1.25, 0.02), 0.52, ORNG); TSE = Type3D("tse", "SEASONS", CEN, (0, -1.25, 0.02), 0.46, TYPEK)
