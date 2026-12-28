cd /home/claude/candle
xvfb-run -a blender -b -P scene.py -- render 0 248 > log_a.txt 2>&1 &
xvfb-run -a blender -b -P scene.py -- render 248 496 > log_b.txt 2>&1 &
xvfb-run -a blender -b -P scene.py -- render 496 744 > log_c.txt 2>&1 &
wait
echo DONE > done.txt
