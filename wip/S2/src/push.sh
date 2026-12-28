cd /home/claude/idn; W=wip/S2; mkdir -p $W/src; K=/home/claude/jari
cp $K/{base,world,camk,finger,film,rend,comp,narrate,voice,sound}.py $K/push.sh $K/sheet.sh $K/dur.json $K/voice2.wav $W/src/; [ -f $K/cues33.py ] && cp $K/cues33.py $W/src/
python3 - <<'P'
import os,glob,subprocess
F="/home/claude/jari/frames/f_%04d.jpg"; segs=sorted(glob.glob("/home/claude/idn/wip/S2/seg_*.mp4")); a=max([int(s[:-4].split("_")[-1])+1 for s in segs] or [0]); b=a
while os.path.exists(F%b): b+=1
b=max(a,b-2) if b<852 else b
if b-a>=60 or (b>=852 and b>a): subprocess.run(["ffmpeg","-y","-v","error","-framerate","30","-start_number",str(a),"-i",F,"-frames:v",str(b-a),"-vf","pad=ceil(iw/2)*2:ceil(ih/2)*2","-c:v","libx264","-crf","12","-preset","fast","-pix_fmt","yuv420p",f"/home/claude/idn/wip/S2/seg_{a:04d}_{b-1:04d}.mp4"],check=True)
print("consecutive",b)
P
echo "2026-12-28 | 33 | jari keriput di air | $1 | $(TZ=Asia/Jakarta date +%H:%M) WIB" > $W/status.txt
git add --sparse wip/S2; git -c user.name=thozez -c user.email=noreply@anthropic.com commit -qm "wip S2 33: $1

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01WVWrradVicDw9GGB4UH4HP"; git pull -q --rebase origin idn; git push -q origin idn 2>&1 | tail -1; for f in wip/status.txt wip/S*/status.txt; do cat $f; done
