#!/bin/bash
source <(sed -n '/^finish()/,/^}/p' /home/claude/p8.sh)
finish /home/claude/brain comp_brain.py brain_on_20_watts 786
echo DONE > /home/claude/p19_done.txt
