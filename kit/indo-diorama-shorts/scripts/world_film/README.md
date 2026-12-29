# world_film: the DEFAULT style (person, Dec 24-25, 2026). Example: #29 "Kamu diam? Salah." (44.4 s)

## HIGH TECH (person, Dec 29 18:34: "let's add more high tech"): topics AND look
TOPICS: from Dec 30, at least one of the day's three videos is high tech (chips, phones, sensors, satellites, lasers, robots, AI, internet cables), always through something the viewer owns or does today ("HP-mu", "mukamu", "peta di HP-mu"), and always with one physical mechanism to watch. Ready topics with checked sources: claude/growth-log.md, "High-tech topics".
LOOK: `tech.py` (exec look, motion, mech, real, tech). Working example `ex_chip/` (chip.py = circuit board with a processor, tdemo.py, cues.py, r.py).
- `board()`, `bus()` + `traces()` + `signal()`: copper traces with light pulses that really travel along them (`power(obj, [(t, 0-1)])` switches the current on; call `run(TOTAL)` once at the end so the clock moves). Red = the signal explained, ice white = everything else.
- `smd()`, `package()`: hundreds of small real components. A board needs 200+ to look real.
- `silicon()`: a bare chip with a true floor plan (memory, logic, buses); it wakes block by block.
- Glow only where energy or data really is, on a dark scene; most of the frame stays dark metal. No fake HUD, no random numbers, no floating windows. A thin scan line or a dot grid is fine when the machine really does that (face scan, lidar).
- Opening move that works: glide low over the board, the lid lifts, the camera dives into the chip, the blocks light up.
- Never show a real brand's logo or copy a real product's design; name companies only in words, when the fact needs it.

## REALISTIC, HIGH-PRODUCTION 3D: the default for every video (person, Dec 29 12:49-12:53: "make 3d modeling like high production, make it more realistic like from the reference", @anatomy.of.objects engine and car)
Tools: `real.py` (exec look, motion, mech, real). Working example: `ex_engine/` (engine.py = cutaway motorbike engine with exact slider-crank motion, edemo.py, cues.py, r.py). Measured on their frames: median brightness 5-13, almost 0% vivid colour. The METAL and the LIGHT carry the picture; colour is one accent. Ours is RED (cut faces, the explained part) plus a warm glow where energy really is (fire, heat, current).
1. MATERIALS `metals()`: steel, ground, forged, alu (sand cast), dark, chrome, black, red, copper, brass, ceramic, rubber, heat (tinted pipe). `real(name, hex, rough, kind)` makes new ones: lathe grooves, brushed, cast grain, polish, paint, rubber, with dirt in corners and worn bright edges. At least 5 different finishes in one hero object; neighbouring parts never share a finish.
2. LIGHT `darkroom()`: long strip lights in a painted panorama, dark blue room, faint red corner. No floor needed: the object floats. If something burns out, lower `power` (default .42), don't grey it. Point lights only for real sources (spark, lamp, screen).
3. MODELLING: build from the real thing, with real proportions. Every part has a chamfer, a groove, a bolt, a hole or a lip. Thin parts have thickness. Round things use 96+ segments and smooth profiles. Mechanisms move by exact geometry (see `pose()`), never by eye.
4. CUTAWAY: cut faces in the red `Rcut` material with fine machining marks, everything else bare metal.
5. MACRO: at least one shot fills the frame with the mechanism (60 mm or longer, f/4), so the surface detail is seen.
6. NON-MACHINES get the same treatment: skin with pores, fine hairs, oil sheen and warm translucency; eyes and insects wet and glassy; food with crumbs, oil, steam; buildings with dirt, seams, lit windows. Real photo references first; no toy or doll look except for simple crowds or diagrams.
   CAPTIONS over bright metal need a soft dark fade behind them (multiply the picture down to about .15 under the text, 260 px soft edge), or free space planned in the frame.
7. REALISM IS NOT THE HOOK. On that account most reels got 700-5,500 views (best 52.3K), while a clear "why does it...?" machine story got 6.5M. So: our question, series, voice and explanation stay in front; this look makes them believable.
Coloured `pal()` paint from the section below stays allowed for parts that must be told apart in an explanation; the surrounding machine uses real metals. The `check()` target "some cool" does not apply here.

THE SECTIONS "HIGH TECH", "REALISTIC", "SMOOTH", "COLOUR STANDARD", "HERO MACHINE" AND "TURN VIEWS INTO FOLLOWERS" ARE THE PERSON'S NEWEST WISHES (Dec 28-29). Where the task prompt gives older numbers, use these: 60% resolution, 8 samples (`fast()`), 19-24 s (longer only if the point would not land), near-black colour stage, follow line instead of the share line.

## SMOOTH MOTION + SMOOTH SOUND (person, Dec 29 02:03: "make sure the motions are smooth also with the sfx smooth"). Measured rules, for every video.
MOTION
- Camera: only `path_cam()` (now one continuous curve: it never slows to zero at a key, never shakes). 3-6 keys per video, at least .8 s apart except a whip (.45-.6 s). A hit gets at most `shake=[(t, .03)]`, a slow soft nudge.
- Objects: `minjerk(u)` for travel, `spring_to(t, hz, z)` for anything that snaps or drops, `assemble()` / `lift()` for parts. Never a plain linear or u**3 move that stops dead, never a sine faster than about 4 Hz (at 30 fps it flickers).
- Something always drifts slowly: no fully frozen picture, no two fast moves at once. Keep motion blur on.
- TEST before the full render: `blender -b scene.blend -P smooth_check.py -- <names of the main moving objects>`. PASS: camera amax < 15, camera jerk < 300, camera aim jerk < 4000, parts jerk < 1500 (before the fix: 72, 3,222, 53,159 and 16,006).
SOUND
- Sound follows the motion: a whoosh is longest and softest, with its peak where the object is FASTEST, and `land` (felt thud + quiet wooden note in key) when it settles. `from sound import sfx_assemble` makes both from the times that `assemble()` returns.
- Every effect fades in (8 ms or more) and out; nothing above about 5 kHz; `FX_DB = -5.0` in cues.py; no more than one effect every .3 s; the voice always leads.
- Clips without narration: `python3 sound.py cues.py none out.wav`. NEVER pass a silent wav as the voice: it was boosted into loud hiss (Dec 28-29 test clips). CHECK the final mix: energy above 3 kHz should be at least 10 dB under the whole mix.

## COLOUR STANDARD (person, Dec 29 00:00: "take a look the colors on the references, study it, improve it"). Overrides older colour and light notes.
Measured on their frames against ours. The reference machine hits: median brightness (L, 0-100) 3-16, darkest 5% at 0-2, highlights 61-81, strong colour on only 7-22% of the picture, warm against cool. Ours before: median 51-85, whites burnt at 92-99, almost one hue. That grey, pale look is why ours felt weaker.
- NEAR-BLACK, SLIGHTLY COLD ROOM; the object is the light. `stage()` now does this by default (warm key spot, cool blue fill, red rim right, ice rim left). White studio (`white=True`) only when the topic needs it, with real blacks and deep wine reds in it, never pale grey.
- PALETTE `pal(name)`: red (hero, always the key part), gold (its partner), ice (housing, glass, water, air), white and silver, steel and black (blue-tinted) for everything else. Red/black/white stay dominant; gold and ice are small accents that make red pop.
- EDGES CHANGE HUE, not only brightness: red -> orange, steel -> blue, gold -> pale yellow.
- CLEAN CLOSE-UP: `lift([...], t)` moves every part you are not explaining out of frame, so the mechanism floats on black.
- `grade.py`: run `grade(img)` on every frame in the compositor and `check(img)` on the test stills. PASS on dark scenes = L50 under 20, L5 under 4, L95 60-88, vivid 5-25, some warm AND some cool. Fix lights or materials until it passes; don't just darken in post.
- Title on dark: small white line + one big red or gold word at the top.
- Applies to animals and body topics too: the mosquito in near-black with ice rim light, red blood or belly, gold eyes; skin warm against a cold dark room.

## HERO MACHINE QUALITY: the modelling standard for EVERY video (person, Dec 28 23:50: "the 3d modeling quality, color, style, make sure you improve")
From the references of that night: @machinesnextdoor impact wrench (6.5M views, 19 s), foldable-phone hinge (2.2M, 24 s), @nucleus.dispatch truck built piece by piece (27 s), @4rchive.md helicopter. Tools: `mech.py` (exec look.py, motion.py, mech.py). Working example: `ex_cooker/` (cooker.py = model, demo.py = assembly, dark stage, click; r.py = stills and frames). Principles only, never their scenes, words or logos.
1. ONE REAL OBJECT, MODELLED WITH ITS INSIDES. At least 25 separate parts: shell with thickness, bolts, springs, seams, handles, coils. `cutturn()` makes a true cutaway with solid cut faces; `grains()` fills rice, coins, sand. Look up photos and diagrams first; the mechanism must be right. Animals and body parts get the same care: joints, layers, hair, wet highlights.
2. PAINT, NOT PLASTIC. `paint()` gives face + bright worn edge + cut colour; `edged()` puts the edge colour on every bevel. That thin light outline is what makes the reference look drawn and expensive. No flat single-colour primitives in a hero shot.
3. COLOUR = MEANING. Red, black, white, silver lead. One part, one colour, for the whole video (cooker: magnet RED, ferrite GOLD), and the caption word uses the same colour. Extra colours only on parts that need them.
4. TWO STAGES, ONE CAMERA. `stage(dark=[(t0, t1, .035)])`: dark studio with a pool of light for the whole object, then the room goes fully black while the machine stays lit, and the camera pushes into the mechanism. At the end pull back to the real object working.
5. ASSEMBLY OPENING. `assemble()`: parts fly in with motion blur and snap into place, one every .3-.45 s, each with a soft click. Great for the first 3 s of "Cara Kerja" videos. The first part must already be moving on frame 0.
6. SAY IT WITH SLOW MOTION. Normal speed -> slow motion of one cycle -> full speed again. A tiny true readout (hits per second, degrees) may show the speed.
7. SOUND FROM THE MACHINE. Every contact has its own soft mechanical sound locked to the frame (click, tick, spring); the rhythm of the machine carries the video under the voice.
8. TOP TITLE: small white line + one big coloured word (3-5 words in all), then short captions of 3-5 words. Tiny part labels with a thin line.
9. END = FRAME 0, so it loops. Aim for 19-26 s. One mechanism per video.
10. One small question the video leaves open brings comments ("how does it come back?"), and that answer is the next part.
TEST: 3 stills at 40% (whole object, close-up, the moment it acts). Compare them with ex_cooker. If the model looks simpler than the cooker, add parts before rendering.
SPEED: call `fast()` last (8 samples), render at 60% with two processes: about 4-5 frames a minute here, so a 20 s video takes about 2 h. Aim for 19-22 s, and set up 3 test stills before anything else.
FRAME 0 FLAW in ex_cooker/demo.py: its first frame is an almost empty dark room. In a real video open with the finished object already in action (rice cooker steaming, lever snapping), or with the biggest part 80% landed. Never an empty first frame.
CRASH "Illegal instruction" in EEVEE = stale shader cache from another CPU: move ~/.cache/mesa_shader_cache* away and run again.

## TURN VIEWS INTO FOLLOWERS (Dec 28 finding; applies to EVERY video from Dec 29)
29 posts gave about 61,000 views on the three platforms but only 16 followers. Not one TikTok or Instagram caption had asked for a follow, and the world films ended without a reason to come back. All 7 follows that TikTok credits to a video came from SERIES videos (nyamuk 5, mata 2). So:
1. SERIES FIRST. At least 2 of the day's 3 videos are a numbered part of a running series: "Nyamuk", "Matamu / Tubuhmu", "Cara Kerja" (machines). The third may be a free topic that could start a new series. A small, clean "PART N" label shows in the first 2 s.
2. THE LAST 2-3 SECONDS GIVE A REASON TO FOLLOW, spoken by jon and shown as a caption, after the point has landed and over a teaser image of the next part: "Part 8: kenapa ... Follow biar nggak ketinggalan." One short sentence, no begging, inside the 24-28 s.
3. KEEP THE PROMISE. Only announce a part that is written under "Next parts" in claude/growth-log.md, and make it within 2 days.
4. CAPTION ORDER: hook line, 2-3 arrow points, "Follow @thozez.id, besok: <next part>", one easy question, 3-5 hashtags. The follow line replaces the share line. YouTube text: "Subscribe, besok: <next part>".
5. OPEN LIKE #31 (78% still watching at 3 s): a character in trouble, already mid-action on frame 0, and a turn within 0.6 s.
Measure: followers gained per 1,000 views (now about 0.3). Log it every day; if it is not above 1 after 6 videos, change the ending.

## PREMIUM MOTION: the target look for EVERY video (person, Dec 28: "i want the quality and production is like in this reference", the video on the screen of DhRyjK1Ov8K)
Tools: `motion.py` (exec `look.py` first, then `motion.py`, with `LOOK_DIR` = this folder; font MontBold.ttf). Working example: `motion_demo.py` + `motion_demo_rend.py` (6 s, tested). Principles only: never copy its scenes, words or logos.
1. ONE SATURATED COLOUR WORLD PER SCENE, `world(c, edge)`: deep red, black, white/silver are ours; a warm or other colour only when the object needs it. `recolour()` during a whip changes the world. 3-5 worlds per video, each about 4-7 s.
2. THE FLOOR REACTS: glossy tiles (`Tiles`, `.hit()`) ripple when something lands. Make it wide (nx >= 110) so no edge shows. Every impact needs a cause.
3. ONE HUGE 3D WORD rises from the floor (`letters` + `rise`), 1 word or a number, at most once per world. Near-white letters, fully inside the frame (width_max about 5.0 at 9.5 m, 40 mm), never covered by the object when it rests.
4. WHIP CAMERA between worlds (`path_cam`: two keys about .4-.5 s apart, motion blur on), then a slow drift. No cuts. Keep the worlds about 46 m apart.
5. DRAW, THEN SOLID (`draw_solid`): the hero object appears as white wireframe, then fills with material. Best for "how does it work" topics; then use `focus()` from look.py for the parts.
6. STRIPED WINDOW LIGHT (`slats` + `sun`) in a warm or white world. Direct light, real shadows, bevels on everything.
7. SMALL CAPTIONS. The picture carries the scene; the caption stays small and clean in its safe zone.
8. SQUASH, OVERSHOOT, SETTLE on every object that moves. Nothing floats or stops dead.
The topic still comes first: frame 0 is the concrete object in action, and each world makes one point. Keep EEVEE at 67%. If time is short, use fewer worlds, not a plainer look.
KNOWN FLAW in the demo: the cooker panel (two lamps above a lever) looks like a face. Never place two dots above a bar; put lamps in a vertical row beside the lever.
CHECK 5 stills before the full render: word readable and uncovered, floor edge hidden, not overexposed, colours ours, no object that can be misread.
One post a day, so spend the effort on this one. Read this file, not the older example_shots notes.

LOOK: black / red #E01A2A / white worlds as the dominant project colours; silver, chrome and glass accents; other colours ONLY on objects that need them (Earth, Sun, water, sky). No laptop/monitor frame. Everything modelled, lit and animated in Blender. A chrome ball with a red band leads the camera from world to world: camera moves only, never cuts; last frame = first frame. Chunky silver/red 3D words and numbers stand in front of the hero object. All SFX soft (rounded attack, low-passed, light reverb).
STORY: the point must land. Pick one curiosity question ("how does X work", "what if X", "why does X"), show the surprising fact, then spend at least 40% of the time SHOWING the mechanism with a physical everyday demonstration, then say the answer in one plain sentence, then pay off the hook. Length follows the topic (about 25-50 s): write and voice the script first, and let the narration set the timeline.

FROM THE DEC 25 REFERENCE (216K likes, 77 s; details: rules 22-28 in claude/references.md)
- One physical model carries the whole story and keeps transforming (one machine, one surface, one fluid, one city), instead of a new prop per scene. Morph objects into the next idea; use zooming through scale as the transition.
- Show the key comparison in motion, side by side, before naming the answer.
- Less text: one short line on top plus tiny labels beside the objects. Thousands of fine particles for richness, one glowing focus. End where the story began.
- "Catatan" in the description lists what is simplified. Use the principles only: never copy its scenes or wording. Keep our black / red / white palette.

PARTICLE MORPH (Dec 25 reference, 32K likes and 4,647 shares in 1 day; rules 29-32 in claude/references.md)
- When the topic allows, let ONE particle cloud (10-50k points, instanced icospheres on a single mesh, positions blended between target shapes with a small swirl) flow from shape to shape: white/silver, red for the key group, on black. Fly the camera through it.
- Each dot stands for something real and the count is true ("1 titik = 1.000 orang"). No fake dashboards or decorative HUD text: the show must explain the answer.

REALISTIC 3D: look.py (Dec 28; person: "make it better", helicopter reference). USE IT for every machine/technology video and for metal, glass-frame or hardware props in any video. look_demo.py shows it.
- `exec(open(".../look.py").read()); M = init()` gives MAT: steel, polish, dark, black, rubber, white, red, brass, with brushing and uneven roughness. Parts with real edges: turn, disc, plate (outline + drilled holes), box, rounded, gear, tube, spring, bolt / bolts, bearing (returns outer, inner, balls to spin), rod (link with eye ends), dial (engraved base).
- focus({"gear": [obj]}, [("gear", t0, t1)], [root]): the part turns red and everything else fades to grey clay for that time (rule 34). Say its name in the voice at t0.
- studio() = softboxes for the metal + dark red-black backdrop; camera(lens, fstop, focus_obj) sets the render look and depth of field (f/4 wide, f/2-2.8 for close-ups; parent focus_obj to the part being explained).
- Detail beats size: bolts on every flange, washers, chamfers, a cable or pipe, small text plates. Nothing floating, no part cutting through another. Fill 60-75% of the frame with the machine.
- BEFORE RENDERING, look at the first frame as a stranger would: is the object recognisable in 1 second, and could the shape be mistaken for something rude or gross? Body parts need clear cues (a finger shows its nail and joint, or the whole hand). Fix it if in doubt (happened with #33).

MACHINE EXPLAINER (Dec 27 reference @4rchive.md; rules 33-38 in claude/references.md). Use for "how does this work" topics about machines and technology:
- One real machine modelled in detail (Sculta or Blender: bolts, bearings, rods, bevels) stays on screen; the camera orbits and dives into its parts.
- The part being explained turns RED while everything else fades to plain grey clay (animate a mix factor per material), then the metal returns.
- Cause -> effect in one shot, then pull back to what it does in real life. Tiny labels with a thin line; small readouts only if the numbers come from the animation. Say "skema, tidak sesuai skala" in the description.
- Try this style in the next 2-3 videos on a suitable topic, then compare the numbers with #29-#31.

FILES (copy to a work folder; replace /home/claude/diam in the paths)
- prep.py: land mask + Indonesia outline from Natural Earth 50m (geo/ne50.geojson). Only if a globe/map is needed.
- narrate.py -> p*.wav + durations; voice.py places the lines at fixed times (atempo <= 1.17; prints OVERLAP).
- film.py: materials (mat, silver, glass), text(), lathe/slab/cube/sphere, colour flood between worlds, stations ST[k] landing at times L[k] (flight FL = 0.8 s), ball path POS, cameras CAMS or keyed C4/key4, words() pop in/out, driven water slosh (shape keys X/Y), Earth (raised continents, clouds), Sun, bead galaxy, plane cabin. Everything is baked to keyframes, so any frame renders alone.
- rend.py: `xvfb-run -a blender -b film.blend -P rend.py -- t 45 <times>` = test stills; `-- r 67 <start> <step>` = render; existing frames are skipped (resumable). Two processes; about 5 frames/min in total = ~2.5 h per 25 s of new footage.
- sound.py + cues_example.py: ALL music, effects and mixing (replaces audio.py and mux.sh). See SOUND below.
- comp.py: top captions (y 118), project gradient in the dark areas, final mux with final.wav.
SOUND (person, Dec 26: "make the sound design smooth and professional"). `python3 sound.py cuesNN.py voice.wav final.wav`
- Write only a cue file (copy cues_example.py): T, BPM 80-100, KEY (36-45), MODE, PROG (4 calm chords), SECTIONS (energy 0-1 over time: low under the question and the key explanation, higher in the hook and payoff) and CUES. Change KEY, BPM and PROG for every video.
- Effects: whoosh (camera flights; time = the landing), impact (deep and soft), chime (the answer or a reveal), tick (small pop-ins), swell (into the big reveal), rumble, bubbles, crack, wav. They are tuned to the key and have rounded attacks. Do not add raw noise bursts, clicks, claps, risers or sharp hits.
- Less is more: one main sound per event, at most about one new sound per second, small ones at db -3 to -7, and leave quiet moments. Sync to the picture within 1 frame.
- The script does the rest: voice EQ, de-ess and gentle compression, slow look-ahead ducking, a dip in the music where speech lives, natural reverb, -14 LUFS, true peak about -1.8 dB. Check the printed line: voice_music_db 14-20, LUFS -14 +/- 0.3. Mux with `-c:v copy -c:a aac -b:a 256k`, no extra loudnorm.
Checks: 3D words max 4.3 units wide; captions and 3D words must not repeat each other; look at one sheet of ~16 stills before rendering.
EXAMPLE 30 (ex30_kretek/, "Kretekin jari", 33.8 s): X-ray hand with bones and pullable joint (hand.py + film.py hand()), capsule/fluid/gas bubble, syringe with vacuum bubbles, clock ring. comp.py has shad(): soft dark shadow so white captions stay readable over light objects (use it always). push.sh saves wip segments (it pads odd render widths; 67% = 723 px wide made ffmpeg fail before). 67% res, 11 samples, two processes: about 8 frames/min.
EXAMPLE 31 (ex31_nyamuk/, "Nyamuk Ingat Baumu", 32.0 s): base.py (materials, mesh helpers), camk.py, world.py are split out for reuse. New: detailed Aedes mosquito (build(), wingm(), mosquito()), open hands from hand.py (SDF smoothed before marching cubes, otherwise ridges), shaker + jar, glass Y-tube, X-ray insect head. scent.py = one 2,600-dot cloud, pos(t) blends between shapes; rend.py moves the dots per frame (keep the two far-away bounding-box vertices, or Blender culls the cloud). comp.py shad() now gives dark captions a light halo. Two worlds can share a spot (x 0 and -20) when hide() keeps them apart: camera flights stay short. 80% res, 11 samples, two processes: about 9 frames/min.
EXAMPLE 32 (ex32_lift/, "Tali Lift Putus", 34.4 s, first MACHINE EXPLAINER): uses base.py/camk.py/world.py from ex31 (set P and TOTAL). New helpers: prism() (bevelled extrusion of any outline), rope()/strands() (twisted steel rope, fraying ends, whip via 4 shape keys), merge() (many props into one mesh), free-fall doll with face (DL, ARM, LEG), lift car, governor wheel with fly weights and clamp, wedge brake on a rail, door + wedge. The car stays still and the shaft (SCR) scrolls: integrate vel(t) once, reset only while hidden. Keep labels below y 330 px or make that caption one line. 80% res: 16-18 s/frame per process with the passenger, about 8.5 frames/min in total.
EXAMPLE 33 (ex33_jari/, "Kenapa Jari Keriput?", 28.4 s): finger.py = giant detailed finger (nail, creases, fingerprint) with shape key "wr" for water wrinkles; film.py has a water tank with splash and bubbles, beakers, a layered fingertip cutaway (skin, fat, vessels that narrow, nerve with pulses; keys vaso/shr/skin) and two fingers picking up a marble. voice.py places lines from GAP only. Hard shadows + no GTAO: 67% res, two processes, about 6 frames/min.
EXAMPLE 34 (ex34_uang/, "Semua Dapat 1 Miliar", 27.6 s; uses base.py, camk.py, world.py from ex31_nyamuk with P changed): one round stage carries the whole story. New models: smiling doll (figure(mat)), money bundle, falling notes, star coin, egg, tiered stand, rising tray. New helpers: key()/S()/flush() write bulk f-curves (331 objects build in 4 s instead of minutes), multi() joins helper objects into one instanced mesh. voice.py shortens long comma pauses to 0.20 s (saved about 3 s). sheet.sh <times> = test stills in one sheet. 67% res, 11 samples, two processes with GTAO: about 7 frames/min.

EXAMPLE 35 (ex35_angin/, "Tanganmu Bantu Nyamuk Kabur", 28.4 s; uses base.py, camk.py, world.py, hand.py from ex31_nyamuk, P and TOTAL changed): AIR YOU CAN SEE. air.py = 3,600 dots carried by a real flow field (source sheet in front of a moving plate, sink sheet behind; holes = weaker), saved to air.npz; rend.py stretches each dot along its speed and colours it. New: skin material for the hand (creases, joints, pores, blood tint; attributes cav/lin_/pal), rimmat() = dark body with a coloured glowing edge (makes a black mosquito readable on black), dark-room mosquito (gold eyes, red belly), two lab swatters (solid / with holes, made as a 2D curve with inner rings), bite bump. Camera = camk() keys smoothed with a wrapped gaussian (sigma 4.5 frames): jerk 128 even with 22 m flights; give a flight 1.3 s. NOTE obj(name, mesh, None) leaves a mesh white: pass the material. 67% res, 11 samples, GTAO: about 5.6 frames/min.

EXAMPLE 36 (ex36_cooker/, "Kok Rice Cooker Tahu Matang?", 26.5 s, CARA KERJA PART 2; uses look.py, motion.py, mech.py and cooker.py copied into /home/claude/cook): film.py patches the kit cooker (real seesaw lever: switch pops UP on the click, smooth lid) and adds boiling water that follows the pot (shape key; keep the water wedge WIDER than the rice, keep=(-49, 229), or it hides behind the grains), bubbles on the cut face, steam planes, a glass thermometer, a ferrite that heats up, a phone with a touch grid and a fingertip (mkfinger.py + ex31 base.py as fbase.py + ex33 finger.py -> finger.blend). lab.json = projected points, comp.py pill labels follow the parts. Loop: lid, body and lever are reset while the camera is on the phone. Known flaw: water looks too narrow in the last .5 s of draining. 60% res, 8 samples, two processes: about 5 frames/min.

EXAMPLE 37 (ex37_mata/, "Bintik Melayang di Matamu?", 28.4 s, MATAMU PART 3; look.py, motion.py, mech.py copied into /home/claude/mata, finger as in ex36): a detailed EYE. Front view = full ball with lids (rotate UP/LO about x), lashes, amber iris with fibres, veins; during the blink it swaps to two halves, one flies off and G turns 90 degrees into a true section (lens, zonules, ciliary body, retina with vessels, optic nerve, muscles). Reusable: addmat() = additive glass/gel/light that needs no sorting; cone() = light rays through the pupil; shade.py = floating threads, a damped gel that lags behind the eye (pitch, LAG) and TRUE projected shadows, written per frame by r.py. Dark smudges on the closed lid are soft star shadows. smooth_check: camera amax 5, jerk 21. 60% res, 8 samples, two processes: about 6 frames/min.
