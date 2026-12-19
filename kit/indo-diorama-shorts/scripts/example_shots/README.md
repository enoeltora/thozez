# example_shots (Dec 19, 2026): the current template

Video #8 "Kenapa Nyamuk Lebih Suka Gigit Kamu?" (34.2 s, AURORA). Copy this folder, then
`sed -i 's#/home/claude/nyamuk#/home/claude/<slug>#g' /home/claude/<slug>/*`.

- `head.py` + `body.py` -> `cat head.py body.py > scene.py`. Camera = `SHOTS` (hard cuts every 2-4 s, "hero" target tracks `hero_path`).
- `body_tbm_cutaway.py`: video #9 (MRT TBM) scene, an X-ray cutaway machine example (glass shell, rotating cutter, segment rings, map + timeline zones).
- `comp_net.py`: upper-third captions (CAP_Y/CAP_SIZE/CAP_WORDS), no headline, always-on badge, share CTA (SHARE, SHARE_T), CREDIT line, STEPS chip, CARDS with count-up and scale comparisons.
- `music_dengung.py`, `sfx_nyamuk.py`, `mux.sh` (set D), `render.sh` (set NF = TOTAL x 30).
- `upload_entry.txt`: mini-article description (hook, paragraph, numbered "Cara kerjanya", "Faktanya sekarang", share CTA, A/B question, Sumber, Catatan, credits, AI note, hashtags).
