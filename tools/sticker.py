"""Die-cut text sticker (headline sticker) — transparent PNG.
lines: list of dicts {text, font, size, wght, color, italic?, axes?}
Banner: optional brush-stroke ribbon under the sticker with white text.
"""
import math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

F = '/home/claude/feb/fonts/'
random.seed(11)


def font(name, size, wght=None, axes=None):
    f = ImageFont.truetype(F + name, size)
    try:
        vals = []
        for a in f.get_variation_axes():
            n = a['name'].decode() if isinstance(a['name'], bytes) else a['name']
            if n.lower().startswith('weight') and wght is not None: vals.append(wght)
            elif axes and n in axes: vals.append(axes[n])
            else: vals.append(a['default'])
        f.set_variation_by_axes(vals)
    except Exception:
        pass
    return f


def star(d, cx, cy, r, fill):
    pts = []
    for i in range(8):
        ang = math.pi / 4 * i - math.pi / 2
        rr = r if i % 2 == 0 else r * 0.28
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=fill)


def brush(w, h, color):
    """rough brush-stroke rectangle"""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    top = [(x, random.randint(0, 10)) for x in range(0, w + 1, 14)]
    bot = [(x, h - random.randint(0, 10)) for x in range(w, -1, -14)]
    left = [(random.randint(0, 22), y) for y in range(h, 0, -12)]
    d.polygon(top + [(w - random.randint(0, 22), h // 2)] + bot + left, fill=color)
    # dry-brush streaks
    for _ in range(18):
        y = random.randint(6, h - 6)
        x0 = random.randint(-20, 30); x1 = x0 + random.randint(40, 140)
        d.line([(x0, y), (x1, y + random.randint(-2, 2))], fill=(0, 0, 0, 0), width=random.randint(1, 3))
    return im


def make_sticker(lines, width=880, gap=6, cut=26, rim=7, cream=(250, 243, 232),
                 sparkles=((0.08, 0.12, 26), (0.92, 0.2, 20), (0.9, 0.62, 24), (0.07, 0.7, 18)),
                 spark_col=(201, 160, 82), banner=None):
    # text layer
    rendered = []
    for ln in lines:
        f = font(ln['font'], ln['size'], ln.get('wght'), ln.get('axes'))
        tmp = ImageDraw.Draw(Image.new('L', (1, 1)))
        bb = tmp.textbbox((0, 0), ln['text'], font=f)
        rendered.append((ln, f, bb))
    th = sum(bb[3] - bb[1] for _, _, bb in rendered) + gap * (len(lines) - 1)
    pad = cut + rim + 60
    W, H = width + pad * 2, th + pad * 2 + (banner['h'] + 10 if banner else 0)
    txt = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(txt)
    y = pad
    for ln, f, bb in rendered:
        tw = bb[2] - bb[0]
        d.text(((W - tw) / 2 - bb[0], y - bb[1]), ln['text'], font=f, fill=ln['color'])
        y += bb[3] - bb[1] + gap
    a = txt.split()[-1]
    # die-cut silhouette = dilated text, smoothed
    sil = a.filter(ImageFilter.MaxFilter(2 * (cut // 2) + 1)).filter(ImageFilter.MaxFilter(2 * (cut // 2) + 1))
    sil = sil.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(22)).point(lambda v: 255 if v > 110 else 0).filter(ImageFilter.GaussianBlur(1.5))
    outer = sil.filter(ImageFilter.MaxFilter(2 * rim + 1)).filter(ImageFilter.GaussianBlur(1.2))
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    # shadow
    sh = Image.new('RGBA', (W, H), (60, 30, 25, 0)); sh.putalpha(outer.point(lambda v: int(v * 0.35)))
    sh = sh.filter(ImageFilter.GaussianBlur(10))
    out.alpha_composite(sh, (6, 10))
    white = Image.new('RGBA', (W, H), (255, 255, 255, 255)); white.putalpha(outer)
    out.alpha_composite(white)
    cr = Image.new('RGBA', (W, H), cream + (255,)); cr.putalpha(sil)
    out.alpha_composite(cr)
    out.alpha_composite(txt)
    # sparkles
    sd = ImageDraw.Draw(out)
    for fx, fy, r in sparkles:
        star(sd, W * fx, pad + th * fy, r, spark_col + (255,))
    # banner
    if banner:
        b = brush(banner['w'], banner['h'], banner['color'] + (255,))
        bd = ImageDraw.Draw(b)
        f = font(banner['font'], banner['size'], banner.get('wght'), banner.get('axes'))
        yy = (banner['h'] - banner['size'] * len(banner['text'])) // 2 - 6
        for t in banner['text']:
            bb = bd.textbbox((0, 0), t, font=f)
            bd.text(((banner['w'] - (bb[2] - bb[0])) / 2 - bb[0], yy - bb[1] + 8), t, font=f, fill=(255, 253, 249, 255))
            yy += banner['size'] + 4
        b = b.rotate(-2, resample=Image.BICUBIC, expand=True)
        bs = Image.new('RGBA', b.size, (60, 30, 25, 0)); bs.putalpha(b.split()[-1].point(lambda v: int(v * .3)))
        bx, by = (W - b.width) // 2, pad + th + 10
        out.alpha_composite(bs.filter(ImageFilter.GaussianBlur(8)), (bx + 5, by + 8))
        out.alpha_composite(b, (bx, by))
    return out.crop(out.getbbox())


if __name__ == '__main__':
    ROSE = (178, 84, 96); CHOC = (58, 36, 24); CHERRY = (110, 31, 34)
    soft = {'Optical size': 144, 'Softness': 100}
    s = make_sticker([
        {'text': '16', 'font': 'Fraunces.ttf', 'size': 230, 'wght': 900, 'axes': soft, 'color': ROSE},
        {'text': 'Mood Tracker', 'font': 'Fraunces.ttf', 'size': 118, 'wght': 800, 'axes': soft, 'color': CHOC},
        {'text': 'Ideas', 'font': 'Fraunces.ttf', 'size': 150, 'wght': 800, 'axes': soft, 'color': ROSE},
        {'text': 'you\'ll actually', 'font': 'Fraunces-Italic.ttf', 'size': 84, 'wght': 700, 'axes': soft, 'color': CHOC},
        {'text': 'keep up with', 'font': 'Fraunces-Italic.ttf', 'size': 84, 'wght': 700, 'axes': soft, 'color': CHOC},
    ], width=820, banner={'w': 640, 'h': 120, 'color': ROSE, 'font': 'Fraunces-Italic.ttf', 'size': 54, 'wght': 700,
                          'axes': soft, 'text': ['Free Printable Pages']})
    s.save('/home/claude/feb/out/sticker_demo.png')
    print(s.size)
