cd /home/claude/awake
xvfb-run -a blender -b -P scene.py -- render 0 280 > log_a.txt 2>&1 &
xvfb-run -a blender -b -P scene.py -- render 280 560 > log_b.txt 2>&1 &
xvfb-run -a blender -b -P scene.py -- render 560 840 > log_c.txt 2>&1 &
wait
echo DONE > done.txt
