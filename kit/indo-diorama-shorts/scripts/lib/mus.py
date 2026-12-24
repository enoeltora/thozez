# python3 mus.py <in.py> <out.py> BPM "CH" "BASS" "ENERGY" "CUT" a16 b16 p0 p1 g1 g2
import warnings; warnings.simplefilter("ignore")
import sys, re
a = sys.argv; s = open(a[1]).read()
s = re.sub(r"BPM = \d+", f"BPM = {a[3]}", s, 1); s = re.sub(r"^CH = .*$", "CH = " + a[4], s, count=1, flags=re.M); s = re.sub(r"^BASS = .*$", "BASS = " + a[5], s, count=1, flags=re.M)
s = re.sub(r"^ENERGY = .*$", "ENERGY = " + a[6], s, count=1, flags=re.M); s = re.sub(r"^CUT = .*$", "CUT = " + a[7], s, count=1, flags=re.M)
s = re.sub(r"if \([0-9.]+ < t0 < [0-9.]+\)", f"if ({a[8]} < t0 < {a[9]})", s, 1)
s = re.sub(r"if not \([0-9.]+ <= t < [0-9.]+\)", f"if not ({a[10]} <= t < {a[11]})", s, 1)
s = re.sub(r"add\(gong\(([0-9.]+), 3.[05]\), [0-9.]+, 0.0, 0.04\); add\(gong\(([0-9.]+), 3.0\), [0-9.]+,", lambda m: f"add(gong({m.group(1)}, 3.0), {a[12]}, 0.0, 0.04); add(gong({m.group(2)}, 3.0), {a[13]},", s, 1)
s = re.sub(r"rng = np.random.default_rng\(\d+\)", f"rng = np.random.default_rng({a[3]}7)", s, 1)
open(a[2], "w").write(s); print("mus ok")
