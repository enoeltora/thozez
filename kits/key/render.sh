cd /home/claude/key
xvfb-run -a blender -b -P scene.py -- render 0 208 > log_a.txt 2>&1 &
xvfb-run -a blender -b -P scene.py -- render 208 416 > log_b.txt 2>&1 &
xvfb-run -a blender -b -P scene.py -- render 416 624 > log_c.txt 2>&1 &
wait
echo DONE > done.txt
