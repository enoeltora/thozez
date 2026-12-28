cd /home/claude/money
xvfb-run -a blender -b -P scene.py -- render 0 228 > log_a.txt 2>&1 &
xvfb-run -a blender -b -P scene.py -- render 228 456 > log_b.txt 2>&1 &
xvfb-run -a blender -b -P scene.py -- render 456 684 > log_c.txt 2>&1 &
wait
echo DONE > done.txt
