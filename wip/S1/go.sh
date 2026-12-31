cd /home/claude/ngiung; for i in 0 1; do pgrep -f "r 60 $i 2" >/dev/null || nohup xvfb-run -a blender -b film.blend -P rend.py -- r 60 $i 2 > r$i.log 2>&1 & done
