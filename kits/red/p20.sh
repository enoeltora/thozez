#!/bin/bash
source <(sed -n '/^finish()/,/^}/p' /home/claude/p8.sh)
finish /home/claude/red comp_brain.py brain_on_20_watts_red 786
echo DONE > /home/claude/p20_done.txt
