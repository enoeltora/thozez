#!/bin/bash
source <(sed -n '/^finish()/,/^}/p' /home/claude/p8.sh)
while pgrep -f "scene.py -- render 0 666" > /dev/null; do sleep 5; done
finish /home/claude/eye comp.py how_an_eye_laser_follows_your_eye 666
echo DONE > /home/claude/p42_done.txt
mkdir -p /home/claude/old
mv /mnt/user-data/outputs/why_ai_needs_a_tower_of_memory_FINAL.mp4 /home/claude/old/
finish /home/claude/mem comp.py why_ai_needs_a_tower_of_memory 678
echo DONE > /home/claude/p43_done.txt
mv /mnt/user-data/outputs/how_a_memory_card_remembers_FINAL.mp4 /home/claude/old/
finish /home/claude/nand comp.py how_a_memory_card_remembers 684
echo DONE > /home/claude/p44_done.txt
