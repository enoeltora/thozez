import sys, json, numpy as np, soundfile as sf
sys.path.insert(0, "/home/claude/idlib"); import idvoice
P = [(.15, "Kenapa earphone bisa bikin sunyi?"), (2.40, "Di dalamnya ada mikrofon, yang ikut mendengar.")]; W = []; y = None
for t0, s in P:
    x, sr = idvoice.synth(s); x = np.asarray(x, np.float32).squeeze(); k = np.where(abs(x) > .024 * abs(x).max())[0]; x = x[max(0, k[0] - 200):k[-1] + 1200]; y = np.zeros(int(6.05 * sr), np.float32) if y is None else y; i = int(t0 * sr); n = min(len(x), len(y) - i); y[i:i + n] += x[:n]; ws = s.split(); c = np.cumsum([0] + [len(w) + 2 for w in ws]) / sum(len(w) + 2 for w in ws) * len(x) / sr; W += [[w, round(t0 + c[j], 3), round(t0 + c[j + 1], 3)] for j, w in enumerate(ws)]; print(s, round(len(x) / sr, 2), flush=True)
sf.write("nar.wav", y, sr); json.dump(W, open("words.json", "w"))
