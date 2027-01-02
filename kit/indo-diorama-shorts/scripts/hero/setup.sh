#!/bin/bash
# Cycles engine (Blender as a Python module, about 430 MB from PyPI, one minute). Usage: bash setup.sh ; then run scenes with /home/claude/bv/bin/python scene.py -- test 0 2.5
[ -x /home/claude/bv/bin/python ] || { P=$(command -v python3.13 || command -v python3); $P -m venv --system-site-packages /home/claude/bv && /home/claude/bv/bin/pip install -q bpy shapely opencv-python-headless scipy pillow; }
/home/claude/bv/bin/python -c "import bpy; print('bpy', bpy.app.version_string)"
