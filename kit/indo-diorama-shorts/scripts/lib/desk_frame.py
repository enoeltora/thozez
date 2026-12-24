# Desk-monitor framing (person, Dec 24, 2026: refs @alphenex.ai / @damianodesu): the finished 1080x1920 video plays on a
# portrait monitor in a dark desk scene, slight handheld drift, screen glow spills on the desk, short white caption on top.
# usage: python3 desk_frame.py in.mp4 out.mp4 "CAPTION LINE" [plate_dir]
import re, sys, json, math, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
src, dst, cap = sys.argv[1], sys.argv[2], sys.argv[3]
cap = re.sub(r"[^\x00-\u024F\\n ]", "", cap).strip()   # Montserrat has no emoji: drop them
D = sys.argv[4] if len(sys.argv) > 4 else "/home/claude/desk"
W, H, FPS = 1080, 1920, 30
plate = cv2.cvtColor(np.array(Image.open(f"{D}/plate.png").convert("RGB")), cv2.COLOR_RGB2BGR)
C = np.float32(json.load(open(f"{D}/screen_corners.json")))          # BL, BR, TR, TL in pixels
dstq = np.float32([C[3], C[2], C[1], C[0]])                           # TL, TR, BR, BL
ctr = dstq.mean(0); dstq = ctr + (dstq - ctr) * 1.01                   # cover the plate's mask edge
mask = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(mask, dstq.astype(np.int32), 255)
mask = cv2.GaussianBlur(mask, (3, 3), 0).astype(np.float32)[..., None] / 255.0
# caption (white, bold, centred above the monitor) drawn once
font = ImageFont.truetype("/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf", 58); font.set_variation_by_name("ExtraBold")
capl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(capl)
y = int(min(C[2][1], C[3][1])) - 120
for i, line in enumerate(cap.split("\\n")):
    d.text((W // 2, y + i * 70), line, font=font, fill=(255, 255, 255, 255), anchor="mm", stroke_width=3, stroke_fill=(0, 0, 0, 160))
cap_rgba = np.array(capl); cap_a = cap_rgba[..., 3:4].astype(np.float32) / 255.0; cap_bgr = cv2.cvtColor(cap_rgba[..., :3], cv2.COLOR_RGB2BGR).astype(np.float32)
srcq = np.float32([[0, 0], [W, 0], [W, H], [0, H]]); Hm = cv2.getPerspectiveTransform(srcq, dstq)
glare = np.zeros((H, W), np.float32); cv2.fillConvexPoly(glare, np.int32([dstq[0] + (0, 0), dstq[0] + (220, 0), dstq[0] + (60, 700), dstq[0] + (0, 700)]), 1.0)
glare = cv2.GaussianBlur(glare, (0, 0), 40)[..., None] * 0.07 * mask
rd = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
wr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", src,
                       "-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "copy", dst], stdin=subprocess.PIPE)
pf = plate.astype(np.float32); n = 0
while True:
    buf = rd.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    scr = cv2.warpPerspective(fr, Hm, (W, H)).astype(np.float32) * 0.92
    # screen light spilling into the room: blurred, quarter size
    small = cv2.resize(scr, (W // 4, H // 4)); spill = cv2.resize(cv2.GaussianBlur(small, (0, 0), 30), (W, H)) * 0.55
    out = pf + spill * (1 - mask)
    out = out * (1 - mask) + scr * mask + 255 * glare
    out = out * (1 - cap_a) + cap_bgr * cap_a
    # handheld phone drift: tiny slow translate + rotate, slight overscan
    t = n / FPS; a = 0.25 * math.sin(t * 0.9) ; dx = 6 * math.sin(t * 0.7) + 3 * math.sin(t * 1.9); dy = 5 * math.cos(t * 0.6) + 2 * math.sin(t * 2.3)
    M2 = cv2.getRotationMatrix2D((W / 2, H / 2), a, 1.03); M2[0, 2] += dx; M2[1, 2] += dy
    out = cv2.warpAffine(np.clip(out, 0, 255).astype(np.uint8), M2, (W, H), borderMode=cv2.BORDER_REFLECT)
    wr.stdin.write(out.tobytes()); n += 1
wr.stdin.close(); wr.wait(); print("frames", n)
