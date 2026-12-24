# Indonesian narration, voice "jon" (Libra-TTS, documentary style, via /home/claude/idlib/idvoice.py). Tokens {spoken|caption}.
# Speed: use ffmpeg atempo afterwards (e.g. 1.05) and divide the word timings by the same factor.
import re, json, sys, numpy as np, soundfile as sf
sys.path.insert(0, "/home/claude/idlib"); import idvoice
P = [
"Jakarta turun {empat meter|4 meter}.",
"Di beberapa titik. Dan penyebabnya bukan laut.",
"Satu: sumur menyedot air tanah.",
"Dua: lapisan lempung kehilangan air, lalu memadat, seperti spons diperas.",
"Tiga: tanah di atasnya ikut turun, {tiga sampai sepuluh senti|3-10 cm} setahun.",
"Muara Baru kini {dua koma empat meter|2,4 meter} di bawah laut saat pasang.",
"Dan tanah yang sudah turun, hampir tidak bisa naik lagi.",
"Semua karena air yang kita sedot, sampai",
]
def syl(w):
    w = re.sub(r"[^a-z]", "", w.lower()); return max(1, len(re.findall(r"[aeiou]+", w)))
def toks(p):
    out = []
    for m in re.finditer(r"\{([^|}]+)\|([^}]+)\}(\S*)|(\S+)", p):
        if m.group(4): out.append((m.group(4), m.group(4)))
        else: out.append((m.group(1) + m.group(3), m.group(2) + m.group(3)))
    return out
audio = []; SR = None; t = 0.0; words = []
for p in P:
    if p[0] == "#":   # "#1.5" = 1.5 s of silence (e.g. while the viewer does a test)
        n = float(p[1:]); audio.append(np.zeros(int(n * SR), np.float32)); t += n; continue
    tk = toks(p); spoken = " ".join(s for s, d in tk)
    s, SR = idvoice.synth(spoken)
    thr = 0.02 * np.abs(s).max(); nz = np.where(np.abs(s) > thr)[0]
    s = s[max(0, nz[0] - int(0.02 * SR)):min(len(s), nz[-1] + int(0.06 * SR))]
    dur = len(s) / SR
    # caption words: split display text; weight by spoken syllables of the matching token
    wts = []; disp = []
    for sp, d in tk:
        n = sum(syl(x) for x in sp.split()) + 0.35
        ds = d.split()
        for x in ds: disp.append(x); wts.append(n / len(ds))
    tot = sum(wts); c = t
    for w, x in zip(disp, wts):
        dd = dur * x / tot; words.append([w, round(c, 3), round(c + dd * 0.92, 3)]); c += dd
    audio.append(s); t += dur
    gap = 0.26 if p[-1] in ".?" else 0.12
    audio.append(np.zeros(int(gap * SR), np.float32)); t += gap
y = np.concatenate(audio); y = y / np.abs(y).max() * 0.89
sf.write("/home/claude/turun/narration_raw.wav", y, SR); json.dump(words, open("/home/claude/turun/narration_words.json", "w"), ensure_ascii=False)
print("LEN", round(len(y) / SR, 2), "s", len(words), "words", SR)
