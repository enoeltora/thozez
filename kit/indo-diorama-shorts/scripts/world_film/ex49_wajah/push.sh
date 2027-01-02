cd /home/claude/idn; D=wip/S3; K=/home/claude/face; cp $K/{headm,dyn,film,r,comp,narrate,voice}.py $K/{push,sheet}.sh $K/voice2.wav $K/dots.npz $K/cues49.py $D/ 2>/dev/null
python3 - <<'P'
import os,glob,subprocess
F="/home/claude/face/frames/f_%04d.jpg"; N=837; D="/home/claude/idn/wip/S3/"; a=max([int(s[:-4].split("_")[-1])+1 for s in glob.glob(D+"seg_*.mp4")] or [0]); b=a
while os.path.exists(F%b): b+=1
if b<N: b=max(a,b-2)
if b-a>=60 or (b>=N and b>a): subprocess.run(["ffmpeg","-y","-v","error","-framerate","30","-start_number",str(a),"-i",F,"-frames:v",str(b-a),"-vf","pad=ceil(iw/2)*2:ceil(ih/2)*2","-c:v","libx264","-crf","12","-preset","fast","-pix_fmt","yuv420p",f"{D}seg_{a:04d}_{b-1:04d}.mp4"],check=True)
print("consecutive",b)
P
echo "2027-01-02 | 49 | HP kenal wajahmu (cara kerja part 8) | $1 | $(TZ=Asia/Jakarta date +%H:%M) WIB" > $D/status.txt
git add --sparse wip; git commit -qm "wip S3 49: $1

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01WVWrrcyLNYHdCmrRD9s9c1"; git pull -q --rebase origin idn 2>&1 | grep -v remote; git push -q origin HEAD:idn 2>&1 | tail -1; git status -sb | head -1
