"""cover-FIXED.jpg, 1080x1920. His face, max 3 words, the red arrow and the key part all sit inside the safe box; only background goes outside it.
Layout: words on top (last word yellow), face left, zoom circle bottom right with a line to the real spot, red arrow on the key part.
Also:  python3 cover.py --fit chatgpt.png cover-FIXED.jpg   puts a finished picture (ChatGPT cover) inside the safe box over a dark blurred copy."""
import math, sys
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
SAFE = (174, 220, 906, 1440)                      # x0, y0, x1, y1: clear of the phone buttons, the caption and the grid crop
FACE = dict(x=372, y=800, h=330)                  # where film.js frames his head
BUB = (694, 1172, 194)                            # zoom circle: centre x, y, radius
ARROW = dict(ang=.62, size=.60)                   # comes from the top right
FONT = str(Path(__file__).resolve().parent.parent / '4_captions/Inter-Black.otf')
SS = 2


def up(im, box): return im.resize(box, Image.LANCZOS)


def cover(hero, hero_meta, close, close_meta, arrow, words, out, zoom=1.0, spin=0, key_at=(-.16, .14)):
    """words: up to 3, the last one yellow. zoom: bigger = closer look in the circle. key_at: where the key part sits in the circle, in radii from its centre"""
    words = [w.upper() for w in (words.split() if isinstance(words, str) else words)]
    if not 1 <= len(words) <= 3: sys.exit('the cover takes 1 to 3 words')
    im = Image.open(hero).convert('RGB').resize((1080, 1920)).convert('RGBA'); clear = lambda: Image.new('RGBA', (1080, 1920), 0); parts = {}
    bx, by, r = BUB; tx, ty = hero_meta['tip']; ring = 12
    # line from the real spot to the circle
    lay = Image.new('RGBA', (1080 * SS, 1920 * SS), 0); d = ImageDraw.Draw(lay); q = lambda p: (p[0] * SS, p[1] * SS); D = math.hypot(bx - tx, by - ty)
    if D > r * 1.15:
        a = math.atan2(by - ty, bx - tx); b = math.acos(r / D); P = [(bx - r * math.cos(a + s * b), by - r * math.sin(a + s * b)) for s in (1, -1)]
        d.polygon([q((tx, ty)), q(P[0]), q(P[1])], fill=(255, 255, 255, 80)); [d.line([q((tx, ty)), q(p)], fill=(255, 255, 255, 255), width=5 * SS) for p in P]
        d.ellipse([(tx - 15) * SS, (ty - 15) * SS, (tx + 15) * SS, (ty + 15) * SS], outline=(255, 255, 255, 255), width=5 * SS)
    im.alpha_composite(up(lay, (1080, 1920))); parts['key part'] = (tx - 15, ty - 15, tx + 15, ty + 15)
    # the circle
    sh = Image.new('L', (1080, 1920), 0); ImageDraw.Draw(sh).ellipse([bx - r - 4, by - r + 6, bx + r + 12, by + r + 24], fill=150); im.paste((0, 0, 0), (0, 0), sh.filter(ImageFilter.GaussianBlur(14)))
    c = Image.open(close).convert('RGB').resize((1080, 1920)); k = int(300 / zoom); kx, ky = close_meta['tip']; big = Image.new('RGB', (3240, 4080), c.getpixel((8, 8))); big.paste(c, (1080, 1080)); kx += 1080; ky += 1080
    R = 2 * k + 40; sq = big.crop((int(kx - R), int(ky - R), int(kx + R), int(ky + R))).rotate(spin, Image.BICUBIC); ox, oy = R - key_at[0] * k, R - key_at[1] * k
    sq = sq.crop((int(ox - k), int(oy - k), int(ox + k), int(oy + k))).resize((2 * r * SS, 2 * r * SS), Image.LANCZOS)
    m = Image.new('L', sq.size, 0); ImageDraw.Draw(m).ellipse([0, 0, 2 * r * SS - 1, 2 * r * SS - 1], fill=255); bub = Image.new('RGBA', sq.size, 0); bub.paste(sq, (0, 0), m); im.alpha_composite(up(bub, (2 * r, 2 * r)), (bx - r, by - r))
    rg = Image.new('RGBA', (1080 * SS, 1920 * SS), 0); ImageDraw.Draw(rg).ellipse([(bx - r - ring) * SS, (by - r - ring) * SS, (bx + r + ring) * SS, (by + r + ring) * SS], outline=(255, 255, 255, 255), width=(ring + 4) * SS); im.alpha_composite(up(rg, (1080, 1920)))
    parts['circle'] = (bx - r - ring, by - r - ring, bx + r + ring, by + r + ring)
    # the arrow, its tip just off the key part
    ar = Image.open(arrow).convert('RGBA').resize((1080, 1920)); hx, hy = bx + key_at[0] * r, by + key_at[1] * r; g = 22; L = clear(); L.paste(ar, (int(hx - 540 + g * math.sin(ARROW['ang'])), int(hy - 960 - g * math.cos(ARROW['ang'])))); im.alpha_composite(L); parts['arrow'] = L.getchannel('A').point(lambda v: 255 * (v > 60)).getbbox()
    # the words
    RW = [words] if len(words) == 1 else [words[:-1], words[-1:]]; y = SAFE[1] + 4; T = clear(); d = ImageDraw.Draw(T); S = clear(); ds = ImageDraw.Draw(S)
    for n, row in enumerate(RW):
        s = 214; f = lambda s: ImageFont.truetype(FONT, s); txt = ' '.join(row)
        while True:
            w = max(12, s // 11); x0, y0, x1, y1 = f(s).getbbox(txt, stroke_width=w)
            if x1 - x0 <= SAFE[2] - SAFE[0] - 8 and y1 - y0 <= (190 if len(RW) == 2 else 230): break
            s -= 2
        px = 540 - (x0 + x1) / 2; py = y - y0; ds.text((px + 4, py + 10), txt, font=f(s), fill=(0, 0, 0, 190), stroke_width=w + 2, stroke_fill=(0, 0, 0, 190)); d.text((px, py), txt, font=f(s), fill='#FFD400' if n == len(RW) - 1 else '#FFFFFF', stroke_width=w, stroke_fill='#000000'); y += y1 - y0 + 2
    im.alpha_composite(S.filter(ImageFilter.GaussianBlur(7))); im.alpha_composite(T); parts['words'] = T.getbbox()
    hx, hy, h = hero_meta['head']; parts['face'] = (hx - .36 * h, hy - .5 * h, hx + .36 * h, hy + .5 * h)
    bad = {k: tuple(int(v) for v in b) for k, b in parts.items() if b[0] < SAFE[0] or b[1] < SAFE[1] or b[2] > SAFE[2] or b[3] > SAFE[3]}; f = parts['face']; w = parts['words']
    if w[3] > f[1] + .1 * h: bad['words over his face'] = tuple(int(v) for v in w)
    im = im.convert('RGB'); im.save(out, quality=94, subsampling=0)
    return bad


def fit(src, out):
    """a finished picture inside the safe box, for a cover that sits too close to the edge"""
    s = Image.open(src).convert('RGB'); k = max(1080 / s.width, 1920 / s.height); b = s.resize((round(s.width * k / 4), round(s.height * k / 4)), Image.LANCZOS); x, y = (b.width - 270) // 2, (b.height - 480) // 2
    b = b.crop((x, y, x + 270, y + 480)).filter(ImageFilter.GaussianBlur(9)).resize((1080, 1920), Image.BICUBIC); b = ImageChops.multiply(b, Image.new('RGB', b.size, (120, 120, 120)))
    z = min(732 / s.width, 1300 / s.height); p = s.resize((round(s.width * z), round(s.height * z)), Image.LANCZOS); x, y = (1080 - p.width) // 2, 210 + (1300 - p.height) // 2
    f = 26; m = Image.new('L', p.size, 0); ImageDraw.Draw(m).rectangle([f, f, p.width - f, p.height - f], fill=255); b.paste(p, (x, y), m.filter(ImageFilter.GaussianBlur(f / 2.2))); b.save(out, quality=94, subsampling=0)


if __name__ == '__main__':
    if len(sys.argv) == 4 and sys.argv[1] == '--fit':
        if Path(sys.argv[3]).exists(): sys.exit(sys.argv[3] + ' exists already, choose a new name')
        fit(*sys.argv[2:4]); print('saved', sys.argv[3])
    else: print(__doc__)
