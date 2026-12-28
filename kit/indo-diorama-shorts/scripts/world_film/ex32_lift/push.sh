cd /home/claude/thozez; mkdir -p wip/S1/src; K=/home/claude/lift
for f in base world camk scent film rend comp sheet narrate voice sound cues32; do [ -f $K/$f.py ] && cp $K/$f.py wip/S1/src/; done; cp $K/push.sh $K/voice2.wav wip/S1/src/
python3 - <<'P'
import os,glob,subprocess
F="/home/claude/lift/frames/f_%04d.jpg"; segs=sorted(glob.glob("/home/claude/thozez/wip/S1/seg_*.mp4")); a=max([int(s[:-4].split("_")[-1])+1 for s in segs] or [0]); b=a
while os.path.exists(F%b): b+=1
b=max(a,b-2) if b<1032 else b   # the newest frames may still be half written
if b-a>=60 or (b>=1032 and b>a): subprocess.run(["ffmpeg","-y","-v","error","-framerate","30","-start_number",str(a),"-i",F,"-frames:v",str(b-a),"-vf","pad=ceil(iw/2)*2:ceil(ih/2)*2","-c:v","libx264","-crf","12","-preset","fast","-pix_fmt","yuv420p",f"/home/claude/thozez/wip/S1/seg_{a:04d}_{b-1:04d}.mp4"],check=True)
print("consecutive",b)
P
echo "2026-12-28 | 32 | $1 | $(TZ=Asia/Jakarta date +%H:%M)" | tee wip/status.txt | sed "s/| 32 |/| 32 | rem darurat lift |/;s/$/ WIB/" > wip/S1/status.txt
git add --sparse wip/S1 wip/status.txt; git commit -qm "wip 32: $1

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01WVWrrdiipjKKaYpZicz7jP"; git pull -q --rebase origin idn; git push -q origin idn 2>&1 | tail -1
