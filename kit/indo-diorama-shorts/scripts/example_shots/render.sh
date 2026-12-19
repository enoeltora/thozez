cd /home/claude/nyamuk
NF=1026
xvfb-run -a blender -b -P scene.py -- render 0 $NF 3 > log_a.txt 2>&1 &
xvfb-run -a blender -b -P scene.py -- render 1 $NF 3 > log_b.txt 2>&1 &
xvfb-run -a blender -b -P scene.py -- render 2 $NF 3 > log_c.txt 2>&1 &
wait
echo DONE > done.txt
