import bpy, sys, os; bpy.ops.wm.read_factory_settings(use_empty=True); LOOK_DIR = os.path.dirname(os.path.dirname(os.path.abspath(sys.argv[sys.argv.index("-P") + 1])))   # kit world_film folder
for q in ("look.py", "motion.py", "mech.py"):
    exec(open(LOOK_DIR + "/" + q).read())
M = init(); random.seed(4); FPS = 30; TOTAL = 8.0
RD = paint("red", "#D2101C", "#FF6A5E"); WH = paint("wht", "#ECE9E4", "#FFFFFF", .3); BK = paint("blk", "#17171B", "#6E7078", .38); SV = paint("slv", "#C4C7CE", "#FFFFFF", .22, 1., 0.); GD = paint("gld", "#E09A1C", "#FFD873", .28, .55); DK = paint("dk", "#3A3D45", "#9A9EA8", .35, .8, .2)
rice = surface("rice", "#FFF8EA", .55, 0., grain=.1); hot = surface("hot", "#FF3A12", .4, 0., grain=.1); hb = hot.node_tree.nodes["Principled BSDF"]
for l in list(hb.inputs["Emission Strength"].links) + list(hb.inputs["Emission Color"].links): hot.node_tree.links.remove(l)
hb.inputs["Emission Color"].default_value = (1, .045, .008, 1); hb.inputs["Emission Strength"].default_value = 1.1
C = emp("cook"); E = lambda n: emp(n, (0, 0, 0), C)
feet = E("feet"); [disc(f"ft{a}", .13, .12, M["rubber"], feet, (1.0 * math.cos(math.radians(a)), 1.0 * math.sin(math.radians(a)), 0)) for a in (0, 60, 120, 180)]
base = E("base"); cutturn("bs", [(0, .12), (1.20, .12), (1.27, .17), (1.27, .22), (0, .22)], BK, base); [bolt(f"bb{a}", .055, M["steel"], base, (1.08 * math.cos(math.radians(a)), 1.08 * math.sin(math.radians(a)), .22), socket=False) for a in (-30, 30, 90, 150, 210)]
body = E("body"); cutturn("bd", [(1.22, .16), (1.30, .16), (1.36, .22), (1.43, .55), (1.46, 1.1), (1.44, 1.64), (1.41, 1.68), (1.36, 1.68), (1.36, 1.62), (1.38, 1.1), (1.35, .57), (1.29, .27), (1.22, .24)], RD, body)
cutturn("band", [(1.445, .60), (1.475, .60), (1.485, .62), (1.485, .68), (1.475, .70), (1.45, .70)], SV, body)
for s in (-1, 1): edged(plate(f"hd{s}", rounded(.36, .52, .14), .24, BK[0], body, (1.60 * s, 0, 1.28), (math.pi / 2, 0, 0), .02), .045, BK); disc(f"hs{s}", .07, .03, M["steel"], body, (1.60 * s, -.125, 1.28), (math.pi / 2, 0, 0), n=32)
heat = E("heat"); cutturn("hp", [(.33, .50), (.86, .50), (.94, .55), (.95, .60), (.90, .635), (.33, .635)], DK, heat); [cutturn(f"hc{i}", [(r + .038 * math.cos(q * math.pi / 5), .562 + .038 * math.sin(q * math.pi / 5)) for q in range(10)], (hot,) * 3, heat, keep=(-45.5, 225.5)) for i, r in enumerate((.47, .62, .77))]
for a in (0, 90, 180): turn(f"leg{a}", [(0, .22), (.05, .22), (.05, .50), (0, .50)], M["steel"], heat, (.80 * math.cos(math.radians(a)), .80 * math.sin(math.radians(a)), 0), n=24)
pot = E("pot"); cutturn("pt", [(0, .645), (.90, .645), (1.06, .73), (1.14, .90), (1.16, 1.66), (1.33, 1.69), (1.36, 1.72), (1.33, 1.75), (1.12, 1.73), (1.08, .93), (1.01, .79), (.88, .705), (0, .705)], SV, pot)
ric = E("ric"); cutturn("rc", [(0, .708), (.87, .708), (1.00, .80), (1.07, .94), (1.09, 1.26), (0, 1.30)], (rice,) * 3, ric, keep=(-44.4, 224.4)); grains("rg", 2600, rice, ric, 1.05, 1.30, (-44, 224))
def fc(g):
    r = g.uniform(.05, 1.04); z = g.uniform(.76 + max(0, r - .85) * .9, 1.27); a = math.radians(g.choice((-45, 225))); return (r * math.cos(a), r * math.sin(a) - .012, z)
grains("rf", 1500, rice, ric, 1, 1, seed=5, face=fc)
th = E("th"); cutturn("cup", [(.24, .30), (.29, .30), (.31, .32), (.31, .62), (.29, .64), (0, .64), (0, .60), (.25, .60), (.25, .34), (.24, .34)], SV, th); fer = turn("fer", [(0, .470), (.155, .470), (.172, .485), (.172, .585), (.155, .598), (0, .598)], GD[0], th, n=64)
mag = emp("mag", (0, 0, 0), C); turn("mg", [(0, .335), (.155, .335), (.172, .35), (.172, .453), (.155, .468), (0, .468)], RD[0], mag, n=64); turn("mr", [(0, .10), (.045, .10), (.045, .37), (0, .37)], M["polish"], mag, n=32); turn("fl", [(0, .305), (.215, .305), (.23, .315), (.23, .33), (.215, .338), (0, .338)], M["polish"], mag, n=64)
sp = spring("spr", .205, .013, -.258, 4, M["polish"], C, (0, 0, .598))
lev = emp("lev", (0, .55, .13), C); edged(box("lv", (.13, 2.15, .05), GD[0], lev, (0, -1.02, 0), bev=0), .012, GD); edged(box("sw", (.46, .14, .20), WH[0], lev, (0, -2.10, .02), bev=0), .035, WH)
lid = E("lid"); cutturn("ld", [(0, 2.20), (.5, 2.17), (.95, 2.04), (1.26, 1.86), (1.38, 1.76), (1.42, 1.76), (1.42, 1.80), (1.30, 1.93), (.98, 2.12), (.52, 2.25), (0, 2.28)], WH, lid); turn("kn", [(0, 2.27), (.10, 2.27), (.10, 2.36), (.24, 2.41), (.26, 2.47), (.22, 2.53), (0, 2.55)], BK[0], lid, n=48)
