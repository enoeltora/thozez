---
name: indo-diorama-shorts
description: Make an Indonesian-language vertical short (YouTube Shorts, TikTok, Reels) in the solid miniature-diorama style with a native Indonesian AI voice, Indonesian on-screen text, new music, minimal SFX, two thumbnails and Indonesian upload details.
---

# Indonesian diorama Shorts (separate channel from Q-30)

This is its own channel/series, kept apart from the English Q-30 channel. Do NOT write into the Q-30 project docs (master upload list, automation log) and do NOT post anything until the person says the new social accounts are ready and names them.

Everything is in Bahasa Indonesia: narration, headlines, captions, tags, card labels, thumbnails, title, description, tags and pinned comment. The skill ships a full worked example (video "Bagaimana Kalau Internet Mati Sehari?", 49.6 s) in `scripts/example_internet/`; copy it and change the content rather than starting from scratch.

Before writing a script, read `references/playbook.md` (rules taken from the person's reference reels) and apply every rule; the compositor has a numbered step chip (`STEPS`).

**Since Dec 20, 2026 (growth strategy v2) every video also has:** a BIG frame-0 claim (3-5 words, 104 px, `CLAIM` in comp_net.py) over the payoff visual, spoken within ~1.5-1.9 s, with a sound hit at 0.0 s (`impact()` in the SFX); an open loop in the first 3 s; a picture change every 1.5-2.5 s; the "FAKTA #NN" badge; a 1.5 s "Follow buat fakta besok" end card before the loop; the claim fading back in on the last 0.45 s so the loop frame = frame 0. Check frame 0 at phone size (360x640) before posting. example_shots is now video #10 (Jakarta subsidence); its README lists the knobs.

**Dec 21, 2026:** newest bodies are `example_shots/body_telur.py` (24 s, life-cycle loop) and `body_warna.py` (fireworks particles); see the README for the hero-target fix, sequel packaging and the hook A/B test.

**Since Dec 19, 2026 start from `scripts/example_shots/`** (video #8 "Kenapa Nyamuk Lebih Suka Gigit Kamu?", 34.2 s), not from example_internet. It builds the playbook into the template:
- `body.py`: camera = `SHOTS` list joined by CAMERA MOVES, NEVER hard cuts (person, Dec 20, 2026: "Do not use cut to cut on transition, use motion camera control"). A new close hero shot every 2-4 s, and the camera flies from one shot into the next in `MOVE` = 0.5-0.9 s (smootherstep, slight arc `ARC`, lens breathe, EEVEE motion blur on): push-ins, pull-outs, orbits, fly-overs, a fly-through of a cutaway; plan neighbouring shots so the move between them is short and readable (e.g. push from a wide into the part the narration names next). Any scene state reset must happen off-frame during a move or be animated on screen; each shot `(t_start, cam_from, tgt_from, cam_to, tgt_to, lens_from, lens_to, fstop)`; `"hero"` as a target tracks `hero_path(t)`; `zc(zone, x, y, z)` gives zone-local points). The ring of zones is the map; most shots are close hero shots. Loop: the last shot ends exactly on the first shot's start pose and all moving things are periodic in TOTAL.
- `comp_net.py`: captions in the UPPER third (`CAP_Y = 450`, `CAP_SIZE = 66`, `CAP_WORDS = 3`, keyword in the selection box), `HEADLINES = False` (no competing headline), always-on badge (frame 1 = loop frame), share CTA pill (`SHARE`, `SHARE_T`, "Kirim ke temanmu yang...") that fades before the end, credit line `CREDIT` bottom-left, tags only below y 540.
- Narration is ~60 spoken words for 33-35 s with "jon" (about 1.8 words/s incl. pauses; gap 0.26 s). If it runs long, `atempo` up to 1.04 and divide the word timings.
- `wt()` matches the bare word: write `wt("tiga")`, never `wt("tiga:")` (punctuation is stripped before matching; a miss returns 0.0 and fires the event at t = 0).
- Render speed in this workspace: ~9 frames/min with 3 processes on 2 cores (~2 h per 35 s video). Render the first video, then the second.

## 0. Setup (once per new workspace)
1. `bash <skill_dir>/scripts/setup.sh <skill_dir>`. It installs Blender 4.0 (EEVEE, headless via xvfb-run), ffmpeg, PyTorch + torchaudio + torchcodec + coqui-tts (from PyPI; download.pytorch.org is blocked in this workspace), the fonts, the helper library into `/home/claude/idlib/`, the narration voice Libra-TTS into `/home/claude/idvoice/Libra-TTS` (code from GitHub, weights from huggingface.co, which is reachable since Dec 2026), and the old fallback voice (GitHub: drat/TTS-Indonesia-Gratis g2p, Wikidepia/indonesian-tts v1.2 checkpoint, ~346 MB).
2. Make the project folder: `cp -r <skill_dir>/scripts/example_internet /home/claude/<slug>` then replace the path everywhere: `sed -i 's#/home/claude/net#/home/claude/<slug>#g' /home/claude/<slug>/*` (also edit the paths in `thumb_config.json`).

## 1. Topic and facts
- Ask which topic (offer 3-5 with a one-line Indonesian hook) unless the person named one. Good fits: everyday "bagaimana cara kerja", "bagaimana kalau…", Indonesia-relevant science and economy (BI, BPS, APJII, BMKG data).
- Check every number against primary sources (Bank Indonesia, BPS, APJII, BMKG, company releases, research labs). No numbers the sources don't give; targets called targets; derived numbers explained in the description; name unsolved problems for "what if" topics. Search in Indonesian and English.

## 2. Script + voice
- 12-14 short sentences, about 45-52 s (the person's current rule is 30-35 s, about 10-12 short sentences; the voice speaks ~2.2 words/s). Hook question in the first line; the last line leads back into the first (loop).
- Voice (person's choice, Dec 19, 2026): **Libra-TTS voice "jon", style "documentary"**, via `/home/claude/idlib/idvoice.py` (`synth(text) -> (samples, 24000)`). Apache-2.0, commercial use allowed. About 1 minute of CPU per 15 s of speech. Voice from 0.0 s, no lead silence. Use the old "wibowo" voice (`idtts.py`) only if Libra fails, and say so.
- Voice credit in every description: "Suara: AI (Libra-TTS, suara \"jon\", open-source Apache-2.0)".
- Edit `narrate_net.py` (list `P`). Tokens `{spoken|caption}`: spell what the g2p gets wrong and show digits in captions, e.g. `{ji pi es|GPS}`, `{kiuris|QRIS}`, `{wotsap|WhatsApp}`, `{es em es|SMS}`, `{onlain|online}`, `{dua ratus juta|200 juta}`, `{sembilan puluh sembilan persen|99%}`. Check tricky words with `g2p_id.G2P()(word)` before voicing. Then `ffmpeg -i narration_raw.wav -ar 48000 narration.wav`.
- Send the person a draft MP3 of the narration early.
- LICENCE: Libra-TTS (current voice) is Apache-2.0, fine for a monetised channel. The OLD fallback: the Wikidepia voice model says "do not use for commercial purposes", and the Piper id_ID voice's dataset is CC BY-NC-SA. Note it in the description; if the channel is monetised, re-voice with a commercially licensed voice (e.g. a paid ElevenLabs plan) first. Kokoro voices are commercial-safe but had a foreign accent, and the person wanted a native speaker.

## 3. Scene (Blender) — see references/style.md for the full look rules
- `head.py` (materials, helpers) + `body.py` (world, zones, camera keys K, `pose(t)`), joined: `cat head.py body.py > scene.py`.
- One continuous camera move over a ring of 4-6 zones (radius 7) around a central hero; keys `(t, cam_ang, cam_r, cam_z, tgt_ang, tgt_r, tgt_z, lens, fstop)` with monotone Hermite tangents; macro moments at ~40-50 mm f/1.5-1.8. Last key = first key + 360° so the loop matches; every object visible at the start must return to its start state.
- Time events to words with `wt("word")` (bare lowercase word; `wt("word", 1)` for the 2nd occurrence).
- Invented textures with PIL (`make_tex.py`): never real logos or brands.
- Test: `xvfb-run -a blender -b -P scene.py -- test 0 4.0 8.5 ...`, contact sheet `python3 /home/claude/idlib/sheet.py out.png <t...>`. Check every zone from the camera.
- Render: set NF = TOTAL×30 in `render.sh`, then `nohup bash render.sh &` (3 interleaved processes; existing frames are skipped, so just relaunch after a workspace restart). ~13 frames/min on 2 cores (≈2 h for 50 s). Background work stops when the session goes idle: keep working or waiting (sleep ≤10 min per call) until done; check `pgrep -f "blender -b"` after any restart.

## 4. Text overlay (compositor `comp_net.py`)
- SaaS style: pill badge (e.g. "BAGAIMANA KALAU × INTERNET", "CARA KERJA × …"), gradient headline per beat with the key word in red, glass stat cards (label ≤16 chars when there is a delta pill), captions at the bottom with the red selection box, 3D-pinned tags, "Ilustrasi" note, "Ikuti untuk lainnya" pill at the end. Edit HEADS, CARDS, TAGS.
- Background gradient: one per video, rotate MESH / FLOW / PRISM / AURORA (`add_mesh`, `add_flow`, `add_prism`, `add_aurora`). The first video used MESH.
- Check stills while rendering: `python3 comp_net.py still <t> ...` (needs frames t and t-1/30).
- Composite in 4 parallel chunks: `python3 comp_net.py <start> <end> part_<start>.mp4`, then ffmpeg concat.

## 5. Audio
- Music: a NEW original track every video, composed in code (example "Sinyal": E minor, 104 BPM data blips; it drops out when the story says "mati"). Change key, BPM, timbre and the ENERGY/CUT curves to the story.
- SFX: minimal; soft WIND gusts on zone changes (no whooshes), card clicks, tiny pops/ticks, 1 gentle low hit, a few story sounds.
- Mux with `mux.sh <video> <out>`: music and SFX ducked under the voice, loudnorm -14 LUFS.

## 6. Deliverables
1. `<slug>_FINAL.mp4` (1080x1920). Compare the first and last frames before delivering.
2. Two thumbnails with `thumb_render.py` (after the main render, never during it) + `python3 /home/claude/idlib/thumb.py thumb_config.json`: `<slug>_thumbnail_vertical.png` (1080x1920) and `<slug>_thumbnail_1280x720.png`. 2-4 Indonesian words + 1 number.
3. Upload details in Indonesian, same format as `example_internet/upload_entry.txt` (title ≤70 chars + #shorts, alt title, description, Sumber, Catatan, Suara/Musik credit, 3-5 hashtags, tags, pinned comment question, category, synthetic-content note, voice licence note, timing in WIB). Keep a running list of this channel's videos in a separate doc (not the Q-30 master list).
4. Posting: only after the person sets up the new channel's accounts. AI-generated label on for every post.

## Detailed props with Sculta (person, Dec 21, 2026)
For complex hard-surface objects (a detailed chip, a phone, a machine part, gears, a tool, a turbine, a valve) model them in **Sculta** instead of hand-building them from many bpy primitives: faster and far fewer tokens. Blender stays for lighting, camera moves, animation and render.
1. Look in `models/` first and reuse or tweak an existing `.sculta` file (e.g. `models/bga_chip.sculta`). Save every new model in `models/` (push it), so the library grows and later videos cost less.
2. Write one `.sculta` script per prop (reference: `cd /home/claude/sculta && npx sculta-3d spec`; full guide `node_modules/sculta-3d/SKILL.md`, read once). Use `units("mm")`, named parts with `mat(...)` (metallic/roughness/emissive work), `text3d` for labels, comprehensions for repeated pins/holes/teeth. Keep moving parts as separate named parts (they import as separate objects to animate).
3. Build + preview in one call: `cd /home/claude/sculta && npx sculta-3d eval --scene --out /home/claude/<slug>/models/X.glb --render X.png --view iso --size 512 X.sculta`; check WT=ok and look at the png once.
4. In the scene script: `exec(open("/home/claude/idlib/sculta_import.py").read())`, then `obj = load_glb(path, parent=zone, size=1.2, loc=(...), rot_z=...)`. The root empty animates like any prop; child objects keep their part names. Add a rim light if metal looks flat.

## Reference style from the laptop screens (person, Dec 24, 2026; refs @alphenex.ai DhRyjK1Ov8K, @damianodesu DhQw8W_N1f0)
The person: use ONLY what plays on the laptop/monitor screen in those refs as the reference. Do NOT put our video in a desk/monitor/phone-filmed frame (no desk_frame.py, no "camera shooting a laptop" look): our videos stay full-screen 1080x1920.
What to copy from the screen content:
- Bold, saturated colour worlds (deep red, warm orange, yellow, clean white studio), one strong colour per world, glossy lighting.
- Chunky 3D words and big 3D numbers as objects in the scene ("THIS", "54,40x"), revealed with motion.
- A glossy / chrome hero object (e.g. a chrome ball) that the camera follows from world to world, with continuous camera moves (no cuts).
- Premium motion-design pacing at 30 fps: something moves every moment; clean minimal backgrounds.
- Comment-keyword CTA in every caption ("Komen 'MAU' ..."): the refs got 8 and 682 comments with it.


## DEFAULT STYLE FROM DEC 25, 2026 (person): scripts/world_film
One video a day in the full 3D "world film" style. Read scripts/world_film/README.md and start from its files. It overrides the older style notes above (saturated orange/yellow worlds, 20-25 s length, example_shots templates).
