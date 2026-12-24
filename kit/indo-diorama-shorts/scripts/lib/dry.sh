#!/bin/bash
# dry.sh <slug> : runs pose(t) over the whole video without rendering (~10 s); always run before render.sh, a pose() error mid-video silently kills the renderers
cat > /home/claude/$1/dry.py <<P
import sys; s = open("/home/claude/$1/scene.py").read(); i = s.index('if MODE == "test"'); exec(compile(s[:i], "scene", "exec"))
for fi in range(0, int(TOTAL * 30), 3): pose(fi / 30)
print("DRY OK")
P
xvfb-run -a blender -b -P /home/claude/$1/dry.py -- dry 2>&1 | grep -E "DRY|Error|line"
