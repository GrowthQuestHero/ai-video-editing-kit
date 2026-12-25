"""cover-FIXED.jpg for the pressure cooker Short. Layers from film.js (kitchen, man, cooker in cutaway), put together here.
Words, face, arrow, cooker and steam sit inside x 174-906, y 220-1440. Only kitchen, shirt and handle go outside."""
import os;KIT=os.environ.get('KIT',os.path.expanduser('~/k'))   # where 3D_TEMPLATES was copied to
import json, math
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont
EP = Path(__file__).resolve().parent; OUT = EP / 'out'; M = json.loads((OUT / 'meta.json').read_text())['man.png']
FONT = KIT+'/4_captions/Inter-Black.otf'; SAFE = (174, 220, 906, 1440)
L = Image.LANCZOS; ANG = 1.0


def shocked(man):
    """open mouth and wide eyes painted on the 3D head (the model has no mouth inside). Work at 4x of the cover"""
    x0, y0, x1, y1 = 150, 480, 610, 960; k = 4; C = man.crop((x0 * 2, y0 * 2, x1 * 2, y1 * 2)).resize(((x1 - x0) * k, (y1 - y0) * k), L); W, H = C.size
    q = k / 3                                                      # numbers below were read off a 3x picture of the head
    lay = lambda: Image.new('L', (W, H), 0)

    def blob(cx, cy, rx, ry, n=2.0, top=1.0):                       # rounded shape; top < 1 = flatter upper half
        P = []
        for i in range(180):
            a = i / 180 * 2 * math.pi; c, s = math.cos(a), math.sin(a); P.append(((cx + rx * math.copysign(abs(c) ** (2 / n), c)) * q, (cy + ry * (top if s < 0 else 1) * math.copysign(abs(s) ** (2 / n), s)) * q))
        m = lay(); ImageDraw.Draw(m).polygon(P, fill=255); return m.filter(ImageFilter.GaussianBlur(1.6))
    fill = lambda col, mask: C.paste(Image.new('RGBA', C.size, col + (255,)), (0, 0), mask)
    soft = lambda m, r, a=1.0: m.filter(ImageFilter.GaussianBlur(r)).point(lambda v: int(v * a))
    # mouth
    mx, my, rx, ry, tp = 699, 985, 112, 128, .62
    fill((52, 26, 20), soft(blob(mx, my + 10, rx + 34, ry + 30, 2.3, tp), 16, .55))
    lip = blob(mx, my, rx + 15, ry + 17, 2.35, tp + .03); fill((118, 62, 50), lip); fill((168, 98, 82), soft(ImageChops.multiply(lip, blob(mx, my + ry + 7, rx * .66, 10, 2)), 6, .75))
    hole = blob(mx, my, rx, ry, 2.35, tp); fill((36, 8, 8), hole)
    tongue = ImageChops.multiply(hole, soft(blob(mx, my + ry * .92, rx * .74, ry * .50, 2.1), 4)); fill((168, 62, 58), tongue); fill((205, 98, 90), soft(ImageChops.multiply(hole, blob(mx - 6, my + ry * .72, rx * .38, ry * .13)), 9, .7))
    teeth = ImageChops.multiply(hole, blob(mx, my - ry * tp - 6, rx * .86, 44, 3.2)); fill((240, 233, 222), teeth)
    d = Image.new('L', C.size, 0); D = ImageDraw.Draw(d); [D.line([((mx + i * 31) * q, (my - ry) * q), ((mx + i * 31) * q, (my - 20) * q)], fill=70, width=3) for i in range(-3, 4)]; fill((120, 100, 90), ImageChops.multiply(teeth, d.filter(ImageFilter.GaussianBlur(1.5))))
    rim = ImageChops.subtract(hole, soft(blob(mx, my + 8, rx - 14, ry - 12, 2.35, tp), 9)); fill((14, 2, 2), rim.point(lambda v: int(v * .62)))
    # eyes, looking at the weight (down and to the right)
    for ex, ey, s in ((490, 408, -1), (889, 408, 1)):
        fill((88, 48, 34), soft(blob(ex, ey + 4, 88, 72), 15, .60))
        eye = blob(ex, ey, 72, 50, 1.9); fill((44, 24, 18), blob(ex, ey - 3, 80, 57, 1.9)); fill((229, 222, 213), eye)
        ix, iy = ex + 13, ey + 8; fill((52, 29, 16), ImageChops.multiply(eye, blob(ix, iy, 35, 35))); fill((118, 72, 38), soft(ImageChops.multiply(eye, blob(ix + 3, iy + 10, 22, 17)), 6, .8)); fill((10, 6, 5), ImageChops.multiply(eye, blob(ix, iy, 17, 17))); fill((255, 255, 255), blob(ix - 11, iy - 12, 8, 8)); fill((230, 230, 230), blob(ix + 11, iy + 12, 4, 4))
        shade = ImageChops.multiply(eye, soft(ImageChops.subtract(blob(ex, ey, 82, 60, 1.9), blob(ex, ey + 20, 84, 56, 1.9)), 8, .95)); fill((92, 66, 56), shade)
    man.paste(C.resize(((x1 - x0) * 2, (y1 - y0) * 2), L), (x0 * 2, y0 * 2)); return man


def words(im):
    T = Image.new('RGBA', im.size, 0); S = Image.new('RGBA', im.size, 0); d, ds = ImageDraw.Draw(T), ImageDraw.Draw(S); y = SAFE[1] + 6; box = []; top = []
    for txt, col, px in (('SITI', '#FFFFFF', 178), ('KINA?', '#FFD400', 178)):
        f = ImageFont.truetype(FONT, px); w = 17; a, b, c, e = f.getbbox(txt, stroke_width=w); x = 540 - (a + c) / 2; ds.text((x + 4, y - b + 10), txt, font=f, fill=(0, 0, 0, 200), stroke_width=w + 2, stroke_fill=(0, 0, 0, 200)); d.text((x, y - b), txt, font=f, fill='#000', stroke_width=w, stroke_fill='#000'); top.append((x, y - b, txt, f, col)); box.append((x + a, y, x + c, y + e - b)); y += e - b - 20
    for x, yy, txt, f, col in top: d.text((x, yy), txt, font=f, fill=col)
    im.alpha_composite(S.filter(ImageFilter.GaussianBlur(8))); im.alpha_composite(T); return box


def main():
    bg = Image.open(OUT / 'bg.jpg').convert('RGB').resize((1080, 1920), L); blur = ImageEnhance.Brightness(bg.filter(ImageFilter.GaussianBlur(9))).enhance(.50); g = Image.linear_gradient('L').resize((1080, 60)); m = Image.new('L', bg.size, 0); m.paste(255, (0, 1440, 1080, 1920)); m.paste(g, (0, 1380)); im = Image.composite(ImageEnhance.Brightness(bg).enhance(.80), blur, m).convert('RGBA')
    glow = Image.new('L', (270, 480), 0); ImageDraw.Draw(glow).ellipse([15, 110, 255, 330], fill=120); im.paste((255, 214, 150), (0, 0), glow.filter(ImageFilter.GaussianBlur(38)).resize((1080, 1920), Image.BICUBIC).point(lambda v: int(v * .55)))
    man = shocked(Image.open(OUT / 'man.png').convert('RGBA')).resize((1080, 1920), L); a = man.getchannel('A'); a.paste(0, (0, 1426, 1080, 1920)); im.paste((0, 0, 0), (0, 6), a.filter(ImageFilter.GaussianBlur(22)).point(lambda v: int(v * .65)))
    rgb = ImageEnhance.Contrast(ImageEnhance.Brightness(man.convert('RGB')).enhance(1.16)).enhance(1.05); im.paste(rgb, (0, 0), a)
    cook = Image.open(OUT / 'cook.png').convert('RGBA').resize((1080, 1920), L); a = cook.getchannel('A'); im.paste((0, 0, 0), (0, 8), a.filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(v * .55)))
    im.alpha_composite(Image.merge('RGBA', (*ImageEnhance.Brightness(cook.convert('RGB')).enhance(1.10).split(), a)))
    ar = Image.open(OUT / 'arrow.png').convert('RGBA').resize((1080, 1920), L); hx, hy = M['gap'][0] + 12, M['gap'][1] - 6; A = Image.new('RGBA', im.size, 0); A.paste(ar, (int(hx - 540 + 10 * math.sin(ANG)), int(hy - 960 - 10 * math.cos(ANG)))); im.alpha_composite(A)
    wb = words(im); im.convert('RGB').save(EP / 'cover.jpg', quality=95, subsampling=0)
    parts = {'words': (min(b[0] for b in wb), wb[0][1], max(b[2] for b in wb), wb[-1][3]), 'face': (M['top'][0] - 140, M['top'][1], M['top'][0] + 140, M['chin'][1]), 'arrow': A.getchannel('A').point(lambda v: 255 * (v > 60)).getbbox(), 'cooker body': (M['left'][0] - 20, M['wtop'][1], M['right'][0] + 20, M['base'][1])}
    for k, b in parts.items(): print(k, [round(v) for v in b], 'ok' if b[0] >= SAFE[0] and b[1] >= SAFE[1] and b[2] <= SAFE[2] and b[3] <= SAFE[3] + 5 else 'OUTSIDE')


main()
