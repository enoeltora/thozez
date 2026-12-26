cd /home/claude/face
xvfb-run -a blender -b -P scene.py -- render 0 270 > log_a.txt 2>&1 &
xvfb-run -a blender -b -P scene.py -- render 270 520 > log_b.txt 2>&1 &
xvfb-run -a blender -b -P scene.py -- render 520 798 > log_c.txt 2>&1 &
wait
echo DONE > done.txt
