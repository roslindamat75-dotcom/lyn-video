"""Bina video montaj "Sarapan team saya" untuk Coach Lyn.

Jalankan:  python3 bina.py            -> video penuh (output/montaj-sarapan.mp4)
           python3 bina.py --pegun    -> gambar pegun setiap babak (output/pegun/)
"""
import math
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30

# ---------- Warna jenama ----------
BG_TOP = (252, 250, 246)
BG_BOT = (234, 245, 237)
GREEN = (63, 150, 104)       # aksen
GREEN_DARK = (28, 58, 44)    # teks utama
PINK = (226, 84, 150)        # kata kunci
GREY = (88, 102, 94)
STAR_OFF = (214, 222, 216)

F = "/usr/share/fonts/opentype/inter/"
def font(name, size):
    return ImageFont.truetype(F + name, size)

HANDLE = "@coach_lyn75"
HARI = "HARI 4/21"

# ---------- Data peserta (izin bertulis dah ada) ----------
# blur: kotak (x0, y0, x1, y1) dalam nisbah gambar, untuk kaburkan logo produk
PESERTA = [
    dict(f="01.jpg", nama="Nor Affirah", bintang=5, tajuk="Cantiknya", komen="Senyum sambil sarapan!", blur=[]),
    dict(f="02.jpg", nama="Zayy", bintang=4, tajuk="Bagus", komen="Sarapan + telur rebus. Mantap!", blur=[]),
    dict(f="03.jpg", nama="Zaipah", bintang=4, tajuk="Hebat", komen="Sahur pun ikut plan!", blur=[(0.20, 0.22, 0.42, 0.58)]),
    dict(f="06.jpg", nama="Saripah", bintang=5, tajuk="Terbaik", komen="Air dulu, baru sarapan!", blur=[]),
    dict(f="09.jpg", nama="Juhaida", bintang=5, tajuk="Mantap", komen="Sarapan tak skip lagi!", blur=[(0.30, 0.62, 0.62, 1.0), (0.02, 0.38, 0.26, 0.52)]),
    dict(f="10.jpg", nama="Zaty", bintang=4, tajuk="Bagus", komen="Start pagi dengan semangat!", blur=[(0.34, 0.56, 0.66, 1.0)]),
    dict(f="12.jpg", nama="Shafiqah", bintang=5, tajuk="Power", komen="Konsisten hari demi hari!", blur=[(0.10, 0.30, 0.38, 0.96)]),
    dict(f="15.jpg", nama="Salmiah", bintang=5, tajuk="Cantiknya", komen="Botol air sentiasa ada!", blur=[(0.0, 0.10, 0.42, 1.0)]),
    dict(f="16.jpg", nama="Florence", bintang=4, tajuk="Hebat", komen="Power start pagi!", blur=[(0.33, 0.44, 0.64, 1.0)]),
]

# ---------- Masa (frame) ----------
HOOK = 75          # 0.0 - 2.5s
KOLAJ = 90         # 2.5 - 5.5s
KAD = 45           # 1.5s setiap peserta
CTA = 150          # 5s
TOTAL = HOOK + KOLAJ + KAD * len(PESERTA) + CTA


# ---------- Alat bantu ----------
def ease_out(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3

def ease_back(t):
    t = max(0.0, min(1.0, t))
    c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2

def background():
    bg = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(bg)
    for y in range(H):
        k = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(BG_TOP[i] + (BG_BOT[i] - BG_TOP[i]) * k) for i in range(3)))
    d.text((W - 70, 120), HANDLE, font=font("Inter-SemiBold.otf", 34), fill=GREEN, anchor="ra")
    return bg

BG = None

def clean_photo(p):
    im = Image.open(os.path.join(ROOT, "foto", p["f"])).convert("RGB")
    iw, ih = im.size
    for (x0, y0, x1, y1) in p["blur"]:
        box = (int(x0 * iw), int(y0 * ih), int(x1 * iw), int(y1 * ih))
        blurred = im.filter(ImageFilter.GaussianBlur(max(14, iw * 0.04)))
        mask = Image.new("L", im.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle(box, radius=20, fill=255)
        mask = mask.filter(ImageFilter.GaussianBlur(10))
        im = Image.composite(blurred, im, mask)
    return im

def cover(im, w, h):
    iw, ih = im.size
    s = max(w / iw, h / ih)
    im = im.resize((max(w, int(iw * s + 0.5)), max(h, int(ih * s + 0.5))), Image.LANCZOS)
    l, t = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((l, t, l + w, t + h))

def rounded(im, r):
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=r, fill=255)
    out = Image.new("RGBA", im.size)
    out.paste(im, (0, 0), mask)
    return out

def framed(photo, w, h, r=36, border=12, zoom=1.0):
    inner = cover(photo, int(w * zoom), int(h * zoom))
    l, t = (inner.width - w) // 2, (inner.height - h) // 2
    inner = inner.crop((l, t, l + w, t + h))
    card = Image.new("RGBA", (w + 2 * border, h + 2 * border), (0, 0, 0, 0))
    ImageDraw.Draw(card).rounded_rectangle((0, 0, card.width - 1, card.height - 1), radius=r + border, fill=(255, 255, 255, 255))
    card.alpha_composite(rounded(inner, r), (border, border))
    return card

def shadow_paste(base, card, cx, cy, scale=1.0, alpha=1.0):
    if scale != 1.0:
        card = card.resize((max(1, int(card.width * scale)), max(1, int(card.height * scale))), Image.LANCZOS)
    x, y = int(cx - card.width / 2), int(cy - card.height / 2)
    sh = Image.new("RGBA", (card.width + 80, card.height + 80), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((40, 52, 40 + card.width, 52 + card.height), radius=48, fill=(30, 60, 45, int(55 * alpha)))
    sh = sh.filter(ImageFilter.GaussianBlur(22))
    base.alpha_composite(sh, (x - 40, y - 40))
    if alpha < 1.0:
        a = card.getchannel("A").point(lambda v: int(v * alpha))
        card = card.copy()
        card.putalpha(a)
    base.alpha_composite(card, (x, y))

def text_layer(parts, size, fnt="Inter-ExtraBold.otf"):
    """parts = [(teks, warna), ...] -> imej RGBA satu baris."""
    f = font(fnt, size)
    widths = [f.getlength(t) for t, _ in parts]
    asc, desc = f.getmetrics()
    img = Image.new("RGBA", (int(sum(widths)) + 4, asc + desc + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x = 2
    for (t, c), w in zip(parts, widths):
        d.text((x, 4), t, font=f, fill=c)
        x += w
    return img

def put_text(base, layer, cx, top, t, delay=0, rise=36, dur=7):
    """Teks naik + muncul."""
    k = ease_out((t - delay) / dur)
    if k <= 0:
        return
    lay = layer
    if k < 1:
        lay = layer.copy()
        lay.putalpha(layer.getchannel("A").point(lambda v: int(v * k)))
    base.alpha_composite(lay, (int(cx - layer.width / 2), int(top + rise * (1 - k))))

def pill(text, size, fg, bg, padx=34, pady=16, fnt="Inter-Bold.otf"):
    f = font(fnt, size)
    l, t, r, b = f.getbbox(text)
    w, h = int(r - l + 2 * padx), int(b - t + 2 * pady)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=h // 2, fill=bg)
    d.text((padx - l, pady - t), text, font=f, fill=fg)
    return img

def star(d, cx, cy, r, fill):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=fill)


# ---------- Babak ----------
def scene_hook(t):
    im = BG.copy().convert("RGBA")
    p = pill(HARI + "  ·  21 HARI CHALLENGE", 36, (255, 255, 255), GREEN)
    put_text(im, p, W / 2, 560, t, delay=0, dur=6)
    put_text(im, text_layer([("Sarapan", GREEN_DARK)], 168, "Inter-Black.otf"), W / 2, 680, t, delay=4)
    put_text(im, text_layer([("team saya", PINK)], 168, "Inter-Black.otf"), W / 2, 880, t, delay=10)
    put_text(im, text_layer([("hari ni", GREEN_DARK)], 168, "Inter-Black.otf"), W / 2, 1080, t, delay=16)
    put_text(im, text_layer([("Gambar sebenar, orang sebenar", GREY)], 46, "Inter-Medium.otf"), W / 2, 1320, t, delay=24)
    return im

def scene_kolaj(t, photos):
    im = BG.copy().convert("RGBA")
    put_text(im, text_layer([("9", PINK), (" sarapan. ", GREEN_DARK), ("1", PINK), (" team.", GREEN_DARK)], 84), W / 2, 270, t, delay=0)
    tile, gap = 290, 22
    grid = Image.new("RGBA", (3 * tile + 2 * gap, 3 * tile + 2 * gap), (0, 0, 0, 0))
    for i, ph in enumerate(photos):
        k = ease_back((t - 4 - i * 3) / 8)
        if k <= 0:
            continue
        card = framed(ph, tile - 12, tile - 12, r=26, border=6)
        s = max(0.01, k)
        card = card.resize((max(1, int(card.width * s)), max(1, int(card.height * s))), Image.LANCZOS)
        cx = (i % 3) * (tile + gap) + tile / 2
        cy = (i // 3) * (tile + gap) + tile / 2
        grid.alpha_composite(card, (int(cx - card.width / 2), int(cy - card.height / 2)))
    z = 1.0 + 0.06 * (t / KOLAJ)  # zum perlahan
    grid = grid.resize((int(grid.width * z), int(grid.height * z)), Image.LANCZOS)
    im.alpha_composite(grid, (int(W / 2 - grid.width / 2), int(900 - grid.height / 2)))
    put_text(im, text_layer([("Semua ikut plan", GREY)], 48, "Inter-Medium.otf"), W / 2, 1420, t, delay=30)
    return im

def scene_kad(t, p, photo):
    im = BG.copy().convert("RGBA")
    im.alpha_composite(pill(HARI, 34, (255, 255, 255), GREEN), (int(W / 2 - pill(HARI, 34, (255, 255, 255), GREEN).width / 2), 200))
    pw = 760
    ph = int(pw * photo.height / photo.width)
    ph = min(ph, 900)
    zoom = 1.0 + 0.04 * (t / KAD)
    card = framed(photo, pw, ph, zoom=zoom)
    s = 0.90 + 0.10 * ease_back(t / 8)
    top = 300
    shadow_paste(im, card, W / 2, top + card.height / 2, scale=s)
    y = top + card.height + 50
    # bintang
    d = ImageDraw.Draw(im)
    for i in range(5):
        k = ease_back((t - 3 - i * 1.5) / 6)
        if k > 0:
            star(d, W / 2 + (i - 2) * 76, y + 30, 30 * k, GREEN if i < p["bintang"] else STAR_OFF)
    put_text(im, text_layer([(p["tajuk"] + ", ", GREEN_DARK), (p["nama"], PINK), ("!", GREEN_DARK)], 76), W / 2, y + 90, t, delay=4)
    put_text(im, text_layer([(p["komen"], GREY)], 46, "Inter-Medium.otf"), W / 2, y + 200, t, delay=8)
    return im

def scene_cta(t):
    im = BG.copy().convert("RGBA")
    put_text(im, text_layer([("Nak sarapan", GREEN_DARK)], 92), W / 2, 520, t, delay=0)
    put_text(im, text_layer([("sama-sama", PINK), (" dengan", GREEN_DARK)], 92), W / 2, 640, t, delay=5)
    put_text(im, text_layer([("kami?", GREEN_DARK)], 92), W / 2, 760, t, delay=10)
    btn = pill('DM saya "21"', 96, (255, 255, 255), PINK, padx=70, pady=42, fnt="Inter-Black.otf")
    k = ease_back((t - 20) / 10)
    if k > 0:
        pulse = 1.0 + 0.035 * math.sin(max(0, t - 30) / FPS * 2 * math.pi * 1.1)
        shadow_paste(im, btn, W / 2, 1060, scale=max(0.01, k * pulse))
    put_text(im, text_layer([("Batch seterusnya 21 Hari Challenge", GREY)], 44, "Inter-Medium.otf"), W / 2, 1230, t, delay=30)
    put_text(im, text_layer([(HANDLE, GREEN)], 52, "Inter-Bold.otf"), W / 2, 1310, t, delay=36)
    return im


def frame_at(n, photos):
    if n < HOOK:
        return scene_hook(n)
    n -= HOOK
    if n < KOLAJ:
        return scene_kolaj(n, photos)
    n -= KOLAJ
    if n < KAD * len(PESERTA):
        i = n // KAD
        return scene_kad(n % KAD, PESERTA[i], photos[i])
    return scene_cta(n - KAD * len(PESERTA))


def main():
    global BG
    BG = background()
    photos = [clean_photo(p) for p in PESERTA]
    out = os.path.join(ROOT, "output")
    os.makedirs(out, exist_ok=True)
    if "--pegun" in sys.argv:
        os.makedirs(os.path.join(out, "pegun"), exist_ok=True)
        picks = [70, HOOK + 60] + [HOOK + KOLAJ + KAD * i + 30 for i in range(len(PESERTA))] + [TOTAL - 20]
        for n in picks:
            frame_at(n, photos).convert("RGB").save(os.path.join(out, "pegun", f"f{n:04d}.jpg"), quality=85)
        print("pegun:", len(picks))
        return
    path = os.path.join(out, "montaj-sarapan.mp4")
    cmd = ["ffmpeg", "-v", "error", "-y",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
           "-shortest", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", path]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for n in range(TOTAL):
        pr.stdin.write(frame_at(n, photos).convert("RGB").tobytes())
    pr.stdin.close()
    pr.wait()
    print(path, TOTAL / FPS, "saat")


if __name__ == "__main__":
    main()
