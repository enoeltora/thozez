import sys, json, os, re
sys.path.insert(0, "/home/claude/idvoice/tig")
import numpy as np, soundfile as sf
from g2p_id import G2P
from TTS.utils.synthesizer import Synthesizer
D = "/home/claude/idvoice/tig/g2p_id/data/"
cfg = json.load(open(D + "config.json")); cfg["model_args"]["speakers_file"] = D + "speakers.pth"
json.dump(cfg, open("/home/claude/idvoice/id_config.json", "w"))
syn = Synthesizer(tts_checkpoint="/home/claude/idvoice/ckpt.pth", tts_config_path="/home/claude/idvoice/id_config.json", use_cuda=False)
g2p = G2P()
def say(text, spk, out):
    ph = g2p(text)
    wav = syn.tts(ph, speaker_name=spk)
    sf.write(out, np.array(wav, np.float32), syn.output_sample_rate); return ph
if __name__ == "__main__":
    print(syn.tts_model.speaker_manager.speaker_names)
    for spk in sys.argv[2:]:
        print(spk, say(sys.argv[1], spk, f"/home/claude/net/id_{spk}.wav"))
