# Restore the Q-30 production kit in a fresh workspace
apt-get install -y blender xvfb ffmpeg   # Blender 4.0.2 (Ubuntu package)
pip install --break-system-packages kokoro-onnx soundfile pillow numpy scipy opencv-python-headless
# TTS model (~300 MB) -> /home/claude/tts/: kokoro-v1.0.onnx + voices-v1.0.bin (from the kokoro-onnx GitHub releases)
# Fonts: copy kits/fonts/*.otf to /usr/share/fonts/opentype/inter/ and Montserrat[wght].ttf to /usr/share/fonts/truetype/google-fonts/ofl/montserrat/
# Kit: cp -r kits/chip /home/claude/<newdir>; sed -i 's#/home/claude/chip#/home/claude/<newdir>#g' head.py b_post.py comp_*.py sfx_*.py mux.sh render.sh
# Scene = cat head.py b_pre.py b_main.py b_cam.py b_pose.py b_post.py > scene.py ; test stills: xvfb-run -a blender -b -P scene.py -- test 1.0 5.0 ...
# Full run: see kits/pipeline_template.sh (render -> 4 compositor chunks -> concat -> mux -> /mnt/user-data/outputs/<slug>_FINAL.mp4)

## Optional: Sculta (hero objects only)
`npm i -g sculta-3d` (v0.4.7). Use only for a complex hero object (chip package, gear, phone body, machine part):
write a .sculta script → `sculta eval --strict --out obj.glb --render obj_check.png obj.sculta` → check the PNG →
in Blender `bpy.ops.import_scene.gltf(filepath="obj.glb")`, then give it kit materials and animate as usual.
Simple shapes stay in bpy (cheaper). Language help: `sculta spec`.

## Dec 26: particle kit + sound kit
- kits/particles is a full working video (#46). Paths inside point to /home/claude/face: copy the folder there, then `bash tst.sh 0 5 10` for test frames.
- Blender needs numpy: `/usr/bin/python3.12 -m pip install --break-system-packages numpy==1.26.4` (use the Python that `blender -b --python-expr "import sys;print(sys.version)"` reports).
- Sound: write cues.py for the video, then `python3 sound_pro.py video_noaudio.mp4 out.mp4` (needs narration.wav and narration_words.json in the same folder). It replaces music_brain.py, sfx_brain.py and mux.sh.
- wip/status.txt = "date | number | step | time WIB". Update and push it when a run starts, when the render starts, and when the posts are scheduled.
