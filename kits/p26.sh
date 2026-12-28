#!/bin/bash
source <(sed -n '/^finish()/,/^}/p' /home/claude/p8.sh)
finish /home/claude/candle comp.py where_wax_goes 744
echo DONE > /home/claude/p26_done.txt
