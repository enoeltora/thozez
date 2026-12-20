cd /home/claude/chip
xvfb-run -a blender -b -P scene.py -- render 0 319 > log_a.txt 2>&1 &
xvfb-run -a blender -b -P scene.py -- render 319 638 > log_b.txt 2>&1 &
xvfb-run -a blender -b -P scene.py -- render 638 957 > log_c.txt 2>&1 &
wait
echo DONE > done.txt
