"""Graphics for make-my-video (J4 look test, J5 motion): every graphic is a full-frame transparent PNG.

Mint style uses GRAPHICS_LIBRARY/mint_canvas/mintlib.py (MC01-MC11, unchanged, imported in place).
Gym style redraws the GRAPHICS_LIBRARY gym tags (GT01-GT03) with PIL, same font/colours/sizes,
so it never writes into the library folder.

A graphic is a dict, e.g. {"type": "caption", "text": "I let *Claude* edit", "side": "right"}.
Types: caption, number, headline, checklist, tag, pill, chapter (full frame), box (orange box + label), chatbox (wall of pasted text + short reply, no words), popup (kind ai|map|doc [+label], pops when the word is said),
       gymtag, gymtitle, gymcap.  Optional for all: "t0", "t1" (seconds in the beat), "x", "y" (0-1, top-left).
"""
import os, sys

GL = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "graphics")
sys.path.insert(0, os.path.join(GL, "mint_canvas"))
import mintlib as m  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

POPPINS = os.path.join(GL, "fonts", "Poppins-Bold.ttf")
YELLOW = (0xFF, 0xD4, 0x00)
GYM_GRADE = "eq=contrast=1.08:saturation=1.15:gamma=0.97,colorbalance=rm=0.03:bm=-0.03,unsharp=5:5:0.6"  # GT04


def set_size(W, H):
    """mintlib draws in 1080p units scaled by S; vertical frames use the 1080 width as base."""
    m.S = (W / 1080) if H > W else (H / 1080)
    m._cv = None
    m._fc.clear()


def _blank(W, H):
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def _put(fr, im, x, y):
    fr.alpha_composite(im, (max(0, int(x)), max(0, int(y))))


def render(g, W, H):
    """Return a W x H RGBA image with the graphic placed. Positions default to the channel's rules."""
    set_size(W, H)
    vert = H > W
    fr = _blank(W, H)
    t = g["type"]
    gx, gy = g.get("x"), g.get("y")
    side = g.get("side", "right")
    if t == "caption":
        if vert:
            im = m.caption_img(g["text"], maxw=900, align="center", size=g.get("size", 64))
            x, y = (W - im.width) / 2, H * g.get("y", 0.70)
        else:
            im = m.caption_img(g["text"], maxw=g.get("maxw", 560), align="right" if side == "right" else "left",
                               size=g.get("size", 54))
            x = W * 0.94 - im.width if side == "right" else W * 0.06
            y = H * 0.30
        _put(fr, im, W * gx if gx is not None else x, H * gy if gy is not None and not vert else y)
    elif t == "number":
        im, o = number_card(str(g["big"]), g.get("unit", ""), g.get("label", ""))
        x = W * 0.93 - im.width + o if side == "right" else W * 0.07 - o
        _put(fr, im, W * gx - o if gx is not None else x, H * gy - o if gy is not None else (H - im.height) / 2)
    elif t == "headline":
        hl = m.headline(g["text"], size=g.get("size", 64), maxw=g.get("maxw", 1100))
        im, o = m.card_img(hl.width + m.P(80), hl.height + m.P(60), m.P(20))
        im.alpha_composite(hl, (o + m.P(40), o + m.P(30)))
        _put(fr, im, (W - im.width) / 2, H * (gy if gy is not None else 0.62) - o)
    elif t == "checklist":
        im, o = m.check_list(g.get("title", ""), g["items"], done=g.get("done"), grey=g.get("grey", False))
        x = W * 0.93 - im.width + o if side == "right" else W * 0.07 - o
        _put(fr, im, x, (H - im.height) / 2)
    elif t == "tag":
        col = {"orange": m.ORANGE, "maroon": m.MAROON, "ink": m.INK, "tan": m.TAN}.get(g.get("colour", "orange"), m.ORANGE)
        im = m.tag_img(g["text"], col, g.get("size", 26))
        _put(fr, im, W * (gx if gx is not None else 0.05), H * (gy if gy is not None else 0.07))
    elif t == "pill":
        im, o = m.pill_img(g["text"], g.get("size", 30), dot=m.ORANGE)
        _put(fr, im, W * (gx if gx is not None else 0.05) - o, H * (gy if gy is not None else 0.07) - o)
    elif t == "chapter":
        fr = m.chapter_card(g.get("part", ""), g["title"]).convert("RGBA")
    elif t == "chatbox":  # 2026-12-15: chat window, long pasted wall (grey bars, no words) then a short bland reply
        w = 700 if vert else 760
        h = 560 if vert else 560
        im, o = m.card_img(m.P(w), m.P(h), m.P(24))
        d = ImageDraw.Draw(im)
        L, T = o + m.P(36), o + m.P(34)
        d.rounded_rectangle((L, T, o + m.P(w) - m.P(36), T + m.P(285)), m.P(18), fill=m.TINT + (255,))
        import random
        rnd = random.Random(7)
        for i in range(11):
            ln = m.P(w - 72 - 40 - (0 if i < 10 else 260)) - rnd.randint(0, m.P(120))
            d.rounded_rectangle((L + m.P(20), T + m.P(20 + i * 23), L + m.P(20) + ln, T + m.P(32 + i * 23)), m.P(5), fill=m.MUTED + (255,))
        y2 = T + m.P(320)
        d.ellipse((L, y2, L + m.P(44), y2 + m.P(44)), fill=m.ORANGE + (255,))
        for i, lw in enumerate((420, 360, 200)):
            d.rounded_rectangle((L + m.P(64), y2 + m.P(6 + i * 30), L + m.P(64 + lw), y2 + m.P(20 + i * 30)), m.P(6), fill=m.TAN + (255,) if i == 2 else m.TINT + (255,))
        _put(fr, im, (W * gx - o) if gx is not None else (W - im.width) / 2, H * (gy if gy is not None else 0.16) - o)
    elif t == "popup":  # 2026-12-15: word pop-up icon (ai | map | doc), appears when the word is said
        im = _popup(g["kind"], g.get("label"), g.get("size", 190))
        _put(fr, im, W * (gx if gx is not None else 0.06), H * (gy if gy is not None else 0.58))
    elif t == "box":
        r = g["rect"]  # fractions of the output frame
        rect = (r[0] * W, r[1] * H, r[2] * W, r[3] * H)
        m.orange_box(fr, rect, g.get("label"))
    elif t in ("gymtag", "gymtitle", "gymcap"):
        _gym(fr, g, W, H)
    else:
        raise ValueError(f"unknown graphic type {t!r}")
    return fr


def _popup(kind, label, size):
    """Simple flat icon on a white rounded card (mint palette). No words except the optional label."""
    n = m.P(size)
    pad = m.P(22)
    lab = m.inter(26, "SemiBold") if label else None
    lh = m.P(44) if label else 0
    cw = n + 2 * pad
    ch = n + 2 * pad + lh
    im, o = m.card_img(cw, ch, m.P(26))
    d = ImageDraw.Draw(im)
    x0, y0 = o + pad, o + pad
    if kind == "ai":
        d.rounded_rectangle((x0, y0, x0 + n, y0 + n), m.P(34), fill=m.ORANGE + (255,))
        f = m.inter(size * 0.42, "Black") if True else None
        d.text((x0 + n / 2, y0 + n / 2), "AI", font=f, fill=(255, 255, 255, 255), anchor="mm")
        for cx, cy, r in ((0.80, 0.22, 0.07), (0.20, 0.78, 0.045)):  # sparkles
            c = (x0 + n * cx, y0 + n * cy); rr = n * r
            d.polygon([(c[0], c[1] - rr * 1.6), (c[0] + rr * 0.5, c[1] - rr * 0.5), (c[0] + rr * 1.6, c[1]),
                       (c[0] + rr * 0.5, c[1] + rr * 0.5), (c[0], c[1] + rr * 1.6), (c[0] - rr * 0.5, c[1] + rr * 0.5),
                       (c[0] - rr * 1.6, c[1]), (c[0] - rr * 0.5, c[1] - rr * 0.5)], fill=(255, 255, 255, 255))
    elif kind == "map":
        w3 = n / 3
        cols = (m.MINT, m.TINT, m.BUTTER)
        for i in range(3):
            sk = n * 0.06 * (1 if i % 2 == 0 else -1)
            d.polygon([(x0 + i * w3, y0 + n * 0.12 + sk), (x0 + (i + 1) * w3, y0 + n * 0.12 - sk),
                       (x0 + (i + 1) * w3, y0 + n * 0.88 - sk), (x0 + i * w3, y0 + n * 0.88 + sk)], fill=cols[i] + (255,), outline=m.INK + (255,))
        pts = [(x0 + n * 0.12, y0 + n * 0.72), (x0 + n * 0.38, y0 + n * 0.5), (x0 + n * 0.6, y0 + n * 0.6), (x0 + n * 0.8, y0 + n * 0.34)]
        d.line(pts, fill=m.MAROON + (255,), width=max(3, m.P(5)))
        px, py, pr = pts[-1][0], pts[-1][1], n * 0.11
        d.ellipse((px - pr, py - pr * 2.2, px + pr, py - pr * 0.2), fill=m.ORANGE + (255,))
        d.polygon([(px - pr * 0.8, py - pr * 0.9), (px + pr * 0.8, py - pr * 0.9), (px, py + pr * 0.5)], fill=m.ORANGE + (255,))
        d.ellipse((px - pr * 0.35, py - pr * 1.55, px + pr * 0.35, py - pr * 0.85), fill=(255, 255, 255, 255))
    elif kind == "doc":
        d.rounded_rectangle((x0 + n * 0.12, y0, x0 + n * 0.88, y0 + n), m.P(14), fill=m.TINT + (255,), outline=m.INK + (255,), width=max(2, m.P(3)))
        for i in range(6):
            d.rounded_rectangle((x0 + n * 0.24, y0 + n * (0.18 + i * 0.12), x0 + n * (0.76 if i != 5 else 0.5), y0 + n * (0.18 + i * 0.12) + m.P(9)), m.P(4), fill=m.MUTED + (255,))
    else:
        raise ValueError(f"unknown popup kind {kind!r}")
    if label:
        d.text((o + cw / 2, o + pad + n + m.P(30)), label, font=lab, fill=m.INK + (255,), anchor="mm")
    return im


def number_card(big, unit, label, w=400, h=300, bigsize=190):
    """MC04 as in mintlib.number_card, but scaled consistently (mintlib sizes the card in raw pixels,
    which is only right at 1080p)."""
    im, o = m.card_img(m.P(w), m.P(h), m.P(20))
    d = ImageDraw.Draw(im)
    x, y = o + m.P(36), o + m.P(36) + m.P(bigsize * 0.82)
    d.text((x, y), big, font=m.serif(bigsize), fill=m.ORANGE, anchor="ls")
    if unit:
        d.text((x + d.textlength(big, font=m.serif(bigsize)) + m.P(14), y), unit, font=m.serif(bigsize * 0.38), fill=m.INK, anchor="ls")
    d.line((x, y + m.P(28), o + m.P(w) - m.P(36), y + m.P(28)), fill=m.TAN, width=max(2, m.P(2)))
    d.text((x, y + m.P(70)), label, font=m.inter(23, "Medium"), fill=m.INK, anchor="ls")
    return im, o


def _gym(fr, g, W, H):
    vert = H > W
    d = ImageDraw.Draw(fr)
    if g["type"] == "gymtag":  # GT01 / GT05
        fs = int((44 / 1080 * W) if vert else (74 / 2160 * H))
        f = ImageFont.truetype(POPPINS, fs)
        bw = int(fs * 0.35)
        x = int(fs * 1.6)
        y = H - (int(H * 0.30) if vert else int(fs * 3.4))
        l, t, r, b = d.textbbox((x, y), g["text"], font=f)
        d.rectangle((x - bw, y - bw, x + (r - x) + bw, y + fs + bw), fill=YELLOW + (255,))
        d.text((x, y), g["text"], font=f, fill=(0, 0, 0, 255))
    elif g["type"] == "gymtitle":  # GT02
        fs = int((96 / 1080 * W) if vert else (190 / 2160 * H))
        f = ImageFont.truetype(POPPINS, fs)
        y0 = H * (0.55 if vert else 0.60)
        for i, line in enumerate(g["lines"]):
            tw = d.textlength(line, font=f)
            col = (255, 255, 255, 255) if i == 0 else tuple(g.get("accent") or YELLOW) + (255,)  # "accent": [r, g, b] from W/LOOK.md
            x, y = (W - tw) / 2, y0 + i * int(fs * 1.2)
            sh = int(fs * 0.04)
            d.text((x + sh, y + sh), line, font=f, fill=(0, 0, 0, 200))
            d.text((x, y), line, font=f, fill=col, stroke_width=int(fs * 0.07), stroke_fill=(0, 0, 0, 255))
    else:  # GT03 / GT06 key caption
        fs = int((58 / 1080 * W) if vert else (120 / 2160 * H))
        f = ImageFont.truetype(POPPINS, fs)
        yb = H * (0.73 if vert else 0.82)
        bw = int(fs * 0.3)
        for i, line in enumerate(g["lines"]):
            tw = d.textlength(line, font=f)
            x, y = (W - tw) / 2, yb + i * int(fs * 1.6)
            box = Image.new("RGBA", fr.size, (0, 0, 0, 0))
            ImageDraw.Draw(box).rectangle((x - bw, y - bw, x + tw + bw, y + fs + bw), fill=(0, 0, 0, 153))
            fr.alpha_composite(box)
            d = ImageDraw.Draw(fr)
            d.text((x, y), line, font=f, fill=(255, 255, 255, 255))


def canvas(W, H):
    set_size(W, H)
    return m.canvas_bg().resize((W, H))


def face_card_parts(W, H, label):
    """Face card geometry (right side, 12% wide, 2:3) + an RGBA overlay with border and DAY pill.
    Returns (overlay, (x, y, w, h) of the video hole)."""
    set_size(W, H)
    fw, fh = m.P(230), m.P(345)
    x, y = int(W * 0.95 - fw), int((H - fh) / 2 - m.P(20))
    ov = _blank(W, H)
    b = m.P(5)
    ImageDraw.Draw(ov).rounded_rectangle((x - b, y - b, x + fw + b, y + fh + b), m.P(26), fill=(255, 255, 255, 255))
    if label:
        pl, po = m.pill_img(label, 17, dot=m.ORANGE)
        ov.alpha_composite(pl, (int(x + fw / 2 - pl.width / 2), int(y + fh + m.P(14) - po)))
    hole = Image.new("L", (fw, fh), 0)
    ImageDraw.Draw(hole).rounded_rectangle((0, 0, fw - 1, fh - 1), m.P(22), fill=255)
    return ov, hole, (x, y, fw, fh)


def overlap(img, facebox):
    """Fraction of the face box covered by visible graphic pixels (alpha > 40). facebox in pixels."""
    if not facebox:
        return 0.0
    x0, y0, x1, y1 = [int(v) for v in facebox]
    a = img.getchannel("A").crop((x0, y0, x1, y1)).point(lambda v: 255 if v > 40 else 0)
    n = max(1, (x1 - x0) * (y1 - y0))
    return sum(1 for v in a.getdata() if v) / n
