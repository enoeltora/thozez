# Narration voice (person's choice, Dec 19, 2026): Libra-TTS (Apache-2.0, commercial use OK),
# voice "jon", style "documentary", Indonesian. Installed by setup.sh from github.com/ekambrar100/Libra-TTS,
# weights Ekam/Libra-TTS from Hugging Face. ONNX on CPU: about 1 minute per 15 s of speech.
# Libra reads raw numbers, but keep the {spoken|caption} tokens so captions and speech stay in sync.
import numpy as np
VOICE, STYLE, LANG = "jon", "documentary", "id"
_t = None
def engine():
    global _t
    if _t is None:
        from libra_tts import LibraTTS
        _t = LibraTTS()
    return _t
def synth(text, voice=VOICE, style=STYLE, pace=None, seed=0):
    """float32 mono samples and the sample rate (24000)"""
    t = engine(); kw = dict(voice=voice, style=style, lang=LANG, seed=seed)
    if pace: kw["pace"] = pace          # "slow" or "fast"
    return np.asarray(t.synthesize(text, **kw), np.float32), t.sample_rate
if __name__ == "__main__":
    import sys, soundfile as sf
    a, sr = synth(sys.argv[1]); sf.write(sys.argv[2] if len(sys.argv) > 2 else "voice_test.wav", a, sr); print(len(a) / sr, "s")
