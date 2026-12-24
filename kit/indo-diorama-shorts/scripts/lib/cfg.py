# usage: python3 cfg.py <proj> <cfgfile>; cfgfile defines TOTAL, CARDS, TAGS, CLAIM, FOLLOW_T, CREDIT, SHARE, STEPS, BADGE, GRAD, OVR (python source strings)
import warnings; warnings.simplefilter("ignore")
import sys, re
p = sys.argv[1] + "/comp_net.py"; s = open(p).read(); C = {}; exec(open(sys.argv[2]).read(), C)
def block(s, start, new):
    a = s.index(start); depth = 0; i = s.index("[", a)
    for j in range(i, len(s)):
        if s[j] == "[": depth += 1
        elif s[j] == "]":
            depth -= 1
            if depth == 0: break
    e = s.index("\n", j); return s[:a] + new + s[e:]
s = re.sub(r"TOTAL = [0-9.]+; NF", f"TOTAL = {C['TOTAL']}; NF", s, 1)
s = block(s, "CARDS = [", C["CARDS"]); s = block(s, "TAGS = [", C["TAGS"])
s = re.sub(r"^CLAIM = .*$", lambda m: C["CLAIM"], s, 1, re.M)
s = re.sub(r'^FOLLOW = .*$', lambda m: f'FOLLOW = "Follow buat fakta besok"; FOLLOW_T = {C["FOLLOW_T"]}', s, 1, re.M)
s = re.sub(r"^CREDIT = .*$", lambda m: f'CREDIT = "{C["CREDIT"]}"', s, 1, re.M)
s = re.sub(r"^SHARE = .*$", lambda m: C["SHARE"], s, 1, re.M)
s = re.sub(r"^STEPS = .*$", lambda m: C["STEPS"], s, 1, re.M)
s = re.sub(r'def badge\(img, t, txt="[^"]*"', f'def badge(img, t, txt="{C["BADGE"]}"', s, 1)
s = re.sub(r"^    if t < 2\.1: anch = dict\(anch.*$", lambda m: "    " + C.get("OVR", "pass"), s, 1, re.M)
s = re.sub(r"img = add_(flow|mesh|prism|aurora)\(img, t\)", f"img = add_{C['GRAD']}(img, t)", s, 1)
if "ACC" in C: s = re.sub(r"^ACC = .*$", lambda m: C["ACC"], s, 1, re.M)
open(p, "w").write(s); print("cfg ok")
