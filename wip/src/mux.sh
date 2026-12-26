cd /home/claude/kretek; python3 voice.py >/dev/null; python3 audio.py
ffmpeg -y -v error -i voice2.wav -i mix2.wav -filter_complex "[0:a]highpass=f=70,acompressor=threshold=-20dB:ratio=3:attack=6:release=120:makeup=2.5,aformat=channel_layouts=stereo,asplit[v][k];[1:a]volume=.45[m];[m][k]sidechaincompress=threshold=.05:ratio=5:attack=20:release=260[d];[v][d]amix=inputs=2:normalize=0,alimiter=limit=.95" pre.wav
ffmpeg -i pre.wav -af loudnorm=I=-14:TP=-1.2:LRA=9:print_format=json -f null - 2>&1 | tail -12 > ln.txt
A=$(python3 -c "
import re;s=open('ln.txt').read();g=lambda k:re.search(k+r'\" : \"([-\d.]+)',s)[1]
print(f\"loudnorm=I=-14:TP=-1.2:LRA=9:measured_I={g('input_i')}:measured_TP={g('input_tp')}:measured_LRA={g('input_lra')}:measured_thresh={g('input_thresh')}:offset={g('target_offset')}:linear=true\")")
ffmpeg -y -v error -i pre.wav -af "$A" -ar 48000 final.wav; ffmpeg -i final.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2
