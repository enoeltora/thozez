cd /home/claude/idn; D=wip/S3; K=/home/claude/chip; mkdir -p $D; cp $K/{dyn,film,engine_src,r,comp,narrate,voice,cues40,push}.* $K/sheet.sh $K/voice2.wav $K/lab.json $D/ 2>/dev/null; rm -f $D/finger.blend* $D/film.blend*
python3 - <<'P'
import os,glob,subprocess
F="/home/claude/chip/frames/f_%04d.jpg"; N=825; D="/home/claude/idn/wip/S3/"; a=max([int(s[:-4].split("_")[-1])+1 for s in glob.glob(D+"seg_*.mp4")] or [0]); b=a
while os.path.exists(F%b): b+=1
if b<N: b=max(a,b-2)
if b-a>=60 or (b>=N and b>a): subprocess.run(["ffmpeg","-y","-v","error","-framerate","30","-start_number",str(a),"-i",F,"-frames:v",str(b-a),"-vf","pad=ceil(iw/2)*2:ceil(ih/2)*2","-c:v","libx264","-crf","12","-preset","fast","-pix_fmt","yuv420p",f"{D}seg_{a:04d}_{b-1:04d}.mp4"],check=True)
print("consecutive",b)
P
echo "2026-12-30 | 40 | chip HP dibuat pakai ledakan (cara kerja part 4) | $1 | $(TZ=Asia/Jakarta date +%H:%M) WIB" > $D/status.txt
git add --sparse wip; git commit -qm "wip S3 40: $1

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01WVWrra38Vxf9GEF3pwdLmV"; git pull -q --rebase origin idn; git push -q origin HEAD:idn 2>&1 | tail -1; git status -sb | head -1
