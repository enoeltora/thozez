import sys
sys.path.insert(0, "/home/claude/brain"); T = [float(x) for x in sys.argv[1:]]; sys.argv = ["x"]
import comp_brain as C
from PIL import Image
n = min(6, len(T)); s = Image.new("RGB", (270 * n, 480 * (-(-len(T) // n))))
for i, t in enumerate(T):
    fi = int(round(t * 30)); C._cache.clear(); C._cache[fi] = Image.open(f"test/t_{t:05.2f}.png").convert("RGB"); s.paste(C.frame(fi).resize((270, 480)), (i % n * 270, i // n * 480))
s.save("test/sheet.png")
