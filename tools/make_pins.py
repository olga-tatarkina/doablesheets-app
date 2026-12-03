"""Three February mood tracker pins by art-direction-2026-12 rules.
A sheet  - the pin IS the page: key as hand-lettered page title, jar, legend.
B spread - page on cream paper/linen, slight tilt, washi tape, stickers (scrapbook).
C letters - love-letters page as a card on ballet pink, cherry washi, editorial serif key.
"""
import random, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import numpy as np

F = '/home/claude/feb/fonts/'
SRC = '/home/claude/feb/src/'
OUT = '/home/claude/feb/out/'
W, H = 1000, 1500
CHOC = (58, 36, 24); CHERRY = (110, 31, 34); CREAM = (244, 237, 228)
PINK = (236, 198, 196); MOCHA = (122, 86, 64); CARAMEL = (184, 145, 110)
random.seed(7); np.random.seed(7)


def font(name, size, wght=None, axes=None):
    f = ImageFont.truetype(F + name, size)
    if wght is not None:
        try:
            names = [a['name'] for a in f.get_variation_axes()]
            vals = []
            for a in f.get_variation_axes():
                n = a['name'].decode() if isinstance(a['name'], bytes) else a['name']
                if n.lower().startswith('weight'): vals.append(wght)
                elif axes and n in axes: vals.append(axes[n])
                else: vals.append(a['default'])
            f.set_variation_by_axes(vals)
        except Exception as e:
            print('var fail', e)
    return f


def ctext(d, y, txt, f, fill, w=W):
    bb = d.textbbox((0, 0), txt, font=f)
    x = (w - (bb[2] - bb[0])) / 2 - bb[0]
    d.text((x, y - bb[1]), txt, font=f, fill=fill)
    return y + (bb[3] - bb[1])


def paper(size, base, amp=6, fiber=True):
    w, h = size
    n = np.random.normal(0, amp, (h // 2, w // 2)).astype(np.float32)
    n = np.array(Image.fromarray(n).resize((w, h), Image.BILINEAR))
    arr = np.ones((h, w, 3), np.float32) * np.array(base, np.float32)
    arr += n[..., None]
    if fiber:  # linen weave
        yy, xx = np.mgrid[0:h, 0:w]
        arr += (np.sin(xx * 0.9) * 1.6 + np.sin(yy * 0.85) * 1.6)[..., None]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def shadow(img, offset=(10, 16), blur=22, alpha=90):
    w, h = img.size
    pad = blur * 3
    sh = Image.new('RGBA', (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    a = img.split()[-1] if img.mode == 'RGBA' else Image.new('L', img.size, 255)
    blk = Image.new('RGBA', img.size, (40, 25, 15, alpha))
    sh.paste(blk, (pad, pad), a)
    return sh.filter(ImageFilter.GaussianBlur(blur)), pad


def place(canvas, img, xy, rot=0, sh=True):
    im = img.convert('RGBA')
    if rot:
        im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if sh:
        s, pad = shadow(im)
        canvas.alpha_composite(s, (int(xy[0] - pad + 8), int(xy[1] - pad + 14)))
    canvas.alpha_composite(im, (int(xy[0]), int(xy[1])))


def washi(w, h, color, pattern='hearts', alpha=200):
    t = Image.new('RGBA', (w, h), color + (alpha,))
    d = ImageDraw.Draw(t)
    if pattern == 'stripes':
        for x in range(-h, w, 26):
            d.polygon([(x, 0), (x + 12, 0), (x + 12 + h, h), (x + h, h)], fill=(255, 255, 255, 110))
    elif pattern == 'hearts':
        for x in range(14, w, 44):
            for y in range(10, h, 34):
                ox = x + (17 if (y // 34) % 2 else 0)
                heart(d, ox, y, 9, (255, 255, 255, 150))
    elif pattern == 'dots':
        for x in range(10, w, 22):
            for y in range(8, h, 22):
                d.ellipse([x, y, x + 6, y + 6], fill=(255, 255, 255, 130))
    # torn ends
    m = Image.new('L', (w, h), 255)
    md = ImageDraw.Draw(m)
    for end in (0, w):
        pts = []
        for y in range(0, h + 6, 6):
            pts.append((end + (random.randint(0, 7) if end == 0 else -random.randint(0, 7)), y))
        poly = [(end, 0)] + pts + [(end, h)]
        md.polygon(poly, fill=0)
    t.putalpha(ImageChops.multiply(t.split()[-1], m))
    return t


def heart(d, cx, cy, r, fill, outline=None, width=0):
    pts = []
    for i in range(60):
        t = math.pi * 2 * i / 60
        x = 16 * math.sin(t) ** 3
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((cx + x * r / 16, cy + y * r / 16))
    d.polygon(pts, fill=fill, outline=outline, width=width)


def sticker_heart(r, fill):
    s = Image.new('RGBA', (r * 3, r * 3), (0, 0, 0, 0))
    d = ImageDraw.Draw(s)
    heart(d, r * 1.5, r * 1.5, r + 8, (255, 253, 249, 255))  # white die-cut border
    heart(d, r * 1.5, r * 1.5, r, fill)
    return s


page = Image.open(SRC + 'february-mood-tracker.jpg').convert('RGB')        # 1000x1294
letters = Image.open(SRC + 'february-love-letters-mood-tracker.jpg').convert('RGB')

# ---------- A: sheet ----------
def pin_a():
    c = Image.new('RGB', (W, H), (255, 255, 255))
    d = ImageDraw.Draw(c)
    f1 = font('Caveat.ttf', 250, wght=700)
    f2 = font('Caveat.ttf', 132, wght=700)
    y = ctext(d, 40, 'February', f1, CHOC)
    y = ctext(d, y + 18, 'mood tracker', f2, CHERRY)
    fs = font('Caveat.ttf', 50, wght=500)
    y = ctext(d, y + 26, 'one heart a day · fill the jar', fs, (196, 120, 116))
    jar = page.crop((150, 225, 850, 1125))          # 700x900
    jh = 1500 - y - 30 - 150 - 70
    jw = int(jar.width * jh / jar.height)
    jar = jar.resize((jw, jh), Image.LANCZOS)
    c.paste(jar, ((W - jw) // 2, y + 22))
    leg = page.crop((50, 1132, 950, 1232)).resize((990, 110), Image.LANCZOS)
    c.paste(leg, (5, H - 70 - 118))
    ff = font('Nunito.ttf', 34, wght=700)
    ctext(d, H - 56, 'FREE PRINTABLE · DOABLESHEETS.COM', ff, MOCHA)
    return c


# ---------- B: scrapbook spread ----------
def pin_b():
    c = paper((W, H), (236, 226, 212), amp=5).convert('RGBA')
    # kraft tag with the key
    tag = paper((760, 300), (205, 172, 135), amp=8, fiber=False).convert('RGBA')
    td = ImageDraw.Draw(tag)
    f1 = font('Caveat.ttf', 150, wght=700)
    f2 = font('Caveat.ttf', 104, wght=700)
    ctext(td, 26, 'February', f1, CHOC, w=760)
    ctext(td, 176, 'mood tracker', f2, CHERRY, w=760)
    place(c, tag, (120, 40), rot=2)
    # page tilted
    pg = page.resize((790, 1022), Image.LANCZOS)
    place(c, pg, (95, 380), rot=-2.5)
    # washi
    place(c, washi(260, 64, PINK, 'hearts'), (40, 360), rot=32, sh=False)
    place(c, washi(260, 64, CHERRY, 'stripes', 215), (720, 380), rot=-30, sh=False)
    place(c, washi(220, 60, CARAMEL, 'dots'), (30, 1370), rot=-6, sh=False)
    # stickers
    for (x, y, r, col) in [(845, 230, 38, CHERRY + (255,)), (60, 1230, 30, PINK + (255,)), (890, 1100, 26, (201, 149, 92, 255))]:
        place(c, sticker_heart(r, col), (x - r * 1.5, y - r * 1.5), rot=random.randint(-15, 15), sh=True)
    d = ImageDraw.Draw(c)
    ff = font('Nunito.ttf', 34, wght=700)
    # footer strip on paper
    ctext(d, H - 58, 'free printable · doablesheets.com', font('Caveat.ttf', 54, wght=700), MOCHA)
    return c.convert('RGB')


# ---------- C: love letters on ballet pink ----------
def pin_c():
    c = paper((W, H), PINK, amp=3, fiber=False).convert('RGBA')
    d = ImageDraw.Draw(c)
    fi = font('Fraunces-Italic.ttf', 150, wght=600, axes={'Optical size': 144, 'Softness': 100})
    fr = font('Fraunces.ttf', 64, wght=700, axes={'Optical size': 72})
    y = ctext(d, 38, 'February', fi, CHERRY)
    y = ctext(d, y + 18, 'MOOD TRACKER', fr, CHOC)
    fs = font('Caveat.ttf', 58, wght=700)
    ctext(d, y + 22, 'one love letter a day', fs, (150, 70, 70))
    pg = letters.crop((40, 310, 960, 1294)).resize((860, 920), Image.LANCZOS)
    card = Image.new('RGBA', (900, 960), (255, 255, 255, 255))
    card.paste(pg, (20, 20))
    place(c, card, (50, 400), rot=0)
    place(c, washi(240, 62, CHERRY, 'stripes', 215), (380, 368), rot=-3, sh=False)
    ff = font('Nunito.ttf', 36, wght=800)
    ctext(d, H - 82, 'FREE PRINTABLE · DOABLESHEETS.COM', ff, CHERRY)
    return c.convert('RGB')


if __name__ == '__main__':
    import os
    os.makedirs(OUT, exist_ok=True)
    for n, fn in [('A_sheet', pin_a), ('B_spread', pin_b), ('C_letters', pin_c)]:
        fn().save(OUT + f'february-mood-tracker-{n}.jpg', quality=90)
        print('ok', n)
