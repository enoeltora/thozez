# Look and craft rules (inherited from the Q-30 production notes)

## Diorama look
- SOLID miniature dioramas: detailed shaded models (graphite/steel metal, red paint, gold, wood, cardboard, glass, concrete), tiny white people (~0.22 m) for scale, dark warm floor, soft sun + 3 area lights with real shadows and AO (EEVEE, Filmic, Medium High Contrast), a red rim on every slab, glowing red accents.
- Black/white/red base plus a few muted topic colours (internet video: signal cyan, sea teal, warung wood, sand).
- Zones sit on matte slabs (ZSLAB roughness ~0.7, not metallic). Glowing rings = thin tori, never flat cylinders. Glow materials that switch on later need a DARK base colour.
- Use plane() for every textured face; avoid rotating planes with text (mirrored backs). Bright screens: moderate emission (≤2).
- Variable names: never reuse `A` (the CLI args list) or other globals from head.py inside body.py loops.
- Surface objects on a slab must sit above z = 0.12 (slab top); scaling a curve object also scales its z coordinates.

## Camera
- No hard cuts ever (person, Dec 15 and again Dec 20): the camera moves continuously; hero shots are joined by camera moves (see SKILL.md / example_shots shot_cam). Vertical frame is narrow: at ~5 m and 32 mm it is ~3 m wide, so keep each zone's key objects within ±1.3 m of its centre (local +x = frame right when the camera looks inward).
- Monotone Hermite tangents (herm() in body.py). Centre keys get target angle = camera angle.
- Each station: one wide key (~32 mm, f/2.4) and one close macro key (~40-50 mm, f/1.5-1.8) with longer holds.

## Retention
- Hook visible on frame 1: headline already on screen, objects already moving, no fade-in.
- A visual surprise around 40-55% (internet video: the sea-floor cutaway with glowing fibre-optic cable).
- LOOP ending: camera and all visible moving objects end exactly as they start; no fade to black.
- One comment-bait question in the pinned comment.

## Text
- Top: badge (y ~196), headline (y ~345, 1-2 lines, key word red), dark scrim on the top 620 px.
- Cards at y ~1320 with count-up value, optional red delta pill, grey source footnote.
- Captions at y ~1600, chunks of up to 4 words, numbers as digits.
- Tags pinned to 3D anchors (Blender writes per-frame anchor pixel positions to anch/).

## Thumbnails
- Vertical 1080x1920: top ~45% dark for text, hero below the sub-line. Landscape 1280x720: hero on the right.
- Background = a dedicated 24-sample still from the video's own scene (thumb_render.py; "low" for 1/3-size tests).
- Overlay with thumb.py: kicker pill, line1, line2 in the red selection box, big red number, grey sub-line.

## Facts
- Primary sources only; derived numbers explained (e.g. "≈197 juta/hari = 18,09 miliar ÷ 92 hari"). Say "hampir/sekitar" when the source figure is lower (AWS outage ≈14.5 h → "hampir 15 jam").
