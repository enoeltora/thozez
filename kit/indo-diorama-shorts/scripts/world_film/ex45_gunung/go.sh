cd /home/claude/gunung; for i in 0 1; do pgrep -f "P r.py -- r 60 $i 2" >/dev/null || nohup xvfb-run -a blender -b film.blend -P r.py -- r 60 $i 2 > r$i.log 2>&1 & done; sleep 1
