#!/bin/bash
source <(sed -n '/^finish()/,/^}/p' /home/claude/p8.sh)
while [ ! -f /home/claude/p23_done.txt ]; do sleep 5; done
finish /home/claude/moon comp_brain.py no_moon 666
echo DONE > /home/claude/p24_done.txt
