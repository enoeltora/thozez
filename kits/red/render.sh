cd /home/claude/red
xvfb-run -a blender -b -P scene.py -- render 0 330 > log_a.txt 2>&1 &
xvfb-run -a blender -b -P scene.py -- render 330 560 > log_b.txt 2>&1 &
xvfb-run -a blender -b -P scene.py -- render 560 786 > log_c.txt 2>&1 &
wait
echo DONE > done.txt
