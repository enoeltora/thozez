#!/bin/bash
source <(sed -n '/^finish()/,/^}/p' /home/claude/p8.sh)
finish /home/claude/key comp_brain.py lock_and_key 624
echo DONE > /home/claude/p23_done.txt
