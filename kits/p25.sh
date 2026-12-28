#!/bin/bash
source <(sed -n '/^finish()/,/^}/p' /home/claude/p8.sh)
while [ ! -f /home/claude/p24_done.txt ]; do sleep 5; done
finish /home/claude/money comp_brain.py money_from_nothing 684
echo DONE > /home/claude/p25_done.txt
