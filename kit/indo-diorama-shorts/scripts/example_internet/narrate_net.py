# Indonesian narration, native voice "wibowo" (Wikidepia Indonesian TTS v1.2, Coqui VITS). Tokens {spoken|caption}.
import re, json, sys, numpy as np, soundfile as sf
sys.path.insert(0, "/home/claude/idlib"); import idtts
LS = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
P = [
"Bagaimana kalau internet mati satu hari penuh?",
"Pagi hari, aplikasi ojek dan peta berhenti memuat.",
"Tapi {ji pi es|GPS} masih jalan, karena sinyalnya datang langsung dari satelit.",
"Siang, bayar pakai {kiuris|QRIS} gagal.",
"Padahal, kita melakukan hampir {dua ratus juta|200 juta} pembayaran digital setiap hari.",
"Pesan {wotsap|WhatsApp} tidak terkirim.",
"Tapi telepon dan {es em es|SMS} biasa masih bisa.",
"Jadi, bisakah internet benar-benar mati?",
"{sembilan puluh sembilan persen|99%} data antarbenua lewat kabel di dasar laut.",
"Tidak ada satu tombol untuk mematikan semuanya.",
"Tapi tahun lalu, satu gangguan di pusat data Amazon membuat ribuan aplikasi kacau hampir {lima belas|15} jam.",
"Kini {dua ratus dua puluh sembilan juta|229 juta} orang Indonesia sudah {onlain|online}.",
"Jadi, siapkah kamu kalau besok internet mati?",
]
idtts.syn.tts_model.length_scale = LS
def syl(w):
    w = re.sub(r"[^a-z]", "", w.lower()); return max(1, len(re.findall(r"[aeiou]+", w)))
def toks(p):
    out = []
    for m in re.finditer(r"\{([^|}]+)\|([^}]+)\}(\S*)|(\S+)", p):
        if m.group(4): out.append((m.group(4), m.group(4)))
        else: out.append((m.group(1) + m.group(3), m.group(2) + m.group(3)))
    return out
audio = []; SR = None; t = 0.12; words = []
for p in P:
    tk = toks(p); spoken = " ".join(s for s, d in tk)
    ph = idtts.g2p(spoken); s = np.array(idtts.syn.tts(ph, speaker_name="wibowo"), np.float32); SR = idtts.syn.output_sample_rate
    if not audio: audio.append(np.zeros(int(0.12 * SR), np.float32))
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
    gap = 0.34 if p[-1] in ".?" else 0.12
    audio.append(np.zeros(int(gap * SR), np.float32)); t += gap
y = np.concatenate(audio); y = y / np.abs(y).max() * 0.89
sf.write("/home/claude/net/narration_raw.wav", y, SR); json.dump(words, open("/home/claude/net/narration_words.json", "w"), ensure_ascii=False)
print("LEN", round(len(y) / SR, 2), "s", len(words), "words", SR)
