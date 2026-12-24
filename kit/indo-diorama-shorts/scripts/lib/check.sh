#!/bin/bash
# check.sh <mp4> <out.png> t1 t2 t3 t4 : 4 stills of the final file side by side
f=$1; o=$2; shift 2; i=0; for t in "$@"; do ffmpeg -y -loglevel error -ss $t -i $f -frames:v 1 -vf scale=360:-1 /tmp/ck$i.png; i=$((i+1)); done
ffmpeg -y -loglevel error -i /tmp/ck0.png -i /tmp/ck1.png -i /tmp/ck2.png -i /tmp/ck3.png -filter_complex hstack=4 $o
