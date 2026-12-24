#!/bin/bash
# usage: newproj.sh <slug> : make /home/claude/<slug> from example_shots with the paths fixed
K=/home/claude/thozez/kit/indo-diorama-shorts/scripts; P=/home/claude/$1; mkdir -p $P/test
cp $K/example_shots/{narrate_net.py,comp_net.py,render.sh,mux.sh,head.py,part_gen.py,part_lib.py,part_world.py,part_cam.py,sfx_base.py} $P/ 2>/dev/null
sed -i "s#/home/claude/turun#$P#g; s#/home/claude/PROJ#$P#g" $P/*.py $P/*.sh; echo "$P ready"
