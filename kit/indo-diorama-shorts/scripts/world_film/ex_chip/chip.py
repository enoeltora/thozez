import bpy, sys, os; bpy.ops.wm.read_factory_settings(use_empty=True); LOOK_DIR = os.path.dirname(os.path.dirname(os.path.abspath(sys.argv[sys.argv.index("-P") + 1])))
for q in ("look.py", "motion.py", "mech.py", "real.py", "tech.py"):
    exec(open(LOOK_DIR + "/" + q).read())
init(); random.seed(8); FPS = 30; TOTAL = 7.0; R = metals(); MAT.update(rubber=R["rubber"], dark=R["dark"], steel=R["steel"]); ROOT = emp("root", (0, 0, 0)); g = random.Random(3)
board("pcb", 11, 12, ROOT); paths = []
for s in (-1, 1):
    for k, tn in ((-.95, -.9), (0, .55 * s), (.95, .9)):
        paths += bus(s * 1.32, k * .75, s, 0, 8, .075, .45, tn * s, 2.2, 1.2) + bus(-k * .75, s * 1.32, 0, s, 8, .075, .45, tn * s, 2.4, 1.2)
sig = signal(); tr = traces("tr", paths, .034, 0., sig, ROOT); pads = [p[-1] for p in paths]; via = [disc(f"v{i}", .045, .016, R["brass"], ROOT, (x, y, .008), hole=.02, ch=.004, n=20) for i, (x, y) in enumerate(pads)]
free = lambda x, y, d=.17: max(abs(x), abs(y)) > 1.45 and all((x - a) ** 2 + (y - b) ** 2 > d * d for a, b in occ)
occ = [(p[i][0] + (p[i + 1][0] - p[i][0]) * u / 12, p[i][1] + (p[i + 1][1] - p[i][1]) * u / 12) for p in paths[::1] for i in range(3) for u in range(13)]; spots = []
for cx, cy, n in ((-1.95, 1.95, 1), (1.95, 1.95, 1), (-1.95, -1.95, 1), (1.95, -1.95, 1)):
    package(f"ic{cx}{cy}", cx * 1.12, cy * 1.12, .95, .62, R, ROOT, pins=11); occ += [(cx * 1.12 + a * .1, cy * 1.12 + b * .1) for a in range(-6, 7) for b in range(-5, 6)]
while len(spots) < 330:
    x, y = round(g.uniform(-5, 5) / .13) * .13, round(g.uniform(-5.5, 5.5) / .13) * .13
    if free(x, y): spots.append((x, y, g.random() < .5, g.choice((.8, 1., 1., 1.5)))); occ.append((x, y))
smd("c", spots[:230], R, ROOT); smd("r", spots[230:], R, ROOT, tan="#15161A")
for i, (x, y) in enumerate(((-3.6, .2), (3.7, -.4), (.2, 4.4), (-.4, -4.3))): disc(f"cap{i}", .30, .55, R["alu"], ROOT, (x, y, .08), ch=.035); disc(f"capb{i}", .33, .10, R["black"], ROOT, (x, y, 0.), ch=.02); box(f"capm{i}", (.12, .5, .012), R["red"], ROOT, (x + .16, y, .632), bev=.003)
sub = plate("sub", rounded(2.55, 2.55, .06), .12, real("sbm", "#16211C", .4, "cast", metal=0., wear=0., bump=.2, coat=.3), ROOT, (0, 0, .07), (0, 0, 0), .01)
ring = [(sx * 1.12, i * .16) for sx in (-1, 1) for i in range(-6, 7)] + [(i * .16, sy * 1.12) for sy in (-1, 1) for i in range(-6, 7)]; smd("sc", [(x, y, abs(x) > 1.05, .62) for x, y in ring], R, ROOT, z=.13)
die = box("die", (1.12, 1.30, .05), silicon(), ROOT, (0, 0, .165), bev=0); die["on"] = 0.; box("dieb", (1.16, 1.34, .04), R["dark"], ROOT, (0, 0, .155), bev=.004)
lid = emp("lid", (0, 0, 0), ROOT); edged_ = plate("ihs", rounded(1.98, 1.98, .10), .07, R["alu"], lid, (0, 0, .30), (0, 0, 0), .02); plate("ihs2", rounded(1.62, 1.62, .08), .05, real("lidt", "#BFC4CE", .20, "brushed", wear=.3, grime=.3), lid, (0, 0, .355), (0, 0, 0), .018)
[box(f"lf{i}", s, R["alu"], lid, p, bev=.008) for i, (s, p) in enumerate((((1.98, .12, .13), (0, .93, .21)), ((1.98, .12, .13), (0, -.93, .21)), ((.12, 1.98, .13), (.93, 0, .21)), ((.12, 1.98, .13), (-.93, 0, .21))))]
for a, sz, y in (("THOZEZ", .30, .16), ("SERI 01", .15, -.18)):
    c = bpy.data.curves.new(a, "FONT"); c.body = a; c.size = sz; c.align_x = "CENTER"; c.align_y = "CENTER"; c.extrude = .002; c.font = bpy.data.fonts.load(FONT_B, check_existing=True); o = bpy.data.objects.new(a, c); bpy.context.scene.collection.objects.link(o); o.parent = lid; o.location = (0, y, .381); c.materials.append(R["dark"])
