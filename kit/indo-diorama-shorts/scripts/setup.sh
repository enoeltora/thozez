#!/bin/bash
# One-time workspace setup for Indonesian diorama Shorts. Run: bash setup.sh <skill_dir>
set -e
SK=${1:-$(cd "$(dirname "$0")/.." && pwd)}
apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq blender xvfb ffmpeg git > /dev/null
pip install -q --break-system-packages numpy scipy pillow soundfile coqui-tts sacremoses nltk onnxruntime torch torchaudio torchcodec 2>&1 | grep -v -i warn || true
# fonts
mkdir -p /usr/share/fonts/truetype/google-fonts/ofl/montserrat /usr/share/fonts/opentype/inter
cp "$SK/fonts/Montserrat-wght.ttf" "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
cp "$SK/fonts/Montserrat-Black.ttf" /usr/share/fonts/truetype/google-fonts/ofl/montserrat/
cp "$SK"/fonts/Inter*.otf /usr/share/fonts/opentype/inter/; fc-cache -f > /dev/null
# helper library
mkdir -p /home/claude/idlib && cp "$SK"/scripts/lib/*.py /home/claude/idlib/
# narration voice: Libra-TTS (Apache-2.0), voice "jon" (person's choice Dec 19, 2026). Code from GitHub, weights from Hugging Face.
mkdir -p /home/claude/idvoice && cd /home/claude/idvoice
[ -d Libra-TTS ] || git clone -q --depth 1 https://github.com/ekambrar100/Libra-TTS
pip install -q --break-system-packages "./Libra-TTS[onnx]" 2>&1 | grep -v -i warn || true
python3 -c "import sys; sys.path.insert(0,'/home/claude/idlib'); import idvoice; a,sr=idvoice.synth('Halo.'); print('VOICE OK', len(a)/sr)"
# OLD voice, fallback only if Libra fails (non-commercial licence): native Indonesian voice (Wikidepia Indonesian TTS v1.2 via the TTS-Indonesia-Gratis g2p package). ~346 MB, from GitHub.
mkdir -p /home/claude/idvoice && cd /home/claude/idvoice
[ -d tig ] || git clone -q --depth 1 https://github.com/drat/TTS-Indonesia-Gratis tig
[ -f ckpt.pth ] || curl -sL -o ckpt.pth https://github.com/Wikidepia/indonesian-tts/releases/download/v1.2/checkpoint_1260000-inference.pth
python3 -c "import nltk" 
# Sculta (person, Dec 21, 2026): text-scripted hard-surface 3D models -> .glb for Blender. GPL-3.0 tool, npm.
mkdir -p /home/claude/sculta && cd /home/claude/sculta && { [ -d node_modules/sculta-3d ] || npm i -s sculta-3d >/dev/null 2>&1; }
apt-get install -y -qq python3-numpy > /dev/null   # Blender glTF importer needs numpy
blender --version | head -1
echo "SETUP OK"
