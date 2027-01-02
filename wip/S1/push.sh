cd /home/claude/idn; D=wip/S1; K=/home/claude/v50; mkdir -p $D; cp $K/{eye_model,eye_scene,mk50,nar,cues50}.py $K/{script,words,seg}.json $K/nar.wav $K/push.sh $D/ 2>/dev/null
python3 - <<'P'
import os,glob,subprocess
F="/home/claude/v50/frames/f_%05d.png"; N=670; D="/home/claude/idn/wip/S1/"; a=max([int(s[:-4].split("_")[-1])+1 for s in glob.glob(D+"seg_*.mp4")] or [0]); b=a
while os.path.exists(F%b): b+=1
if b<N: b=max(a,b-2)
if b-a>=60 or (b>=N and b>a): subprocess.run(["ffmpeg","-y","-v","error","-framerate","24","-start_number",str(a),"-i",F,"-frames:v",str(b-a),"-c:v","libx264","-crf","12","-preset","fast","-pix_fmt","yuv420p",f"{D}seg_{a:04d}_{b-1:04d}.mp4"],check=True)
print("consecutive",b)
P
echo "2027-01-03 | 50 | kenapa matamu merah di foto (matamu part 6) | $1 | $(TZ=Asia/Jakarta date +%H:%M) WIB" > $D/status.txt
git add --sparse wip; git commit -qm "wip S1 50: $1

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01WVWrrcVgDiSvtD4ezDtM69"; git pull -q --rebase origin idn; git push -q origin idn 2>&1 | tail -1; git status -sb | head -1
