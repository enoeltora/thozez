# example_shots: the current template (updated Dec 20, 2026)

PERSON, Dec 20 14:54 WIB: "Do not use cut to cut on transition, use motion camera control." body.py's `shot_cam` now joins the SHOTS with camera moves (`MOVE`, `ARC`, motion blur). Never add hard cuts again; the shot list below still describes the cut-based #10.

Now video #10 "Kenapa Jakarta Tenggelam?" (32.8 s, FLOW). Copy this folder, then
`sed -i 's#/home/claude/turun#/home/claude/<slug>#g' /home/claude/<slug>/*` (files from older videos keep their own paths: body_nyamuk.py, body_tbm_cutaway.py, music_dengung.py, sfx_nyamuk.py).

New on Dec 20 (growth strategy v2, built in):
- `comp_net.py`: BIG frame-0 claim (`CLAIM` lines, `CLAIM_SUB`, `CLAIM_SIZE = 104`, `CLAIM_Y`, shown 0-`CLAIM_T[1]`, fades back in at `CLAIM_BACK` = TOTAL-0.45 so the loop frame matches frame 0); captions are hidden under it. Series badge `badge(txt="FAKTA #NN  ×  TOPIK")`. Follow end card `FOLLOW = "Follow buat fakta besok"`, `FOLLOW_T` (1.5 s, before the loop). Frame-0 tag override in `frame()` when 3D anchors sit off-frame in the hook shot.
- `sfx_turun.py`: `impact()` + click at 0.0 s = the sound hit on frame 0.
- Script shape: claim (<=1.9 s) -> qualifier + open loop ("Dan penyebabnya bukan laut.") -> 3 numbered steps -> honest line -> callback that runs into the claim ("..., sampai" / "Jakarta turun 4 meter").
- `body.py`: cutaway ground (aquifer, clay that compacts with `sub_s(t)`, well, sea wall, glowing sea line, 1974 ghost line, ruler) + a sponge-press analogy zone. 14 hard-cut shots (~2.3 s each). State resets on a hard cut (2.1 s) so frame 0 can show the payoff.

Still from Dec 19: `SHOTS` hard cuts ("hero" target tracks `hero_path`), upper-third captions (CAP_Y/CAP_SIZE/CAP_WORDS), no headline, share CTA (SHARE, SHARE_T), CREDIT line, STEPS chip, CARDS with count-up. `music_surut.py` (F minor, 86 BPM, descending bass), `mux.sh` (set D), `render.sh` (NF = TOTAL x 30), `upload_entry.txt` (mini-article description).
