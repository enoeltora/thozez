cd /home/claude/moon
xvfb-run -a blender -b -P scene.py -- render 0 222 > log_a.txt 2>&1 &
xvfb-run -a blender -b -P scene.py -- render 222 444 > log_b.txt 2>&1 &
xvfb-run -a blender -b -P scene.py -- render 444 666 > log_c.txt 2>&1 &
wait
echo DONE > done.txt
