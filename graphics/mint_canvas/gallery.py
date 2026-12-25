#!/usr/bin/env python3
"""Render a PNG preview of every MINT CANVAS graphic into previews/.
Run:  python3 gallery.py            (1080p previews)
      python3 gallery.py --face some_frame.jpg   (use a real frame for the face card)
Each preview is the graphic on the mint canvas, so you can see it the way it looks in a video."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mintlib as m
from PIL import Image, ImageDraw

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "previews")
os.makedirs(OUT, exist_ok=True)
face = None
if "--face" in sys.argv:
    face = Image.open(sys.argv[sys.argv.index("--face") + 1]).convert("RGB")


def bg():
    return m.canvas_bg().convert("RGBA")


def put(fr, img, x, y):
    fr.alpha_composite(img, (int(x), int(y)))


def save(fr, name):
    fr.convert("RGB").save(os.path.join(OUT, name + ".png"))
    print("saved", name)


# MC01 keyword caption (on A-roll it sits on the wall, never on the face)
fr = bg(); d = ImageDraw.Draw(fr); d.rectangle((0, 0, 1920, 1080), fill=(70, 96, 92, 255))
cap = m.caption_img("I let *Claude* edit my videos", maxw=620, align="right")
put(fr, cap, 1920 - cap.width - 60, 80); save(fr, "MC01_keyword_caption")

# MC02 pill / DAY badge
fr = bg(); p, o = m.pill_img("DAY 4/30", 30, dot=m.ORANGE); put(fr, p, 860 - o, 420 - o)
p2, o2 = m.pill_img("reveal at the *end*", 30); put(fr, p2, 760 - o2, 560 - o2); save(fr, "MC02_pill_day_badge")

# MC03 coloured tags (PART label, V1 / FINAL labels)
fr = bg()
for i, (t, c) in enumerate((("PART 1", m.ORANGE), ("VERSION 1", m.MAROON), ("FINAL", m.ORANGE), ("4x", m.INK))):
    tg = m.tag_img(t, c, 30); put(fr, tg, 300 + i * 360, 500)
save(fr, "MC03_tags")

# MC04 giant number card
fr = bg(); im, o = m.number_card("13", "MIN", "of raw footage", w=440, h=320); put(fr, im, 740 - o, 380 - o)
save(fr, "MC04_number_card")

# MC05 white card + serif headline
fr = bg(); im, o = m.card_img(1100, 360, 20); put(fr, im, 410 - o, 360 - o)
hl = m.headline("the first version was *boring*", 72, maxw=1000); put(fr, hl, 960 - hl.width / 2, 540 - hl.height / 2)
save(fr, "MC05_headline_card")

# MC06 checklist card (ticking) and its grey 'but...' state
fr = bg(); items = ["captions", "screen recording", "face in corner"]
a, o = m.check_list("On paper", items, done=3); put(fr, a, 420 - o, 330 - o)
b, o = m.check_list("On paper", items, done=3, grey=True); put(fr, b, 1080 - o, 330 - o)
save(fr, "MC06_checklist")

# MC07 squircle step icons (normal, active, done, alert)
fr = bg(); specs = [("bubble", m.MINT, 1, {}), ("scissors", m.PEACH, 2, {"done": True}), ("play", m.BUTTER, 3, {}),
                    ("alert", m.ROSE, 4, {"active": True, "alert": True}), ("4k", m.LAV, 5, {}),
                    ("timeline", m.MINT, None, {}), ("folder", m.PEACH, None, {}), ("comment", m.LAV, None, {"active": True})]
for i, (g, c, n, kw) in enumerate(specs):
    ic = m.squircle(170, c, g, n, **kw); put(fr, ic, 90 + (i % 4) * 450, 170 + (i // 4) * 380)
save(fr, "MC07_squircle_icons")

# MC08 chapter card
save(m.chapter_card("PART 2", "Behind the *prompt*").convert("RGBA"), "MC08_chapter_card")

# MC09 framed video tile (before / after split)
fr = bg()
for i, (lab, col) in enumerate((("VERSION 1", m.MAROON), ("FINAL", m.ORANGE))):
    tile = Image.new("RGB", (700, 394), (120, 140, 138) if i == 0 else (90, 110, 120))
    if i == 1:
        tile = m.fast_blur(tile)
    t, o = m.framed(tile, r=18, border=5); x = 160 + i * 860; put(fr, t, x - o, 300 - o)
    tg = m.tag_img(lab, col, 26); put(fr, tg, x + 350 - tg.width / 2, 720)
save(fr, "MC09_video_tiles_split")

# MC10 face card
fr = bg(); fimg = face or Image.new("RGB", (460, 690), (150, 120, 105))
fc = m.face_card(fimg); put(fr, fc, 1613 - 40, 367 - 40); save(fr, "MC10_face_card")

# MC11 orange box + label (screen recordings) and maroon strike
fr = bg(); d = ImageDraw.Draw(fr); d.rounded_rectangle((300, 250, 1300, 830), 14, fill=(250, 250, 250, 255))
m.orange_box(fr, (420, 360, 900, 470), "DAILY_DROP")
d = ImageDraw.Draw(fr); d.text((960, 690), "Chazipity", font=m.inter(48), fill=m.MUTED, anchor="mm")
m.strike(fr, 840, 700, 1080, 680); save(fr, "MC11_orange_box_and_strike")

print("done:", OUT)
