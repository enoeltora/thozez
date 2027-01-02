# HERO LOOK: the standard for EVERY video from Jan 3, 2027
The person, Jan 2, 2027, with a picture of their main Instagram grid (@thozez): "I think I give the same reference, but it doesn't look like this." Our videos must look like they come from the same studio: one sculpted object, real light, clean dark space, one big italic serif word. This replaces the look, titles and renderer of world_film. Story, series, voice, sound, sources, smoothness and follower rules stay. The files here come from the person's own main-channel kit, adapted to Indonesian; never push to or change that branch, never post to those accounts.

## What was wrong before
CG skin, feet and faces that look plastic; crowded frames; red pills and centred red text; game-style renderer.

## Rules
1. ONE HERO OBJECT per video, big, centred or lower right, top left left empty for the title. It must look beautiful as a still: frame 0 is the cover in the grid.
2. NO CG HUMAN SKIN, FACES OR FEET. Body topics open on a sculpture of the body part: wooden artist's mannequin hand, glass or porcelain eye on a metal stand, white marble ear or head, anatomical model cut open in lacquer, glass and metal. Our numbers say body openings hold best, so keep the body part, change the material. Animals are specimens: a mosquito modelled like a watch, in chrome, black and red glass.
3. REAL LIGHT: Cycles, 8 samples with denoising, 720x1280, 24 fps (`setup(720,1280,8)`), then `tden` and `film` in hcomp.py. About 10 s a frame on two cores with ONE process, so 20-24 s is about 1.5 h. Never start two render processes or the voice at the same time as the render.
4. LIGHT SET: use the studio_env and area lights of ex_earbud/ear_model.py: near-black blue room, cool strips left and right, warm kicker, key from the upper left. A warm beige daylight set is allowed now and then (like the wooden hand in the main grid).
5. MATERIALS from wkit/kit5: gloss black lacquer, brushed steel, copper, gold, smoked silicone, glass, wood, ceramic. RED is the single accent: a ring, a magnet, the part being explained. At most one glow colour when something really glows.
6. SHAPES: `lathe(sm(profile))` for anything round (sm = no facets), `flat(shapely shape)` for plates and gears with polished edges, `curve`, `box`, `ring`. At least 8 separate parts inside the object. Close-ups of the real mechanism, exploded views along one diagonal.
7. TITLE on frame 0 until about 2.3 s, top left: 1-2 white lines (Inter) + ONE serif italic word, big. Examples: "Kenapa earphone / bisa bikin / sunyi?", "Kenapa matamu / jadi / merah?". No pills, no boxes, no red text, no badges, no stickers. The series and number go in the tiny top line: label="Cara Kerja 9".
8. CAPTIONS: after the title, one line at the lower third, 4 words at most, the key word in serif italic (`emph`). Part names as thin line callouts (`call`, needs anch/ files with screen positions; see `anchors` idea in the scene file).
9. ENDING: back to the cover view so it loops; "Follow, <next topic word>" small at the bottom, spoken by jon as before.
10. CAMERA: slow glides only, eased with E(); whole object -> inside -> macro -> whole.

## MOVING TEXT (person, Jan 2, 2027: "can we make the text like SaaS text, with motion animation, motion camera"). For EVERY video; replaces rule 8's small captions
Tool: `kinetic.py`, working example `ex_earbud/mk2.py` (run it inside the video folder) with sounds in kcues2.py.
- The whole narration is on screen as large moving phrases, 2-5 words each, in time with the voice: small white words rise one by one from a hidden line, then ONE key word in big serif italic sweeps in letter by letter. About one phrase every 1.5-2.5 s.
- The text has its own 3D plane: it enters tilted (alternate the side), settles softly, drifts with the real camera (`cam(t)` must follow the scene's camera), and lifts away with blur before the next phrase. Nothing bounces, spins or glows.
- TEXT NOT TOO BIG (person, Jan 2: "don't make the text too big"). Maximum sizes: small words 72 on the cover and 66 after it, the big serif word 176 (158 for 9 letters or more, and on the cover); no phrase wider than about 2/3 of the frame. The object is the star, the text supports it.
- TEXT NEVER COVERS THE OBJECT (person, Jan 2: "don't make the text like blocking the object, mask that into the background of the object"). All text is background: kinetic.py always cuts it out with the object's silhouette, so make the masks for EVERY video (`ear_scene.py -- mask <frames>`, under 1 s a frame) before the full render.
- Frame the camera for the text first: the object fills the lower two thirds (top edge near y 600 of 1920), the words live above it, and the big word may tuck slightly behind its edge for depth. Run `python3 mk2.py cov` on the masks BEFORE rendering: every phrase must say PASS (object hides under 12 % of it once settled). If not, move the camera or the phrase, never bring the text to the front.
- Frame 0 is still the cover: the title stands complete at t=0 (`cover=True`), then lifts away at about 2.3 s.
- Place phrases where the object leaves room, normally top left (x 64, y 330); never lower than y 1500; move the object, not the text, if they fight.
- Sounds: one quiet tick per small word, a soft short whoosh + chime under each big word.

## Files
setup.sh · kit5.py, wkit.py (modelling, materials, light) · kinetic.py (moving text) · film.py, tden.py (finish) · hcomp.py (`make(cfg)` builds the mp4, `still=[t]` a test picture) · sound.py · ex_earbud/ (model, scene with assembled -> exploded, voice).
The voice must be 48 kHz for sound.py (ffmpeg -ar 48000).
Order: voice first (word times from it) -> model -> 3 stills with the title -> compare them with the main grid: would this fit in it? If not, fix light and materials before rendering -> render -> make(cfg) -> sound.
