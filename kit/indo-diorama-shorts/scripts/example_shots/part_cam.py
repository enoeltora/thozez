# ---------------- camera: SHOTS joined by CAMERA MOVES (person, Dec 20: no hard cuts, use motion camera control) ----------------
# Each shot = a slow drift from (cam_from, tgt_from) to (cam_to, tgt_to). In the last MOVE seconds of a shot the camera flies
# (smooth ease-in-out, slight arc up and a lens breathe) from that shot's end pose into the next shot's start pose.
# Never jump. The last shot flies back into shot 0's start pose, so the loop is seamless.
MOVE = 0.7          # seconds of camera move between shots (0.5-0.9 s; long gaps: up to 1.2 s)
ARC = 0.35          # metres the camera rises mid-move (0 for a straight push / pull)
bpy.ops.object.camera_add(); CAM = bpy.context.object; sc.camera = CAM
CAM.data.lens = 32; CAM.data.clip_end = 300; CAM.data.dof.use_dof = True; CAM.data.dof.aperture_fstop = 2.4
sc.eevee.use_motion_blur = True; sc.eevee.motion_blur_shutter = 0.5   # the fast moves read as camera motion, not as jumps
def look(cl, tg):
    CAM.location = cl; d = Vector(tg) - Vector(cl); CAM.rotation_euler = d.to_track_quat("-Z", "Y").to_euler(); CAM.data.dof.focus_distance = d.length
def _V(x, t):   # "hero" = hero_path(t); "hero_cam" = HERO_CAM(t) defined in the body (chase camera)
    if x == "hero": return hero_path(t)[0] + Vector((0, 0, 0.02))
    if x == "hero_cam": return HERO_CAM(t)
    return Vector(x)
def _pose(s, e, t):   # pose inside one shot at eased progress e
    return _V(s[1], t).lerp(_V(s[3], t), e), _V(s[2], t).lerp(_V(s[4], t), e), s[5] + (s[6] - s[5]) * e
def shot_cam(t):
    n = len(SHOTS); i = max(j for j in range(n) if SHOTS[j][0] <= t) if t >= SHOTS[0][0] else 0
    t0 = SHOTS[i][0]; t1 = SHOTS[i + 1][0] if i + 1 < n else TOTAL
    s = SHOTS[i]; nxt = SHOTS[(i + 1) % n]; mv = min(MOVE, 0.45 * (t1 - t0))
    hold_end = t1 - mv
    if t < hold_end:   # drift inside the shot
        u = clamp((t - t0) / max(hold_end - t0, 0.01)); e = u * u * (3 - 2 * u) * 0.6 + u * 0.4
        cl, tg, lens = _pose(s, e, t)
    else:              # camera move into the next shot's start pose
        a_cl, a_tg, a_lens = _pose(s, 1.0, t); b_cl, b_tg, b_lens = _pose(nxt, 0.0, t)
        u = clamp((t - hold_end) / mv); e = u * u * u * (u * (u * 6 - 15) + 10)   # smootherstep
        arc = ARC * math.sin(math.pi * e) * min(1.0, (a_cl - b_cl).length / 1.5)
        cl = a_cl.lerp(b_cl, e) + Vector((0, 0, arc)); tg = a_tg.lerp(b_tg, e)
        lens = a_lens + (b_lens - a_lens) * e - 4.0 * math.sin(math.pi * e)   # slight widen mid-move
    look(cl, tg); CAM.data.lens = lens; CAM.data.dof.aperture_fstop = s[7]

def anchors_px():
    from bpy_extras.object_utils import world_to_camera_view
    bpy.context.view_layer.update(); out = {}
    for k, v in ANCH.items():
        c = world_to_camera_view(sc, CAM, Vector(v))
        if c.z > 0: out[k] = [round(c.x * 1080, 1), round((1 - c.y) * 1920, 1)]
    return out
if MODE == "test":
    import time
    os.makedirs("/home/claude/PROJ/test", exist_ok=True)
    for tt in A[1:]:
        t = float(tt); pose(t); sc.render.filepath = f"/home/claude/PROJ/test/t_{t:05.2f}.png"
        t0 = time.time(); bpy.ops.render.render(write_still=True); print("T", t, round(time.time() - t0, 2))
elif MODE == "render":
    os.makedirs(OUT, exist_ok=True); os.makedirs("/home/claude/PROJ/anch", exist_ok=True)
    for fi in range(int(A[1]), int(A[2]), int(A[3]) if len(A) > 3 else 1):
        path = f"{OUT}/f_{fi:05d}.png"
        if os.path.exists(path): continue
        pose(fi / FPS); json.dump(anchors_px(), open(f"/home/claude/PROJ/anch/a_{fi:05d}.json", "w"))
        sc.render.filepath = path; bpy.ops.render.render(write_still=True)
