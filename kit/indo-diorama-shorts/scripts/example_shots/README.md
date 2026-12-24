# example_shots: the current template (updated Dec 25, 2026)

New on Dec 25 (#26 menguap 24.6 s FLOW, #27 titik buta 25.0 s PRISM, #28 perut 24.6 s AURORA). COLOUR WORLDS are the default look now (person's laptop-screen refs):
- FAST PATH: `bash ../lib/newproj.sh <slug>` -> edit P in narrate_net.py -> `speed.py` -> write `scene_<slug>.py` (copy body_uap.py) -> `bash ../lib/build.sh <slug> <TOTAL>` -> `dry.sh <slug>` (must print DRY OK) -> test -> `render.sh` -> `cfg.py` -> music/sfx -> composite -> mux.
- `part_world.py`: `WORLDS = [(t, colour)]` + `world(t)` (floor and background blend during the camera move), `only(t, {zone: [(in, out)]})` parks off-camera zones (clean frame, faster), `chunky()` thick 3D words/numbers, `Toy` peg doll with `.yawn(y)` face, glossy materials YEL/ORG/CRIM/TEAL/BLUEG/PORC. Colours that work under Filmic: orange (.85,.20,.015), red (.42,.008,.015), yellow (.95,.46,.02), teal (.01,.26,.28), purple (.16,.02,.30), white (.78,.74,.70).
- Frame 0 = ONE giant glossy face/organ filling the frame, already mid-action. New event at ~1 s (second 1 is where TikTok viewers leave).
- comp_net.py: `SCR` = light text scrims for bright worlds, soft text shadow, `ACC` accent colour (cfg `ACC`; yellow on orange/red worlds).
- Shot starts: `W(word, d=0.1-0.15)`, not 0.35: the 0.7 s camera move runs BEFORE the shot start, so a big lead leaves the frame empty while the last word (the punchline) is spoken. Payoff events (X, number) must land >= 0.8 s before the next shot start.
- `finish.sh <slug> <NN_slug>` composites, muxes and writes videos_id/NN_slug.mp4.
- narrate_net.py: a line `"#1.6"` = 1.6 s of silence (viewer does a test). `sfx_base.py` = all SFX helpers + `finish()`.
- body_buta.py: phone-size blind-spot test (camera locked; plus and ball 77% of the width apart = works at ~17 cm); eye cutaway with nerve fibres, cell carpet with a hole. body_perut.py: `Stomach` live mesh (`set(fill)`), food, bottles, clock, accordion.


New on Dec 24 (#21 kedip 24.8 s MESH, #22 nyamuk PART 5 "6 jarum" 24.6 s FLOW, #23 macet 25.2 s PRISM). Data rule: the 1-3 s drop is the biggest leak (#17 83% -> 40% with an abstract number; #19 hero mosquito 68%):
- FRAME 0 = a concrete visible object doing something (giant blinking eye, stylets in a vessel with blood flowing up, jammed cars with brake lights), never an abstract number or particles.
- RE-HOOK at ~2.3 s: the open-loop line gets a NEW event in the picture (book flies up and the eye stops blinking; the needle bends) exactly where viewers leave.
- `wt()` takes the FIRST match: words that repeat ("satu jarumnya ... Satu:", "hampir") need `wt(w, 1)`; numbers shown as digits ({dua puluh dua|22}) are NOT in WORDS. Print the word timings and check every T before rendering.
- part_cam.py `_V` now also takes "hero_cam" (calls `HERO_CAM(t)` from the body) for a chase camera behind a moving subject (body_macet.py).
- body_kedip.py: `eye()` (sclera, iris, lids as lathe domes on pivots, lashes) + `blink()`; body_jarum.py: skin cutaway with 6 colour-coded stylets, animated POLY-spline labrum (`set_lab`), particles riding the curve; body_macet.py: ring road with 22 cars, jam wave as a travelling density wave periodic in TOTAL (OM = 5pi/TOTAL, OW = 2pi/TOTAL, KJ <= OM/(OM+OW)).
- mux.sh now takes `mux.sh <video> <out> <TOTAL> <music.wav> <sfx.wav>`.
- Render ~10 frames/min when nothing else runs; any test render or TTS in parallel halves it. Synthesize the next video's narration while compositing, not while rendering.

New on Dec 23 (5 posts a day; #16 tinggi 23.4 s AURORA, #17 sel 24.3 s MESH, #18 tsunami 23.4 s FLOW). Length test result: 20-25 s wins (completion 19-26% vs 14-23%), so the SHORT ARM is the default:
- Narration: 6-8 short lines, ~40-45 words; synth, then `python3 ../lib/speed.py <proj> 1.07-1.10` (atempo + word timings) to land at 21-22.5 s; TOTAL = narration + ~1.7 s (follow card 1.25 s, claim back at TOTAL-0.45). render.sh NF = TOTAL x 30 (~700 frames, ~80 min).
- Assembly in parts: `part_gen.py` (lights, slab/tube/torus/hide/popscale helpers; set `TOTAL = TOTAL_N` with sed), `part_lib.py` (lathe, ico, along, smooth, face, heart), your `scene_X.py` (copy body_tinggi/body_sel/body_tsunami), `part_cam.py` (shot_cam + test/render; sed PROJ). `cat head.py part_gen.py part_lib.py scene_X.py part_cam.py > scene.py`.
- SHOTS start times come from the words: `W(i)` = start of word i (body_sel/body_tsunami) or `wt("word")`; plan one shot per line.
- Comp config in one file: `python3 ../lib/cfg.py <proj> cfgNN.py` sets TOTAL, CARDS, TAGS, CLAIM, FOLLOW_T, CREDIT, SHARE, STEPS, BADGE, gradient and drops the old frame-0 tag override (see cfg16.py).
- Music: `python3 ../lib/mus.py music_X.py music_Y.py BPM CH BASS ENERGY CUT a16 b16 pause0 pause1 gong1 gong2` re-keys a previous track.
- Hook rule: "kamu/tubuhmu" + one number, 2 lines <=14 chars, with a before/after contrast in the frame-0 picture (#16 morning vs evening dolls). Named share target per video.
- body_tsunami.py: deformable water cross-section (`slabmesh`, vertices updated per frame), travelling wave + jet, receding-water beach. Keep side zones BEHIND the camera (angles -60/-120, r 9.5) when the centre is wide, or they show through glass/water.


New on Dec 22 (#13 "Selmu Bisa Hidup di Tubuh Ibumu", 24.6 s, MESH; #14 "Nyamuk Mencium Napasmu" PART 3, 33.0 s, FLOW):
- Hook rule from data: number-shock + body claims hold 63-72% at 3 s; myth-bust held 41%. Use number-shock.
- `body_ibu.py` helpers: `lathe()` (peg dolls), `face()` (smiling eyes, cheeks), `heart()`, `ico()` shared mesh, `smooth()` Catmull-Rom path, `along(path, u)` cells on a path, `hemi()` brain, `text3d()`, exact pictogram (59 women, 37 lit).
- `body_napas.py`: `doll()` boy/hijab girl, `plume()` CO2 molecules with travelling hold gate, `KEYS` hero path (teleport only off-frame), faceted eyes, heat rings.
- Transparent curves inside a glass body vanish (EEVEE blend sorting): keep veins/cords opaque and thin, with cells riding on them.
- Frame-0 far+near composition: aim the camera at the mean angle so subject and background both fit (+-18 deg horizontal at 35 mm).
- Longer claims: CLAIM_SIZE 92 fits 16 characters.

New on Dec 21 (videos #11 "Telur Nyamuk Tahan 8 Bulan", 24.2 s, PRISM, and #12 "Warna Kembang Api dari Logam", 32.8 s, AURORA):
- `body_telur.py` / `body_warna.py`: full camera-move videos (13-14 SHOTS, no cuts). Copy one of them as body.py for a new video; both already end with shot_cam from body.py.
- "hero" camera target: hero_path(t) must return the subject's `obj.location` (parent at the origin), NOT `obj.matrix_world`, which is stale inside pose() (the camera aimed at last frame's position and missed the subject).
- `popscale()` un-hides all children: re-hide hidden parts afterwards (e.g. the mosquito's blood belly) or they pop in.
- `ico()` in body_warna.py: one shared icosphere mesh for hundreds of particles (firework bursts: `BURST_DEF` centre/colour/period/phase, periodic in TOTAL so the loop is seamless). Keep the launch shell at scale 0.03, not 1.0.
- `emis()` / `ecol()` animate a material's emission strength/colour per frame (pellets heating up; blue flame washing out to white).
- Sequel packaging: badge "FAKTA #NN  ×  TOPIK PART 2", caption line "Part 1 ada di profil", comment keyword "Komen 'PART 3'".
- Hook A/B: CLAIM number-shock (#11 "TELUR NYAMUK / TAHAN 8 BULAN") vs myth-bust (#12 "WARNANYA / DARI LOGAM"); compare their TikTok 3-s holds in the growth log.
- `card(..., cy=1470)` keeps the stat card below the 3D tags.
- `scripts/lib/sheet.py <folder> <out.png> <t...>` (now takes the test folder).
- Music: `music_jentik.py` (B minor, 98 BPM, marimba plucks), `music_pijar.py` (E major, 110 BPM, bells); SFX: `sfx_telur.py` (bubbles, mosquito whine), `sfx_warna.py` (distant bursts timed from BURST_DEF, flame fwumps, electron zaps).


PERSON, Dec 20 14:54 WIB: "Do not use cut to cut on transition, use motion camera control." body.py's `shot_cam` now joins the SHOTS with camera moves (`MOVE`, `ARC`, motion blur). Never add hard cuts again; the shot list below still describes the cut-based #10.

Now video #10 "Kenapa Jakarta Tenggelam?" (32.8 s, FLOW). Copy this folder, then
`sed -i 's#/home/claude/turun#/home/claude/<slug>#g' /home/claude/<slug>/*` (files from older videos keep their own paths: body_nyamuk.py, body_tbm_cutaway.py, music_dengung.py, sfx_nyamuk.py).

New on Dec 20 (growth strategy v2, built in):
- `comp_net.py`: BIG frame-0 claim (`CLAIM` lines, `CLAIM_SUB`, `CLAIM_SIZE = 104`, `CLAIM_Y`, shown 0-`CLAIM_T[1]`, fades back in at `CLAIM_BACK` = TOTAL-0.45 so the loop frame matches frame 0); captions are hidden under it. Series badge `badge(txt="FAKTA #NN  ×  TOPIK")`. Follow end card `FOLLOW = "Follow buat fakta besok"`, `FOLLOW_T` (1.5 s, before the loop). Frame-0 tag override in `frame()` when 3D anchors sit off-frame in the hook shot.
- `sfx_turun.py`: `impact()` + click at 0.0 s = the sound hit on frame 0.
- Script shape: claim (<=1.9 s) -> qualifier + open loop ("Dan penyebabnya bukan laut.") -> 3 numbered steps -> honest line -> callback that runs into the claim ("..., sampai" / "Jakarta turun 4 meter").
- `body.py`: cutaway ground (aquifer, clay that compacts with `sub_s(t)`, well, sea wall, glowing sea line, 1974 ghost line, ruler) + a sponge-press analogy zone. 14 hard-cut shots (~2.3 s each). State resets on a hard cut (2.1 s) so frame 0 can show the payoff.

Still from Dec 19: `SHOTS` hard cuts ("hero" target tracks `hero_path`), upper-third captions (CAP_Y/CAP_SIZE/CAP_WORDS), no headline, share CTA (SHARE, SHARE_T), CREDIT line, STEPS chip, CARDS with count-up. `music_surut.py` (F minor, 86 BPM, descending bass), `mux.sh` (set D), `render.sh` (NF = TOTAL x 30), `upload_entry.txt` (mini-article description).
