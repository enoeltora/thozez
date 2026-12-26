# push.sh <step>  : copies sources + new full segment, pushes
cd /home/claude/idn; mkdir -p wip/src; K=/home/claude/kretek; cp $K/*.py $K/*.sh wip/src/; cp $K/voice2.wav $K/dur.json wip/src/ 2>/dev/null
python3 - <<'P'
import os,glob,subprocess
F="/home/claude/kretek/frames/f_%04d.jpg"; segs=sorted(glob.glob("/home/claude/idn/wip/seg_*.mp4")); a=max([int(s[:-4].split("_")[-1])+1 for s in segs] or [0]); b=a
while os.path.exists(F%b): b+=1
if b-a>=60 or (b>=1014 and b>a): subprocess.run(["ffmpeg","-y","-v","error","-framerate","30","-start_number",str(a),"-i",F,"-frames:v",str(b-a),"-vf","pad=ceil(iw/2)*2:ceil(ih/2)*2","-c:v","libx264","-crf","12","-preset","fast","-pix_fmt","yuv420p",f"/home/claude/idn/wip/seg_{a:04d}_{b-1:04d}.mp4"],check=True)
print("consecutive",b)
P
echo "2026-12-26 | 30 | $1 | $(TZ=Asia/Jakarta date +%H:%M)" > wip/status.txt
git add --sparse wip; git commit -qm "wip 30: $1"; git pull -q --rebase origin idn; git push -q origin idn 2>&1 | tail -1
