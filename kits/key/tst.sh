bash build.sh; xvfb-run -a blender -b -P scene.py -- test "$@" > log_t.txt 2>&1; grep -E "^T |Error|line|FACE|HITS|CUES" log_t.txt | tail -20; python3 cs.py "$@"
