#!/bin/bash
# usage: finish.sh <slug> <NN_slug> : composite in 2 chunks, mux, copy to videos_id
cd /home/claude/$1; NF=$(grep ^NF= render.sh | cut -d= -f2); T=$(python3 -c "print($NF/30)"); H=$((NF/2))
python3 comp_net.py 0 $H p0.mp4 & python3 comp_net.py $H $NF p1.mp4 & wait
printf "file p0.mp4\nfile p1.mp4\n" > l.txt; ffmpeg -y -loglevel error -f concat -safe 0 -i l.txt -c copy v.mp4
bash mux.sh v.mp4 /home/claude/thozez/videos_id/$2.mp4 $T music.wav sfx.wav
ffmpeg -hide_banner -i /home/claude/thozez/videos_id/$2.mp4 -af ebur128 -f null - 2>&1 | grep -E "I:|Duration" | tail -2; ls -la /home/claude/thozez/videos_id/$2.mp4
