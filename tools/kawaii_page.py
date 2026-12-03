"""Design #1 (cute/kawaii): Mood Tracker — one little cloud a day.
Motif: Recraft kawaii cloud (m2), mascot drop (m3). Fonts: Sniglet ExtraBold + Patrick Hand (Google Fonts trending).
"""
import random
from PIL import Image, ImageDraw, ImageFont, ImageOps
R = '/home/claude/recraft/'; F = '/home/claude/radar/fonts/'
random.seed(4)
INK = (57, 43, 42)
MOODS = [('happy', (246, 215, 122)), ('calm', (169, 211, 234)), ('loved', (244, 167, 185)),
         ('tired', (201, 182, 228)), ('anxious', (238, 140, 122)), ('sad', (159, 176, 195))]


def clean_motif(path, size):
    im = Image.open(path).convert('L')
    bbox = ImageOps.invert(im).point(lambda v: 255 if v > 40 else 0).getbbox()
    im = im.crop(bbox)
    im.thumbnail((size, size), Image.LANCZOS)
    return im.point(lambda v: 0 if v < 140 else 255)  # crisp lines


def colorize(motif_l, color, seed_xy):
    rgb = Image.merge('RGB', [motif_l] * 3)
    if color:
        ImageDraw.floodfill(rgb, seed_xy, color, thresh=60)
    # line colour -> ink
    px = rgb.load()
    w, h = rgb.size
    for y in range(h):
        for x in range(w):
            if motif_l.getpixel((x, y)) == 0:
                px[x, y] = INK
    return rgb


def drop_small(im, frac):
    import numpy as np
    from scipy import ndimage
    a = np.array(im) == 0
    lab, n = ndimage.label(a)
    sizes = ndimage.sum(a, lab, range(1, n + 1))
    big = sizes.max()
    out = np.array(im).copy()
    h = out.shape[0]
    for i, sz in enumerate(sizes, 1):
        ys = np.where(lab == i)[0]
        if sz < big * frac and ys.mean() < h * 0.7:  # face parts, keep raindrops at bottom
            out[lab == i] = 255
    return Image.fromarray(out)


def mask(im):
    return im.convert('L').point(lambda v: 0 if v > 248 else 255)


def page(name='Charlotte', filled=18, W=1000, H=1294):
    c = Image.new('RGB', (W, H), (255, 253, 250))
    d = ImageDraw.Draw(c)
    fn = ImageFont.truetype(F + 'PatrickHand-Regular.ttf', 44)
    ft = ImageFont.truetype(F + 'Sniglet-ExtraBold.ttf', 100)
    fs = ImageFont.truetype(F + 'PatrickHand-Regular.ttf', 40)
    fnum = ImageFont.truetype(F + 'Sniglet-ExtraBold.ttf', 26)
    def ctext(y, t, f, fill):
        bb = d.textbbox((0, 0), t, font=f); d.text(((W - bb[2] + bb[0]) / 2 - bb[0], y - bb[1]), t, font=f, fill=fill); return y + bb[3] - bb[1]
    y = ctext(48, f"{name}'s", fn, (178, 66, 77))
    y = ctext(y + 14, 'Mood Tracker', ft, INK)
    y = ctext(y + 18, 'a cute mood tracker · one cloud a day', fs, (178, 66, 77))
    # mascot
    big = clean_motif(R + 'm3.bin', 600)
    mm = colorize(big, (169, 211, 234), (big.width // 2, int(big.height * .3)))
    mm.thumbnail((170, 170), Image.LANCZOS)
    # grid of clouds
    cloud_hi = drop_small(clean_motif(R + 'm2.bin', 700), 0.25)
    cloud = cloud_hi.resize((136, int(cloud_hi.height * 136 / cloud_hi.width)))
    cache = {}
    def cell(color):
        if color not in cache:
            hi = colorize(cloud_hi, color, (int(cloud_hi.width * .5), int(cloud_hi.height * .45)))
            cache[color] = hi.resize(cloud.size, Image.LANCZOS)
        return cache[color]
    cols, rows = 6, 6
    gx0, gy0, cw, ch = 60, y + 50, 147, 132
    order = list(range(31))
    for i in order:
        r, col = divmod(i, cols)
        if r == 5:  # last row: center the single day
            col = 2.5
        x = int(gx0 + col * cw + (cw - cloud.width) / 2); yy = int(gy0 + r * ch)
        color = MOODS[random.choice([0, 0, 1, 1, 2, 3, 4, 5, 2, 1])][1] if i < filled else None
        seed = (int(cloud.width * .18), int(cloud.height * .45))
        cc = cell(color); c.paste(cc, (x, yy), mask(cc))
        n = str(i + 1)
        bb = d.textbbox((0, 0), n, font=fnum)
        d.text((x + cloud.width / 2 - (bb[2] - bb[0]) / 2 - bb[0], yy + cloud.height * .31 - bb[1]), n, font=fnum, fill=INK)
    c.paste(mm, (W - 260, gy0 + 5 * ch - 30), mask(mm))
    # legend
    ly = H - 170
    d.rounded_rectangle([60, ly, W - 60, ly + 100], 22, outline=INK, width=3)
    fl = ImageFont.truetype(F + 'PatrickHand-Regular.ttf', 34)
    for k, (lab, colr) in enumerate(MOODS):
        x = 95 + (k % 3) * 285; yy = ly + 16 + (k // 3) * 42
        d.rounded_rectangle([x, yy, x + 30, yy + 30], 8, fill=colr, outline=INK, width=2)
        d.text((x + 42, yy - 4), lab, font=fl, fill=INK)
    ff = ImageFont.truetype(F + 'PatrickHand-Regular.ttf', 28)
    ctext(H - 52, 'doablesheets.com · small steps, drop by drop', ff, (150, 120, 110))
    return c


if __name__ == '__main__':
    page().save(R + 'kawaii_mood_page.png')
    page(filled=0).save(R + 'kawaii_mood_page_blank.png')
    print('ok')
