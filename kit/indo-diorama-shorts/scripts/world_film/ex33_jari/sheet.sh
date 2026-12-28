cd /home/claude/jari; rm -f test/t_*; xvfb-run -a blender -b film.blend -P rend.py -- t ${PCT:-40} $@ 2>&1 | grep -E "FR|Error|error" | tail -30; python3 - <<'P'
import glob; from PIL import Image
f=sorted(glob.glob("test/t_*.jpg")); c=8 if len(f)>8 else len(f); im=Image.new("RGB",(c*250,444*((len(f)+c-1)//c)))
for i,p in enumerate(f): im.paste(Image.open(p).resize((250,444)),(i%c*250,i//c*444))
im.save("test/sheet.jpg",quality=88)
P
