import re, json, sys, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
VOICE = sys.argv[1] if len(sys.argv) > 1 else "am_michael"
OUT = sys.argv[2] if len(sys.argv) > 2 else "narration"
P = [
"Stay awake for {twenty four hours|24 hours}, and your brain acts drunk.",
"It's like a blood alcohol level of {zero point one percent|0.10%}.",
"Then come microsleeps. You fall asleep for seconds, without meaning to.",
"In {nineteen sixty four|1964}, a teenager stayed awake for {two hundred and sixty four|264} hours. Eleven nights.",
"By day four, he was reportedly seeing things that weren't there.",
"Guinness no longer tracks that record. It's too dangerous.",
"So, how long have you been awake?",
]
k = Kokoro("/home/claude/tts/kokoro-v1.0.onnx", "/home/claude/tts/voices-v1.0.bin")
def syl(w):
    w = re.sub(r"[^a-z]", "", w.lower())
    if not w: return 1
    return max(1, len(re.findall(r"[aeiouy]+", w)) - (1 if w.endswith("e") and len(w) > 3 else 0))
def toks(p):
    out = []
    for m in re.finditer(r"\{([^|}]+)\|([^}]+)\}(\S*)|(\S+)", p):
        if m.group(4): out.append((m.group(4), m.group(4)))
        else: out.append((m.group(1) + m.group(3), m.group(2) + m.group(3)))
    return out
SR = 24000; audio = [np.zeros(int(0.15 * SR), np.float32)]; t = 0.15; words = []
for p in P:
    tk = toks(p); spoken = " ".join(s for s, d in tk)
    if "Rote Ndao" in spoken:
        ph = k.tokenizer.phonemize(spoken, "en-us").replace("ɹˈoʊt ˈɛndˈaʊ", "ɹˈoːtɛ əndˈɑːoʊ").replace("ɹˈoʊt ˈɛndˈaʊ,", "ɹˈoːtɛ əndˈɑːoʊ,")
        s, sr = k.create(ph, voice=VOICE, speed=1.18, lang="en-us", is_phonemes=True)
    else:
        s, sr = k.create(spoken, voice=VOICE, speed=1.18, lang="en-us")
    s = np.asarray(s, np.float32)
    thr = 0.02 * np.abs(s).max(); nz = np.where(np.abs(s) > thr)[0]
    a, b = max(0, nz[0] - int(0.02 * sr)), min(len(s), nz[-1] + int(0.06 * sr)); s = s[a:b]
    dur = len(s) / sr
    wt = [sum(syl(x) + 0.35 for x in sp.split()) for sp, d in tk]; tot = sum(wt); c = t
    for (sp, d), x in zip(tk, wt):
        dd = dur * x / tot; words.append([d, round(c, 3), round(c + dd * 0.92, 3)]); c += dd
    audio.append(s); t += dur
    e = p.rstrip("}")[-1]
    gap = 0.36 if e in ".?" else (0.26 if e == ":" else (0.14 if e == "," else 0.05))
    audio.append(np.zeros(int(gap * sr), np.float32)); t += gap
y = np.concatenate(audio); y = y / np.abs(y).max() * 0.89
sf.write(OUT + ".wav", y, SR); json.dump(words, open(OUT + "_words.json", "w"))
print(VOICE, round(len(y) / SR, 2), "s", len(words), "words")
