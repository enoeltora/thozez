#!/bin/bash
finish() {
  d=$1; comp=$2; slug=$3; NF=$4; out=/mnt/user-data/outputs/${slug}_FINAL.mp4
  [ -f "$out" ] && return 0
  cd $d
  if [ ! -f done.txt ] || [ $(ls frames 2>/dev/null | wc -l) -lt $NF ]; then rm -f done.txt; bash render.sh; fi
  q=$((NF/4)); b1=$q; b2=$((2*q)); b3=$((3*q))
  python3 $comp 0 $b1 c1.mp4 & python3 $comp $b1 $b2 c2.mp4 & wait
  python3 $comp $b2 $b3 c3.mp4 & python3 $comp $b3 $NF c4.mp4 & wait
  printf "file c1.mp4\nfile c2.mp4\nfile c3.mp4\nfile c4.mp4\n" > list.txt
  ffmpeg -y -loglevel error -f concat -safe 0 -i list.txt -c copy video_noaudio.mp4
  bash mux.sh video_noaudio.mp4 $out
}
finish /home/claude/chip comp_chip.py switches_more_than_people 957
echo DONE > /home/claude/p8_done.txt
