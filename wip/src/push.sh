cd /home/claude/thozez; mkdir -p wip/src; K=/home/claude/tepuk
for f in base world camk scent film rend comp sheet hand narrate voice sound cues31; do [ -f $K/$f.py ] && cp $K/$f.py wip/src/; done; cp $K/push.sh $K/voice2.wav $K/dur.json wip/src/
python3 - <<'P'
import os,glob,subprocess
F="/home/claude/tepuk/frames/f_%04d.jpg"; segs=sorted(glob.glob("/home/claude/thozez/wip/seg_*.mp4")); a=max([int(s[:-4].split("_")[-1])+1 for s in segs] or [0]); b=a
while os.path.exists(F%b): b+=1
b=max(a,b-2) if b<960 else b   # the newest frames may still be half written
if b-a>=60 or (b>=960 and b>a): subprocess.run(["ffmpeg","-y","-v","error","-framerate","30","-start_number",str(a),"-i",F,"-frames:v",str(b-a),"-vf","pad=ceil(iw/2)*2:ceil(ih/2)*2","-c:v","libx264","-crf","12","-preset","fast","-pix_fmt","yuv420p",f"/home/claude/thozez/wip/seg_{a:04d}_{b-1:04d}.mp4"],check=True)
print("consecutive",b)
P
echo "2026-12-27 | 31 | $1 | $(TZ=Asia/Jakarta date +%H:%M)" > wip/status.txt
git add --sparse wip; git commit -qm "wip 31: $1

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01WVWrraRnGQKuh28Ei86Ubv"; git pull -q --rebase origin idn; git push -q origin idn 2>&1 | tail -1
