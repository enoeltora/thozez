import sys
from PIL import Image
ts = sys.argv[2:]; c = Image.new('RGB', (360 * len(ts), 640))
for k, t in enumerate(ts): c.paste(Image.open(f'/home/claude/net/test/t_{float(t):05.2f}.png').resize((360, 640)), (k * 360, 0))
c.save(sys.argv[1])
