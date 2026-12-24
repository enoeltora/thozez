#!/bin/bash
# usage: build.sh <slug> <TOTAL> : join head + parts + scene_<slug>.py + camera into scene.py and set the length
cd /home/claude/$1; sed -i -E "s/TOTAL = [0-9.]+; TEX/TOTAL = $2; TEX/" head.py; NF=$(python3 -c "print(round($2*30))")
cat head.py <(sed "s/TOTAL = TOTAL_N/TOTAL = $2/" part_gen.py) part_lib.py part_world.py scene_$1.py part_cam.py > scene.py
# MOVE is used by world() before the camera part defines it: fine, it is read at pose time
sed -i -E "s/^NF=.*/NF=$NF/" render.sh; rm -f done.txt; echo "scene.py ok NF=$NF"
