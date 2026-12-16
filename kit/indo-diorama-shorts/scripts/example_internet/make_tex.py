# Invented PIL textures for the "internet mati" diorama (no real brands or logos).
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import random, math
T = "/home/claude/net/tex/"
MV = "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
def F(s, w="Bold"):
    f = ImageFont.truetype(MV, s)
    try: f.set_variation_by_name(w)
    except Exception: pass
    return f
random.seed(7)

def phone_map(grey=False):
    W, H = 540, 1020; im = Image.new("RGB", (W, H), (22, 24, 28) if not grey else (40, 40, 42)); d = ImageDraw.Draw(im)
    rc = (70, 72, 78) if not grey else (62, 62, 64); bk = (32, 35, 40) if not grey else (48, 48, 50)
    for k in range(40):
        x0 = random.randint(-40, W); y0 = random.randint(60, H); d.rectangle([x0, y0, x0 + random.randint(40, 140), y0 + random.randint(30, 110)], fill=bk)
    for x in range(30, W, 120): d.line([x, 60, x + 40, H], fill=rc, width=10)
    for y in range(120, H, 150): d.line([0, y, W, y + 30], fill=rc, width=10)
    d.line([0, 700, W, 380], fill=rc, width=18)
    if not grey:
        pts = [(90, 900), (130, 760), (250, 730), (290, 560), (420, 520), (450, 300)]
        d.line(pts, fill=(60, 200, 235), width=14, joint="curve")
        for p in (pts[0], pts[-1]): d.ellipse([p[0] - 18, p[1] - 18, p[0] + 18, p[1] + 18], fill=(238, 40, 54))
    else:
        d.rectangle([0, 0, W, H], outline=None)
        ov = Image.new("RGB", (W, H), (30, 30, 32)); im = Image.blend(im, ov, 0.45); d = ImageDraw.Draw(im)
        d.rounded_rectangle([60, 440, W - 60, 600], 24, fill=(24, 24, 26))
        d.text((W // 2, 495), "TIDAK ADA", font=F(44), fill=(238, 40, 54), anchor="mm")
        d.text((W // 2, 550), "KONEKSI", font=F(44), fill=(238, 40, 54), anchor="mm")
    d.rectangle([0, 0, W, 60], fill=(12, 12, 14)); d.text((28, 30), "09:41", font=F(26, "SemiBold"), fill=(220, 220, 220), anchor="lm")
    d.rounded_rectangle([20, 80, W - 20, 150], 30, fill=(14, 14, 16)); d.text((60, 115), "Cari tujuan…", font=F(28, "Medium"), fill=(150, 150, 156), anchor="lm")
    return im
phone_map().save(T + "map_on.png"); phone_map(True).save(T + "map_off.png")

# QR stand face (generic invented pattern, "SCAN" header)
def qr():
    W, H = 400, 560; im = Image.new("RGB", (W, H), (240, 240, 236)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 90], fill=(200, 30, 40)); d.text((W // 2, 47), "SCAN · BAYAR", font=F(40), fill=(255, 255, 255), anchor="mm")
    N = 25; s = 12; x0, y0 = (W - N * s) // 2, 130
    for i in range(N):
        for j in range(N):
            if random.random() < 0.47: d.rectangle([x0 + i * s, y0 + j * s, x0 + i * s + s - 1, y0 + j * s + s - 1], fill=(15, 15, 18))
    for fx, fy in ((0, 0), (N - 7, 0), (0, N - 7)):
        X, Y = x0 + fx * s, y0 + fy * s
        d.rectangle([X, Y, X + 7 * s - 1, Y + 7 * s - 1], fill=(15, 15, 18)); d.rectangle([X + s, Y + s, X + 6 * s - 1, Y + 6 * s - 1], fill=(240, 240, 236))
        d.rectangle([X + 2 * s, Y + 2 * s, X + 5 * s - 1, Y + 5 * s - 1], fill=(15, 15, 18))
    d.text((W // 2, 500), "WARUNG BU SRI", font=F(30), fill=(30, 30, 34), anchor="mm")
    return im
qr().save(T + "qr.png")

# customer phone: pay screen (on) / failed
def pay(ok=True):
    W, H = 300, 560; im = Image.new("RGB", (W, H), (16, 17, 20)); d = ImageDraw.Draw(im)
    d.text((W // 2, 90), "Rp 15.000", font=F(44), fill=(245, 245, 245), anchor="mm")
    if ok:
        d.ellipse([90, 200, 210, 320], outline=(60, 200, 235), width=10); d.text((W // 2, 380), "Membayar…", font=F(30, "SemiBold"), fill=(150, 150, 156), anchor="mm")
    else:
        d.ellipse([90, 200, 210, 320], fill=(238, 40, 54)); d.line([120, 230, 180, 290], fill=(255, 255, 255), width=12); d.line([180, 230, 120, 290], fill=(255, 255, 255), width=12)
        d.text((W // 2, 380), "Gagal", font=F(36), fill=(238, 40, 54), anchor="mm")
    return im
pay(True).save(T + "pay_on.png"); pay(False).save(T + "pay_off.png")

# chat app screen (invented, grey bubbles); "sent" vs "stuck" versions
def chat(stuck=False):
    W, H = 540, 1020; im = Image.new("RGB", (W, H), (18, 19, 22)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 120], fill=(28, 29, 33)); d.ellipse([28, 30, 88, 90], fill=(120, 120, 126)); d.text((108, 60), "Ibu", font=F(36), fill=(240, 240, 240), anchor="lm")
    msgs = [(False, "Nak, sudah sampai?"), (True, "Belum bu, macet"), (False, "Hati-hati ya"), (True, "Iya bu 🙏".replace("🙏", "")), (True, "Nanti aku kabari"), (True, "Sinyal hilang…")]
    y = 170
    for k, (me, txt) in enumerate(msgs):
        f = F(30, "SemiBold"); tw = f.getlength(txt); bw = int(tw + 50); x0 = W - bw - 24 if me else 24
        col = (70, 72, 78) if me else (44, 46, 52)
        d.rounded_rectangle([x0, y, x0 + bw, y + 70], 26, fill=col); d.text((x0 + 25, y + 35), txt, font=f, fill=(235, 235, 235), anchor="lm")
        if me:
            st = stuck and k >= 3
            d.text((x0 + bw - 14, y + 84), "!" if st else "✓✓".replace("✓", "v"), font=F(24), fill=(238, 40, 54) if st else (60, 200, 235), anchor="rm")
        y += 120
    d.rounded_rectangle([20, H - 100, W - 20, H - 30], 34, fill=(34, 35, 40)); d.text((60, H - 65), "Ketik pesan", font=F(28, "Medium"), fill=(130, 130, 136), anchor="lm")
    return im
chat(False).save(T + "chat_on.png"); chat(True).save(T + "chat_off.png")

# keypad phone screen (SMS)
def sms(got=False):
    W, H = 240, 200; im = Image.new("RGB", (W, H), (120, 150, 110) if got else (70, 88, 66)); d = ImageDraw.Draw(im)
    if got:
        d.rectangle([60, 50, 180, 130], outline=(20, 30, 20), width=6); d.line([60, 50, 120, 100, 180, 50], fill=(20, 30, 20), width=6)
        d.text((W // 2, 165), "1 SMS baru", font=F(26), fill=(20, 30, 20), anchor="mm")
    else:
        d.text((W // 2, 100), "12:05", font=F(48), fill=(25, 35, 25), anchor="mm")
    return im
sms(False).save(T + "sms_off.png"); sms(True).save(T + "sms_on.png")

# server rack front: LED dots (cyan ok / red fail)
def rack(col):
    W, H = 128, 512; im = Image.new("RGB", (W, H), (8, 8, 10)); d = ImageDraw.Draw(im)
    for r in range(16):
        y = 12 + r * 31; d.rectangle([6, y, W - 6, y + 24], fill=(20, 20, 23))
        for k in range(5):
            on = random.random() < 0.75; c = col if on else (30, 30, 34); d.ellipse([12 + k * 12, y + 8, 18 + k * 12, y + 14], fill=c)
        d.rectangle([80, y + 8, W - 14, y + 14], fill=(40, 40, 44))
    return im
random.seed(3); rack((60, 210, 240)).save(T + "rack_ok.png"); random.seed(3); rack((255, 50, 60)).save(T + "rack_bad.png")

# app tile screens (invented icon glyphs)
GL = ["bag", "car", "play", "chat", "bank", "food"]
def app(k, bad=False):
    W = 256; im = Image.new("RGB", (W, W), (20, 21, 24)); d = ImageDraw.Draw(im)
    if bad:
        d.rounded_rectangle([40, 40, 216, 216], 40, fill=(70, 10, 14)); d.text((W // 2, W // 2 + 4), "!", font=F(130), fill=(255, 60, 70), anchor="mm"); return im
    c = (60, 200, 235); d.rounded_rectangle([40, 40, 216, 216], 40, fill=(34, 36, 42))
    g = GL[k]
    if g == "bag": d.rectangle([88, 110, 168, 180], outline=c, width=10); d.arc([100, 70, 156, 130], 180, 360, fill=c, width=10)
    if g == "car": d.rounded_rectangle([70, 110, 186, 160], 16, outline=c, width=10); d.ellipse([84, 150, 112, 178], fill=c); d.ellipse([144, 150, 172, 178], fill=c)
    if g == "play": d.polygon([(104, 84), (104, 172), (176, 128)], fill=c)
    if g == "chat": d.rounded_rectangle([74, 84, 182, 156], 24, outline=c, width=10); d.polygon([(100, 150), (96, 182), (126, 154)], fill=c)
    if g == "bank": d.polygon([(70, 110), (128, 74), (186, 110)], fill=c); [d.rectangle([84 + i * 30, 118, 96 + i * 30, 170], fill=c) for i in range(4)]; d.rectangle([72, 174, 184, 186], fill=c)
    if g == "food": d.ellipse([78, 96, 178, 176], outline=c, width=10); d.line([128, 70, 128, 100], fill=c, width=10)
    return im
for k in range(6): app(k).save(T + f"app{k}.png")
app(0, True).save(T + "app_bad.png")
# data center sign (plain text)
im = Image.new("RGB", (512, 96), (14, 14, 16)); d = ImageDraw.Draw(im); d.text((256, 50), "PUSAT DATA", font=F(54), fill=(235, 235, 235), anchor="mm"); im.save(T + "dc_sign.png")
# button label
im = Image.new("RGB", (512, 128), (230, 230, 226)); d = ImageDraw.Draw(im); d.text((256, 66), "MATIKAN INTERNET", font=F(52), fill=(200, 25, 35), anchor="mm"); im.save(T + "btn_label.png")
# clock face
im = Image.new("RGB", (512, 512), (12, 12, 13)); d = ImageDraw.Draw(im); d.ellipse([4, 4, 508, 508], fill=(235, 235, 230))
for k in range(12):
    a = math.radians(k * 30); r0, r1 = (200, 236) if k % 3 else (180, 236)
    d.line([256 + r0 * math.sin(a), 256 - r0 * math.cos(a), 256 + r1 * math.sin(a), 256 - r1 * math.cos(a)], fill=(20, 20, 22), width=10 if k % 3 == 0 else 6)
im.save(T + "clock.png")
print("tex ok")
