cd /home/claude/brain
xvfb-run -a blender -b -P scene.py -- render 0 262 > log_a.txt 2>&1 &
xvfb-run -a blender -b -P scene.py -- render 262 524 > log_b.txt 2>&1 &
xvfb-run -a blender -b -P scene.py -- render 524 786 > log_c.txt 2>&1 &
wait
echo DONE > done.txt
