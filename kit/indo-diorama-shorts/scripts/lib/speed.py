import sys, json, subprocess
d, f = sys.argv[1], float(sys.argv[2])
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{d}/narration_raw.wav", "-af", f"atempo={f}", "-ar", "48000", f"{d}/narration.wav"], check=True)
w = json.load(open(f"{d}/narration_words.json")); w = [[a, round(b / f, 3), round(c / f, 3)] for a, b, c in w]
json.dump(w, open(f"{d}/narration_words.json", "w"), ensure_ascii=False)
print(" ".join(f"{a}@{b}" for a, b, c in w))
