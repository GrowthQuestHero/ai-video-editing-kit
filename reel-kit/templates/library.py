"""Original animation templates for vertical videos (hooks, gym, travel, daily logs, business, outros).

Every template is plain code that writes ASS subtitle events (vector shapes,
text, motion) which ffmpeg/libass burns into the video. Nothing is copied from
any paid kit. Coordinates are in a 1080x1920 frame.

A template is a function  fn(p, th, t0, d) -> (events, sfx_cues)
  p   params (merged over the template's DEFAULTS)
  th  theme dict (styles/<theme>.json)
  t0  start time in seconds, d duration in seconds
Register new templates with @template(...) at the bottom of the file.
"""
import math

W, H = 1080, 1920
REGISTRY = {}


def template(name, group, desc, defaults, dur=3.0, theme="ai_business"):
    def deco(fn):
        REGISTRY[name] = {"fn": fn, "group": group, "desc": desc, "defaults": defaults,
                          "dur": dur, "theme": theme}
        return fn
    return deco


# --------------------------------------------------------------- helpers
def T(t):
    t = max(0.0, t)
    cs = int(round(t * 100))
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def col(h):
    h = h.lstrip("#")
    return f"&H{h[4:6]}{h[2:4]}{h[0:2]}&".upper()


def al(a):
    """alpha 0 (solid) .. 255 (invisible)"""
    return f"&H{int(a):02X}&"


def ev(a, b, text, layer=1):
    return f"Dialogue: {layer},{T(a)},{T(b)},Base,,0,0,0,,{text}"


def ms(s):
    return int(round(s * 1000))


def font(th, role):
    f = th["fonts"][role]
    return f"\\fn{f['name']}\\b{f.get('weight', 700)}"


def rrect(w, h, r):
    r = min(r, w / 2, h / 2)
    k = 0.5523 * r
    return (f"m {r:.1f} 0 l {w - r:.1f} 0 b {w - r + k:.1f} 0 {w:.1f} {r - k:.1f} {w:.1f} {r:.1f} "
            f"l {w:.1f} {h - r:.1f} b {w:.1f} {h - r + k:.1f} {w - r + k:.1f} {h:.1f} {w - r:.1f} {h:.1f} "
            f"l {r:.1f} {h:.1f} b {r - k:.1f} {h:.1f} 0 {h - r + k:.1f} 0 {h - r:.1f} "
            f"l 0 {r:.1f} b 0 {r - k:.1f} {r - k:.1f} 0 {r:.1f} 0")


def circle(rad):
    return rrect(2 * rad, 2 * rad, rad)


def shape(a, b, x, y, path, color, alpha=0, extra="", layer=1, an=5):
    return ev(a, b, f"{{\\an{an}\\pos({x:.0f},{y:.0f})\\bord0\\shad0\\c{col(color)}\\1a{al(alpha)}{extra}\\p1}}{path}",
              layer)


def text(a, b, x, y, s, th, role="title", size=90, color=None, extra="", layer=3, an=5, bord=0, bcol="#000000"):
    color = color or th["palette"]["text"]
    return ev(a, b, f"{{\\an{an}\\pos({x:.0f},{y:.0f}){font(th, role)}\\fs{size}\\c{col(color)}"
                    f"\\bord{bord}\\3c{col(bcol)}\\shad0{extra}}}{s}", layer)


POP = "\\fscx20\\fscy20\\t(0,160,0.6,\\fscx112\\fscy112)\\t(160,260,\\fscx100\\fscy100)"
SOFT_IN = "\\fscx85\\fscy85\\t(0,220,0.5,\\fscx100\\fscy100)"


def fade(i=120, o=180):
    return f"\\fad({i},{o})"


def ease_out(x):
    return 1 - (1 - x) ** 3


def fmt_num(v, decimals=0):
    return f"{v:,.{decimals}f}"


def count_events(a, b, x, y, target, th, size, color, prefix="", suffix="", count_s=1.0, start=0,
                 decimals=0, role="title", extra="", steps=24, an=5):
    out = []
    steps = max(2, min(steps, int(count_s * 30)))
    for i in range(steps):
        t1 = a + count_s * i / steps
        t2 = a + count_s * (i + 1) / steps
        v = start + (target - start) * ease_out((i + 1) / steps)
        out.append(text(t1, t2, x, y, f"{prefix}{fmt_num(v, decimals)}{suffix}", th, role, size, color, extra, an=an))
    out.append(text(a + count_s, b, x, y, f"{prefix}{fmt_num(target, decimals)}{suffix}", th, role, size, color,
                    extra + "\\fscx112\\fscy112\\t(0,140,\\fscx100\\fscy100)" + "\\fad(0,180)", an=an))
    return out


def P(th):
    return th["palette"]


# =============================================================== HOOKS
@template("hook_slam", "hooks", "Big title slams in with a screen shake and an accent bar.",
          {"line1": "I TRAINED", "line2": "30 DAYS STRAIGHT"}, 2.6, "gym_iron")
def hook_slam(p, th, t0, d):
    c = P(th)
    e, end = [], t0 + d
    shake = [(14, -8), (-12, 6), (8, 10), (-6, -4), (3, 2)]
    for i, (dx, dy) in enumerate(shake):
        a = t0 + 0.12 + i * 0.035
        e.append(text(a, a + 0.035, 540 + dx, 860 + dy, p["line1"], th, "title", 120, c["text"], bord=0))
        e.append(text(a, a + 0.035, 540 + dx, 1000 + dy, p["line2"], th, "title", 96, c["accent"]))
    e.append(text(t0, t0 + 0.12, 540, 860, p["line1"], th, "title", 120, c["text"],
                  "\\fscx190\\fscy190\\alpha&HFF&\\t(0,120,\\fscx100\\fscy100\\alpha&H00&)"))
    e.append(text(t0, t0 + 0.12, 540, 1000, p["line2"], th, "title", 96, c["accent"],
                  "\\fscx190\\fscy190\\alpha&HFF&\\t(0,120,\\fscx100\\fscy100\\alpha&H00&)"))
    a = t0 + 0.12 + len(shake) * 0.035
    e.append(text(a, end, 540, 860, p["line1"], th, "title", 120, c["text"], fade(0, 160)))
    e.append(text(a, end, 540, 1000, p["line2"], th, "title", 96, c["accent"], fade(0, 160)))
    e.append(shape(t0 + 0.2, end, 540, 1085, rrect(620, 16, 8), c["primary"], 0,
                   "\\fscx0\\t(0,260,0.5,\\fscx100)" + fade(0, 160)))
    return e, [(t0 + 0.08, "impact", -10)]


@template("hook_typewriter", "hooks", "Line types itself out with a blinking cursor and soft keys.",
          {"text": "what 1% better looks like", "label": "DAY 47 · 06:10 AM"}, 3.2, "daily_log")
def hook_typewriter(p, th, t0, d):
    c = P(th)
    s = p["text"]
    e, cues = [], []
    per = min(0.06, 1.6 / max(1, len(s)))
    e.append(text(t0, t0 + d, 540, 820, p["label"], th, "mono", 40, c["primary"], fade(150, 150)))
    for i in range(1, len(s) + 1):
        a = t0 + 0.2 + (i - 1) * per
        b = a + per if i < len(s) else t0 + d
        e.append(text(a, b, 140, 960, s[:i] + "▌" * (i < len(s)), th, "mono", 76, c["text"], an=4, bord=5,
                      bcol=c["dark"],
                      extra=fade(0, 180) if i == len(s) else ""))
        if s[i - 1] != " " and i % 2:
            cues.append((a, "tick", -20))
    # blinking cursor after typing
    t = t0 + 0.2 + len(s) * per
    on = True
    while t < t0 + d - 0.2:
        if on:
            approx_w = len(s) * 46
            e.append(text(t, t + 0.4, 140 + approx_w + 10, 960, "▌", th, "mono", 76, c["accent"], an=4))
        on = not on
        t += 0.4
    return e, cues


@template("hook_split", "hooks", "Two lines slide in from opposite sides and lock together.",
          {"left": "NO GYM?", "right": "NO EXCUSES."}, 2.4, "gym_iron")
def hook_split(p, th, t0, d):
    c = P(th)
    end = t0 + d
    e = [
        text(t0, end, 540, 880, p["left"], th, "title", 118, c["text"],
             "\\move(-400,880,540,880,0,260)" + fade(0, 160)),
        text(t0 + 0.12, end, 540, 1020, p["right"], th, "title", 118, c["accent"],
             "\\move(1480,1020,540,1020,0,260)" + fade(0, 160)),
        shape(t0 + 0.3, end, 540, 950, rrect(8, 260, 4), c["primary"], 0,
              "\\fscy0\\t(0,200,\\fscy100)" + fade(0, 160)),
    ]
    return e, [(t0 - 0.05, "swipe", -14), (t0 + 0.07, "swipe", -16)]


@template("big_word", "hooks", "One giant word with a marker block wiping in behind it.",
          {"word": "DISCIPLINE", "sub": "beats motivation"}, 2.4, "nepal_sunrise")
def big_word(p, th, t0, d):
    c = P(th)
    end = t0 + d
    size = int(min(200, 1700 / max(4, len(p["word"]))))
    bw = int(len(p["word"]) * size * 0.66) + 60
    e = [
        shape(t0, end, 540 - bw / 2, 960 - size * 0.55, rrect(bw, size * 1.1, 14), c["primary"], 0,
              f"\\clip(0,0,{540 - bw // 2},1920)\\t(0,260,0.6,\\clip(0,0,1080,1920))" + fade(0, 160), an=7),
        text(t0 + 0.15, end, 540, 960, p["word"], th, "title", size, c["text"], SOFT_IN + fade(80, 160)),
        text(t0 + 0.45, end, 540, 960 + size * 0.85, p["sub"], th, "body", 56, c["accent"], fade(180, 160)),
    ]
    return e, [(t0, "swipe", -14), (t0 + 0.15, "pop", -16)]


@template("question_pop", "hooks", "A question card pops with a bouncing question-mark badge.",
          {"q": "Would you do this every single day?"}, 3.0, "clean_minimal")
def question_pop(p, th, t0, d):
    c = P(th)
    end = t0 + d
    e = [
        shape(t0, end, 540, 940, rrect(860, 300, 40), c["card"], 0, POP + fade(0, 160)),
        text(t0 + 0.12, end, 540, 960, p["q"], th, "body", 58, c["card_text"],
             "\\q0" + fade(100, 160) + "\\fsp0", layer=4),
        shape(t0 + 0.2, end, 540, 790, circle(70), c["accent"], 0, POP + fade(0, 160), layer=5),
        text(t0 + 0.2, end, 540, 790, "?", th, "title", 110, "#FFFFFF", POP + fade(0, 160), layer=6),
    ]
    return e, [(t0, "pop", -14), (t0 + 0.2, "pop", -12)]


@template("focus_box", "hooks", "Draws a selection box around something with a small label tag.",
          {"x": 540, "y": 700, "w": 560, "h": 420, "label": "LOOK AT THIS"}, 2.6, "ai_business")
def focus_box(p, th, t0, d):
    c = P(th)
    end = t0 + d
    x, y, w, h = p["x"], p["y"], p["w"], p["h"]
    L, R, Tp, B = x - w / 2, x + w / 2, y - h / 2, y + h / 2
    th_ = 10
    e = [
        shape(t0, end, L, Tp, f"m 0 0 l {w} 0 {w} {th_} 0 {th_}", c["accent"], 0,
              f"\\clip({L:.0f},0,{L:.0f},1920)\\t(0,180,\\clip({L:.0f},0,{R:.0f},1920))" + fade(0, 150), an=7),
        shape(t0 + 0.12, end, R - th_, Tp, f"m 0 0 l {th_} 0 {th_} {h} 0 {h}", c["accent"], 0,
              f"\\clip(0,{Tp:.0f},1080,{Tp:.0f})\\t(0,180,\\clip(0,{Tp:.0f},1080,{B:.0f}))" + fade(0, 150), an=7),
        shape(t0 + 0.24, end, L, B - th_, f"m 0 0 l {w} 0 {w} {th_} 0 {th_}", c["accent"], 0,
              f"\\clip({R:.0f},0,{R:.0f},1920)\\t(0,180,\\clip({L:.0f},0,{R:.0f},1920))" + fade(0, 150), an=7),
        shape(t0 + 0.36, end, L, Tp, f"m 0 0 l {th_} 0 {th_} {h} 0 {h}", c["accent"], 0,
              f"\\clip(0,{B:.0f},1080,{B:.0f})\\t(0,180,\\clip(0,{Tp:.0f},1080,{B:.0f}))" + fade(0, 150), an=7),
        shape(t0 + 0.5, end, L + 150, Tp - 40, rrect(300, 64, 12), c["accent"], 0, POP + fade(0, 150)),
        text(t0 + 0.5, end, L + 150, Tp - 40, p["label"], th, "body", 34, c["dark"], POP + fade(0, 150), layer=4),
    ]
    return e, [(t0, "swipe", -18), (t0 + 0.5, "pop", -16)]


# =========================================================== DAILY LOGS
@template("day_stamp", "daily_log", "DAY number rolls up fast, then stamps with a ring.",
          {"day": 47, "of": 365, "tag": "1% BETTER"}, 2.6, "daily_log")
def day_stamp(p, th, t0, d):
    c = P(th)
    end = t0 + d
    e = [shape(t0, end, 540, 900, circle(230), c["card"], 0, POP + fade(0, 160)),
         shape(t0 + 0.05, end, 540, 900, circle(230), c["primary"], 0,
               "\\bord0\\1a&HFF&\\3c" + col(c["primary"]) + "\\bord10" + POP + fade(0, 160), layer=2),
         text(t0 + 0.1, end, 540, 790, "DAY", th, "mono", 56, c["primary"], fade(100, 160))]
    e += count_events(t0 + 0.1, end, 540, 900, p["day"], th, 170, c["card_text"], count_s=0.7, role="title")
    e.append(text(t0 + 0.6, end, 540, 1020, f"OF {p['of']}", th, "mono", 40, c["primary"], fade(120, 160)))
    e.append(text(t0 + 0.8, end, 540, 1200, p["tag"], th, "title", 64, c["primary"],
                  "\\move(540,1240,540,1200,0,200)" + fade(150, 160)))
    return e, [(t0, "pop", -14), (t0 + 0.8, "impact", -18)]


@template("rec_timestamp", "daily_log", "Camera-style REC dot with date and time in the corner.",
          {"date": "SAT 28 NOV 2026", "time": "06:12 AM", "place": "KATHMANDU"}, 3.0, "daily_log")
def rec_timestamp(p, th, t0, d):
    c = P(th)
    end = t0 + d
    e = [shape(t0, end, 60, 150, rrect(560, 150, 18), "#000000", 140, fade(150, 150), an=7, layer=1)]
    t, on = t0, True
    while t < end:
        if on:
            e.append(shape(t, min(end, t + 0.5), 100, 195, circle(14), "#FF3B30", 0, an=5, layer=2))
        on = not on
        t += 0.5
    e += [text(t0, end, 130, 195, "REC", th, "mono", 38, "#FFFFFF", fade(150, 150), an=4),
          text(t0, end, 250, 195, p["time"], th, "mono", 38, "#FFFFFF", fade(150, 150), an=4),
          text(t0, end, 90, 250, f"{p['date']} · {p['place']}", th, "mono", 28, "#DDDDDD", fade(150, 150), an=4)]
    return e, [(t0, "tick", -18)]


@template("progress_1pct", "daily_log", "Year progress bar fills to today and counts the percent.",
          {"label": "1% BETTER EVERY DAY", "day": 47, "of": 365}, 3.0, "daily_log")
def progress_1pct(p, th, t0, d):
    c = P(th)
    end = t0 + d
    frac = p["day"] / p["of"]
    bw = 820
    x0 = 540 - bw / 2
    e = [shape(t0, end, 540, 960, rrect(900, 300, 36), c["card"], 0, SOFT_IN + fade(120, 160)),
         text(t0 + 0.1, end, x0, 880, p["label"], th, "title", 46, c["card_text"], fade(120, 160), an=4),
         shape(t0 + 0.1, end, x0, 960, rrect(bw, 44, 22), c["accent"], 160, fade(120, 160), an=4, layer=2),
         shape(t0 + 0.2, end, x0, 960, rrect(max(44, bw * frac), 44, 22), c["primary"], 0,
               "\\fscx0\\t(0,1000,0.5,\\fscx100)" + fade(0, 160), an=4, layer=3)]
    e += count_events(t0 + 0.2, end, 540 + bw / 2, 1050, frac * 100, th, 54, c["primary"], suffix="%",
                      count_s=1.0, decimals=1, role="mono", an=6)
    e.append(text(t0 + 0.2, end, x0, 1050, f"day {p['day']} / {p['of']}", th, "mono", 36, c["card_text"],
                  fade(120, 160), an=4))
    return e, [(t0 + 0.2, "riser", -24), (t0 + 1.2, "ding", -18)]


@template("checklist", "daily_log", "Today's tasks appear and get ticked off one by one.",
          {"title": "TODAY", "items": ["Gym at 6 AM", "Edit 1 reel", "Read 10 pages"]}, 3.6, "daily_log")
def checklist(p, th, t0, d):
    c = P(th)
    end = t0 + d
    n = len(p["items"])
    h = 170 + n * 120
    top = 960 - h / 2
    e = [shape(t0, end, 540, 960, rrect(860, h, 40), c["card"], 0, SOFT_IN + fade(120, 160)),
         text(t0 + 0.05, end, 160, top + 80, p["title"], th, "title", 58, c["primary"], fade(120, 160), an=4)]
    cues = [(t0, "swipe", -18)]
    check = "m 0 22 l 14 36 l 40 8 l 48 16 l 14 50 l -8 30"
    for i, item in enumerate(p["items"]):
        y = top + 190 + i * 120
        a = t0 + 0.3 + i * 0.25
        tick_at = t0 + 1.2 + i * 0.45
        e.append(shape(a, end, 190, y, rrect(64, 64, 14), c["primary"], 0,
                       "\\1a&HFF&\\3c" + col(c["primary"]) + "\\bord5" + fade(120, 160), layer=2))
        e.append(text(a, end, 260, y, item, th, "body", 50, c["card_text"],
                      "\\move(300,%d,260,%d,0,200)" % (y, y) + fade(120, 160), an=4))
        e.append(shape(tick_at, end, 192, y + 2, check, c["primary"], 0, POP + fade(0, 160), layer=4))
        e.append(shape(tick_at + 0.1, end, 260, y, f"m 0 0 l {len(item) * 25} 0 {len(item) * 25} 5 0 5",
                       c["card_text"], 60, "\\fscx0\\t(0,200,\\fscx100)" + fade(0, 160), an=4, layer=5))
        cues.append((tick_at, "pop", -14))
    cues.append((t0 + 1.2 + n * 0.45, "ding", -20))
    return e, cues


@template("day_timeline", "daily_log", "Morning-to-night timeline; dots light up as the day moves.",
          {"stops": ["5:30 WAKE", "6:00 GYM", "1:00 WORK", "9:00 LOG"], "active": 2}, 3.4, "daily_log")
def day_timeline(p, th, t0, d):
    c = P(th)
    end = t0 + d
    n = len(p["stops"])
    x0, x1, y = 170, 910, 960
    e = [shape(t0, end, 540, y, rrect(940, 360, 40), c["card"], 0, SOFT_IN + fade(120, 160)),
         shape(t0 + 0.1, end, x0, y, f"m 0 0 l {x1 - x0} 0 {x1 - x0} 8 0 8", c["accent"], 0,
               f"\\clip({x0},0,{x0},1920)\\t(0,600,\\clip({x0},0,{x1},1920))" + fade(0, 160), an=4, layer=2)]
    cues = []
    for i, s in enumerate(p["stops"]):
        x = x0 + (x1 - x0) * i / max(1, n - 1)
        a = t0 + 0.2 + i * 0.3
        on = i <= p["active"]
        e.append(shape(a, end, x, y, circle(26), c["primary"] if on else c["accent"], 0, POP + fade(0, 160), layer=3))
        t, l = s.split(" ", 1) if " " in s else (s, "")
        e.append(text(a, end, x, y - 80, t, th, "mono", 34, c["card_text"], fade(120, 160)))
        e.append(text(a, end, x, y + 80, l, th, "title", 34, c["primary"] if on else c["card_text"], fade(120, 160)))
        cues.append((a, "tick", -18))
    ax = x0 + (x1 - x0) * p["active"] / max(1, n - 1)
    e.append(shape(t0 + 1.4, end, ax, y, circle(44), c["primary"], 120,
                   "\\t(0,600,\\fscx140\\fscy140\\1a&HFF&)", layer=2))
    e.append(text(t0 + 1.4, end, ax, y - 140, "NOW", th, "title", 36, c["primary"], POP + fade(0, 160)))
    return e, cues


@template("energy_meter", "daily_log", "Five-segment energy / mood meter that fills up.",
          {"label": "ENERGY TODAY", "level": 4}, 2.8, "nepal_sunrise")
def energy_meter(p, th, t0, d):
    c = P(th)
    end = t0 + d
    e = [shape(t0, end, 540, 960, rrect(820, 420, 40), c["card"], 0, SOFT_IN + fade(120, 160)),
         text(t0 + 0.05, end, 540, 810, p["label"], th, "title", 54, c["card_text"], fade(120, 160))]
    cues = []
    for i in range(5):
        x = 540 + (i - 2) * 140
        on = i < p["level"]
        a = t0 + 0.3 + i * 0.15
        e.append(shape(a, end, x, 1040, rrect(110, 90 + i * 14, 16), c["primary"] if on else c["accent"],
                       0 if on else 170, "\\fscy0\\t(0,160,\\fscy100)" + fade(0, 160), an=2))
        if on:
            cues.append((a, "tick", -16))
    e.append(text(t0 + 1.2, end, 540, 1110, f"{p['level']}/5", th, "mono", 44, c["primary"], POP + fade(0, 160)))
    return e, cues


# ================================================================== GYM
@template("rep_counter", "gym", "Huge rep number ticks up with a pop on every rep.",
          {"reps": 8, "rep_s": 0.35, "label": "REPS"}, 3.6, "gym_iron")
def rep_counter(p, th, t0, d):
    c = P(th)
    end = t0 + d
    e = [text(t0, end, 820, 1320, p["label"], th, "title", 52, c["accent"], fade(120, 160))]
    cues = []
    for r in range(1, p["reps"] + 1):
        a = t0 + (r - 1) * p["rep_s"]
        b = a + p["rep_s"] if r < p["reps"] else end
        last = r == p["reps"]
        e.append(text(a, b, 820, 1180, str(r), th, "title", 260, c["accent"] if last else c["text"],
                      "\\fscx135\\fscy135\\t(0,120,\\fscx100\\fscy100)" + (fade(0, 160) if last else ""),
                      bord=6, bcol=c["dark"]))
        cues.append((a, "impact" if last else "tick", -12 if last else -14))
    return e, cues


@template("set_tracker", "gym", "SET x / y with blocks that fill set by set.",
          {"set": 3, "of": 4, "exercise": "BENCH PRESS"}, 2.8, "gym_iron")
def set_tracker(p, th, t0, d):
    c = P(th)
    end = t0 + d
    e = [shape(t0, end, 80, 1500, rrect(600, 220, 24), c["dark"], 60, "\\move(-640,1500,80,1500,0,240)" + fade(0, 160),
               an=7),
         text(t0 + 0.05, end, 110, 1550, p["exercise"], th, "body", 40, c["accent"],
              "\\move(-610,1550,110,1550,0,240)" + fade(0, 160), an=4),
         text(t0 + 0.05, end, 110, 1625, f"SET {p['set']} / {p['of']}", th, "title", 70, c["text"],
              "\\move(-610,1625,110,1625,0,240)" + fade(0, 160), an=4)]
    cues = [(t0, "swipe", -16)]
    for i in range(p["of"]):
        a = t0 + 0.35 + i * 0.18
        on = i < p["set"]
        e.append(shape(a, end, 440 + i * 56, 1625, rrect(42, 70, 8), c["primary"] if on else "#555555", 0,
                       POP + fade(0, 160), layer=3))
        cues.append((a, "tick", -18))
    return e, cues


@template("pr_burst", "gym", "NEW PR badge with burst lines shooting out and a heavy hit.",
          {"title": "NEW PR", "value": "100 KG"}, 2.6, "gym_iron")
def pr_burst(p, th, t0, d):
    c = P(th)
    end = t0 + d
    cx, cy = 540, 900
    e = []
    for i in range(14):
        ang = 2 * math.pi * i / 14
        x1, y1 = cx + math.cos(ang) * 180, cy + math.sin(ang) * 180
        x2, y2 = cx + math.cos(ang) * 420, cy + math.sin(ang) * 420
        e.append(ev(t0 + 0.05, t0 + 0.6,
                    f"{{\\an5\\move({x1:.0f},{y1:.0f},{x2:.0f},{y2:.0f},0,450)\\frz{-math.degrees(ang):.1f}"
                    f"\\bord0\\shad0\\c{col(c['accent'])}\\fad(0,250)\\p1}}m 0 0 l 90 0 90 12 0 12", 1))
    e += [shape(t0, end, cx, cy, circle(210), c["primary"], 0, POP + fade(0, 180), layer=2),
          text(t0 + 0.08, end, cx, cy - 40, p["title"], th, "title", 104, c["text"], POP + fade(0, 180)),
          text(t0 + 0.25, end, cx, cy + 70, p["value"], th, "title", 70, c["accent"], POP + fade(0, 180))]
    return e, [(t0, "impact", -8), (t0 + 0.25, "pop", -14)]


@template("weight_plate", "gym", "Plate-shaped tag spins in with the weight on it.",
          {"kg": "60", "unit": "KG", "x": 820, "y": 520}, 2.6, "gym_iron")
def weight_plate(p, th, t0, d):
    c = P(th)
    end = t0 + d
    x, y = p["x"], p["y"]
    spin = "\\frz-200\\fscx30\\fscy30\\t(0,320,0.5,\\frz0\\fscx100\\fscy100)"
    return [shape(t0, end, x, y, circle(150), c["dark"], 0, spin + fade(0, 160), layer=1),
            shape(t0, end, x, y, circle(150), c["primary"], 0,
                  "\\1a&HFF&\\3c" + col(c["primary"]) + "\\bord12" + spin + fade(0, 160), layer=2),
            shape(t0, end, x, y, circle(26), "#888888", 0, spin + fade(0, 160), layer=3),
            text(t0 + 0.2, end, x, y - 70, p["kg"], th, "title", 96, c["text"], POP + fade(0, 160), layer=4),
            text(t0 + 0.25, end, x, y + 80, p["unit"], th, "title", 44, c["accent"], POP + fade(0, 160), layer=4)], \
        [(t0, "whoosh", -16), (t0 + 0.32, "tick", -12)]


@template("rest_timer", "gym", "Rest countdown with a shrinking bar; turns red at the end.",
          {"seconds": 30, "label": "REST"}, 3.0, "gym_iron")
def rest_timer(p, th, t0, d):
    c = P(th)
    end = t0 + d
    e = [text(t0, end, 540, 1360, p["label"], th, "title", 50, c["accent"], fade(120, 160)),
         shape(t0, end, 240, 1560, rrect(600, 26, 13), "#444444", 0, fade(120, 160), an=4),
         shape(t0, end, 240, 1560, rrect(600, 26, 13), c["primary"], 0,
               f"\\t(0,{ms(d)},\\fscx4)" + fade(120, 160), an=4, layer=2)]
    steps = 12
    cues = []
    for i in range(steps):
        a = t0 + d * i / steps
        b = t0 + d * (i + 1) / steps
        left = p["seconds"] * (1 - i / steps)
        warn = i >= steps - 3
        e.append(text(a, b, 540, 1460, f"00:{int(round(left)):02d}", th, "mono", 130,
                      c["primary"] if warn else c["text"], "", bord=5, bcol=c["dark"]))
        if warn:
            cues.append((a, "tick", -12))
    cues.append((end - 0.1, "ding", -14))
    return e, cues


@template("heartbeat", "gym", "Heart-rate line draws across the screen with a BPM count.",
          {"bpm": 156, "label": "BPM"}, 2.8, "gym_iron")
def heartbeat(p, th, t0, d):
    c = P(th)
    end = t0 + d
    pts = [(0, 0), (180, 0), (220, -40), (260, 0), (300, 0), (330, 60), (370, -200), (410, 110), (450, 0),
           (520, 0), (560, -30), (600, 0), (900, 0)]
    path = "m " + " l ".join(f"{x} {y}" for x, y in pts) + " l " + " ".join(
        f"{x} {y + 9}" for x, y in reversed(pts))
    e = [shape(t0, end, 90, 1300, path, c["primary"], 0,
               "\\clip(0,0,90,1920)\\t(0,900,\\clip(0,0,1000,1920))" + fade(0, 160), an=4, layer=2)]
    e += count_events(t0 + 0.4, end, 820, 1460, p["bpm"], th, 110, c["text"], count_s=0.8, start=72, an=6)
    e.append(text(t0 + 0.4, end, 840, 1460, p["label"], th, "title", 44, c["accent"], fade(120, 160), an=4))
    return e, [(t0 + 0.3, "tick", -12), (t0 + 0.5, "tick", -14)]


# =============================================================== TRAVEL
PIN = ("m 40 0 b 62 0 80 18 80 40 b 80 66 40 110 40 110 b 40 110 0 66 0 40 b 0 18 18 0 40 0")


@template("location_pin", "travel", "Map pin drops and bounces; place name slides in under it.",
          {"place": "KATHMANDU", "country": "NEPAL", "coords": "27.71° N, 85.32° E"}, 3.0, "travel_postcard")
def location_pin(p, th, t0, d):
    c = P(th)
    end = t0 + d
    e = [shape(t0, end, 540, 700, PIN, c["primary"], 0,
               "\\move(540,300,540,720,0,260)\\t(260,340,\\fscy82\\fscx112)\\t(340,440,\\fscy100\\fscx100)"
               + fade(0, 160), an=2, layer=2),
         shape(t0, end, 540, 655, circle(16), "#FFFFFF", 0, "\\move(540,255,540,675,0,260)" + fade(0, 160),
               layer=3),
         shape(t0 + 0.26, end, 540, 728, rrect(90, 18, 9), "#000000", 180, POP + fade(0, 160), layer=1),
         shape(t0 + 0.35, end, 540, 900, rrect(720, 210, 30), c["card"], 0, SOFT_IN + fade(120, 160)),
         text(t0 + 0.4, end, 540, 880, p["place"], th, "title", 86, c["card_text"], fade(150, 160)),
         text(t0 + 0.5, end, 540, 960, f"{p['country']}  ·  {p['coords']}", th, "body", 34, c["primary"],
              fade(150, 160))]
    return e, [(t0, "whoosh", -16), (t0 + 0.26, "pop", -12)]


@template("route_line", "travel", "Dotted route draws from A to B with a distance count-up.",
          {"a": "POKHARA", "b": "KATHMANDU", "km": 200, "mode": "BY BUS"}, 3.4, "nepal_sunrise")
def route_line(p, th, t0, d):
    c = P(th)
    end = t0 + d
    ax, ay, bx, by = 200, 1100, 880, 760
    e = [shape(t0, end, 540, 940, rrect(960, 640, 40), c["card"], 0, SOFT_IN + fade(120, 160))]
    dots = []
    n = 22
    for i in range(n + 1):
        x = ax + (bx - ax) * i / n
        y = ay + (by - ay) * i / n - math.sin(math.pi * i / n) * 120
        dots.append(f"m {x - 7:.0f} {y - 7:.0f} l {x + 7:.0f} {y - 7:.0f} {x + 7:.0f} {y + 7:.0f} {x - 7:.0f} {y + 7:.0f}")
    e.append(ev(t0 + 0.3, end, f"{{\\an7\\pos(0,0)\\bord0\\shad0\\c{col(c['primary'])}"
                               f"\\clip(0,0,{ax},1920)\\t(0,1100,\\clip(0,0,{bx + 20},1920)){fade(0, 160)}\\p1}}"
                + " ".join(dots), 2))
    for (x, y, name, at) in [(ax, ay, p["a"], t0 + 0.2), (bx, by, p["b"], t0 + 1.4)]:
        e.append(shape(at, end, x, y, circle(24), c["accent"], 0, POP + fade(0, 160), layer=3))
        e.append(text(at, end, x, y + 60, name, th, "title", 44, c["card_text"], fade(120, 160)))
    e += count_events(t0 + 0.3, end, 540, 1180, p["km"], th, 84, c["primary"], suffix=" KM", count_s=1.1)
    e.append(text(t0 + 0.5, end, 540, 1250, p["mode"], th, "body", 34, c["card_text"], fade(150, 160)))
    return e, [(t0 + 0.2, "pop", -16), (t0 + 0.3, "riser", -26), (t0 + 1.4, "pop", -12)]


@template("passport_stamp", "travel", "Rotated passport stamp slams onto the frame.",
          {"top": "ARRIVED", "mid": "CHINA", "date": "14 NOV 2026"}, 2.6, "travel_postcard")
def passport_stamp(p, th, t0, d):
    c = P(th)
    end = t0 + d
    rot = "\\frz12"
    slam = rot + "\\fscx170\\fscy170\\1a&HFF&\\t(0,140,\\fscx100\\fscy100\\1a&H30&)"
    out = "\\fad(0,200)"
    stamp = col(c["primary"])
    e = [ev(t0, end, f"{{\\an5\\pos(540,940)\\bord8\\3c{stamp}\\shad0\\1a&HFF&{rot}"
                     f"\\fscx170\\fscy170\\t(0,140,\\fscx100\\fscy100){out}\\p1}}{rrect(640, 380, 40)}", 2),
         ev(t0, end, f"{{\\an5\\pos(540,940)\\bord4\\3c{stamp}\\shad0\\1a&HFF&{rot}"
                     f"\\fscx170\\fscy170\\t(0,140,\\fscx100\\fscy100){out}\\p1}}{rrect(600, 340, 30)}", 2),
         ev(t0, end, f"{{\\an5\\pos(540,850){font(th, 'mono')}\\fs46\\c{stamp}\\bord0\\shad0{slam}{out}}}{p['top']}", 3),
         ev(t0, end, f"{{\\an5\\pos(540,950){font(th, 'title')}\\fs120\\c{stamp}\\bord0\\shad0{slam}{out}}}{p['mid']}", 3),
         ev(t0, end, f"{{\\an5\\pos(540,1050){font(th, 'mono')}\\fs42\\c{stamp}\\bord0\\shad0{slam}{out}}}{p['date']}", 3)]
    return e, [(t0 + 0.12, "impact", -10)]


@template("postcard_title", "travel", "Postcard-style frame: 'Greetings from' + big place name.",
          {"pre": "greetings from", "place": "POKHARA", "sub": "day 3 of the trip"}, 3.0, "travel_postcard")
def postcard_title(p, th, t0, d):
    c = P(th)
    end = t0 + d
    tilt = "\\frz-3"
    e = [shape(t0, end, 540, 960, rrect(900, 560, 18), c["card"], 0, tilt + SOFT_IN + fade(150, 180)),
         ev(t0 + 0.05, end, f"{{\\an5\\pos(540,960)\\bord5\\3c{col(c['primary'])}\\1a&HFF&\\shad0{tilt}"
                            f"{SOFT_IN}{fade(150, 180)}\\p1}}{rrect(840, 500, 12)}", 2),
         text(t0 + 0.2, end, 540, 820, p["pre"], th, "script", 64, c["primary"], tilt + fade(200, 180)),
         text(t0 + 0.35, end, 540, 960, p["place"], th, "title", 150, c["accent"],
              tilt + "\\fsp10\\t(0,400,\\fsp0)" + fade(200, 180)),
         text(t0 + 0.55, end, 540, 1100, p["sub"], th, "body", 40, c["card_text"], tilt + fade(200, 180))]
    return e, [(t0, "swipe", -16), (t0 + 0.35, "ding", -22)]


@template("travel_stats", "travel", "Three trip stats count up side by side.",
          {"stats": [["12,480", "STEPS"], ["3", "CITIES"], ["41", "PHOTOS"]]}, 3.0, "travel_postcard")
def travel_stats(p, th, t0, d):
    c = P(th)
    end = t0 + d
    e = [shape(t0, end, 540, 960, rrect(980, 330, 36), c["card"], 0, SOFT_IN + fade(120, 160))]
    cues = []
    for i, (val, lab) in enumerate(p["stats"]):
        x = 540 + (i - 1) * 320
        a = t0 + 0.2 + i * 0.2
        target = float(str(val).replace(",", ""))
        e += count_events(a, end, x, 930, target, th, 84, c["primary"], count_s=0.8)
        e.append(text(a, end, x, 1030, lab, th, "body", 36, c["card_text"], fade(150, 160)))
        if i:
            e.append(shape(t0 + 0.2, end, x - 160, 960, rrect(4, 200, 2), c["accent"], 0, fade(150, 160)))
        cues.append((a, "tick", -16))
    return e, cues


@template("chapter_card", "travel", "Full-screen chapter card for a new part of the trip or day.",
          {"num": "02", "title": "The Bead Market", "sub": "Yiwu, China"}, 2.8, "nepal_sunrise")
def chapter_card(p, th, t0, d):
    c = P(th)
    end = t0 + d
    e = [shape(t0, end, 0, 0, f"m 0 0 l {W} 0 {W} {H} 0 {H}", c["bg2"], 0,
               f"\\clip(0,0,0,{H})\\t(0,280,0.5,\\clip(0,0,{W},{H}))" + fade(0, 220), an=7, layer=1),
         text(t0 + 0.25, end, 540, 780, f"CHAPTER {p['num']}", th, "mono", 46, c["accent"], fade(150, 200)),
         shape(t0 + 0.3, end, 540, 840, rrect(120, 6, 3), c["accent"], 0, "\\fscx0\\t(0,300,\\fscx100)" + fade(0, 200)),
         text(t0 + 0.35, end, 540, 960, p["title"], th, "script", 110, c["text"],
              "\\move(540,1000,540,960,0,350)" + fade(250, 200)),
         text(t0 + 0.55, end, 540, 1080, p["sub"], th, "body", 44, c["accent"], fade(200, 200))]
    return e, [(t0, "whoosh", -14)]


# ===================================================== AI x BUSINESS
UP = "m 30 0 l 60 36 l 42 36 l 42 80 l 18 80 l 18 36 l 0 36"


@template("stat_count", "business", "Big stat counts up with an up-arrow and a label.",
          {"value": 312, "prefix": "+", "suffix": "%", "label": "views this month"}, 2.8, "ai_business")
def stat_count(p, th, t0, d):
    c = P(th)
    end = t0 + d
    e = count_events(t0, end, 560, 930, p["value"], th, 200, c["accent"], p["prefix"], p["suffix"], 1.1)
    e += [shape(t0 + 0.2, end, 540 - 330, 930, UP, c["accent"], 0,
                "\\move(210,1000,210,930,0,400)" + fade(200, 160), layer=2),
          text(t0 + 0.3, end, 540, 1080, p["label"], th, "body", 54, c["text"], fade(200, 160))]
    return e, [(t0, "riser", -24), (t0 + 1.1, "ding", -16)]


@template("bar_compare", "business", "Before/after bars grow side by side with values.",
          {"a_label": "BEFORE", "a": 1200, "b_label": "AFTER", "b": 9800, "unit": "views"}, 3.2, "ai_business")
def bar_compare(p, th, t0, d):
    c = P(th)
    end = t0 + d
    e = [shape(t0, end, 540, 960, rrect(840, 820, 40), c["card"], 0, SOFT_IN + fade(120, 160))]
    mx = max(p["a"], p["b"])
    cues = []
    for i, (lab, v) in enumerate([(p["a_label"], p["a"]), (p["b_label"], p["b"])]):
        x = 380 + i * 320
        h = 520 * v / mx
        a = t0 + 0.2 + i * 0.35
        colr = c["accent"] if i else "#7A869A"
        e.append(shape(a, end, x, 1250, rrect(180, h, 18), colr, 0,
                       "\\fscy0\\t(0,700,0.5,\\fscy100)" + fade(0, 160), an=2, layer=2))
        e += count_events(a, end, x, 1250 - h - 50, v, th, 56, c["text"], count_s=0.7)
        e.append(text(a, end, x, 1300, lab, th, "body", 38, c["text"], fade(120, 160)))
        cues.append((a, "riser", -28))
    e.append(text(t0 + 1.2, end, 540, 650, p["unit"].upper(), th, "mono", 36, c["accent"], fade(150, 160)))
    return e, cues


@template("numbered_steps", "business", "Numbered steps slide in one after another.",
          {"title": "MY 3-STEP SYSTEM", "steps": ["Film every day", "Cut the dead air", "Post before 9 AM"]},
          3.8, "ai_business")
def numbered_steps(p, th, t0, d):
    c = P(th)
    end = t0 + d
    e = [text(t0, end, 540, 640, p["title"], th, "title", 64, c["text"], fade(150, 160))]
    cues = []
    for i, s in enumerate(p["steps"]):
        y = 800 + i * 210
        a = t0 + 0.3 + i * 0.45
        mv = f"\\move(1400,{y},540,{y},0,280)"
        e.append(ev(a, end, f"{{\\an5{mv}\\bord0\\shad0\\c{col(c['card'])}{fade(0, 160)}\\p1}}{rrect(860, 170, 28)}", 1))
        e.append(ev(a, end, f"{{\\an5\\move({1400 - 340},{y},{200},{y},0,280)\\bord0\\shad0\\c{col(c['accent'])}"
                            f"{fade(0, 160)}\\p1}}{circle(52)}", 2))
        e.append(ev(a, end, f"{{\\an5\\move({1400 - 340},{y},{200},{y},0,280){font(th, 'title')}\\fs60"
                            f"\\c{col(c['dark'])}\\bord0\\shad0{fade(0, 160)}}}{i + 1}", 3))
        e.append(ev(a, end, f"{{\\an4\\move({1400 - 260},{y},{280},{y},0,280){font(th, 'body')}\\fs50"
                            f"\\c{col(c['text'])}\\bord0\\shad0{fade(0, 160)}}}{s}", 3))
        cues.append((a - 0.08, "swipe", -16))
    return e, cues


@template("strike_swap", "business", "Old idea gets struck through; new idea pops in.",
          {"old": "Post when inspired", "new": "Post every day"}, 3.0, "clean_minimal")
def strike_swap(p, th, t0, d):
    c = P(th)
    end = t0 + d
    wlen = len(p["old"]) * 30 + 40
    e = [text(t0, end, 540, 860, p["old"], th, "body", 64, c["card_text"] if "card_text" in c else c["text"],
              "\\t(700,900,\\1a&H90&)" + fade(150, 160)),
         shape(t0 + 0.5, end, 540, 860, rrect(wlen, 12, 6), c["accent"], 0,
               "\\fscx0\\t(0,220,\\fscx100)" + fade(0, 160), layer=4),
         text(t0 + 1.0, end, 540, 1010, p["new"], th, "title", 90, c["primary"], POP + fade(0, 160)),
         shape(t0 + 1.2, end, 540, 1080, rrect(len(p["new"]) * 44, 14, 7), c["accent"], 0,
               "\\fscx0\\t(0,250,\\fscx100)" + fade(0, 160))]
    return e, [(t0 + 0.5, "swipe", -14), (t0 + 1.0, "pop", -12)]


@template("quote_card", "business", "Big quote marks, a quote in serif, and who said it.",
          {"quote": "Small daily wins compound into big results.", "by": "Your name"}, 3.6, "clean_minimal")
def quote_card(p, th, t0, d):
    c = P(th)
    end = t0 + d
    return [shape(t0, end, 540, 960, rrect(900, 620, 40), c["card"], 0, SOFT_IN + fade(150, 180)),
            text(t0 + 0.1, end, 170, 740, "“", th, "script", 260, c["accent"], POP + fade(0, 180), an=7),
            text(t0 + 0.3, end, 540, 960, p["quote"], th, "script", 64, c["card_text"],
                 "\\q0" + fade(300, 180)),
            text(t0 + 0.8, end, 540, 1180, f"— {p['by']}", th, "body", 40, c["primary"], fade(200, 180))], \
        [(t0, "swipe", -18)]


@template("lower_third", "business", "Name bar slides in at the bottom with a role line.",
          {"name": "Your Name", "role": "What you do"}, 3.0, "ai_business")
def lower_third(p, th, t0, d):
    c = P(th)
    end = t0 + d
    y = 1440
    return [shape(t0, end, 60, y, rrect(14, 150, 7), c["accent"], 0, "\\fscy0\\t(0,160,\\fscy100)" + fade(0, 160),
                  an=4, layer=2),
            shape(t0 + 0.1, end, 60, y, rrect(700, 150, 18), c["card"], 40,
                  f"\\clip(60,0,60,1920)\\t(0,280,0.5,\\clip(60,0,800,1920))" + fade(0, 160), an=4),
            text(t0 + 0.25, end, 110, y - 30, p["name"], th, "title", 64, c["text"],
                 "\\move(80,%d,110,%d,0,250)" % (y - 30, y - 30) + fade(150, 160), an=4),
            text(t0 + 0.35, end, 110, y + 38, p["role"], th, "body", 34, c["accent"], fade(150, 160), an=4)], \
        [(t0 + 0.05, "swipe", -18)]


# ============================================ OUTROS / TRANSITIONS
@template("follow_pill", "outro", "Pulsing 'follow' pill with a plus badge.",
          {"text": "Follow for more"}, 2.8, "nepal_sunrise")
def follow_pill(p, th, t0, d):
    c = P(th)
    end = t0 + d
    w = len(p["text"]) * 30 + 200
    pulse = "".join(f"\\t({400 + k * 600},{700 + k * 600},\\fscx106\\fscy106)\\t({700 + k * 600},{1000 + k * 600},"
                    f"\\fscx100\\fscy100)" for k in range(3))
    return [shape(t0, end, 540, 1500, rrect(w, 130, 65), c["primary"], 0, POP + pulse + fade(0, 160)),
            shape(t0 + 0.1, end, 540 - w / 2 + 70, 1500, circle(42), "#FFFFFF", 0, POP + pulse + fade(0, 160), layer=2),
            text(t0 + 0.1, end, 540 - w / 2 + 70, 1500, "+", th, "title", 70, c["primary"], POP + fade(0, 160), layer=3),
            text(t0 + 0.1, end, 540 + 40, 1500, p["text"], th, "title", 48, "#FFFFFF", POP + pulse + fade(0, 160))], \
        [(t0, "pop", -12)]


@template("color_wipe", "outro", "Full-screen diagonal colour wipe for scene changes.",
          {}, 0.8, "ai_business")
def color_wipe(p, th, t0, d):
    c = P(th)
    half = ms(d / 2)
    band = f"m 0 0 l {W + 900} 0 {W + 900} {H + 400} 0 {H + 400}"
    return [ev(t0, t0 + d, f"{{\\an5\\frz-18\\move(-1100,960,540,960,0,{half})\\bord0\\shad0\\c{col(c['primary'])}"
                           f"\\t({half},{ms(d)},\\fscx0)\\p1}}{band}", 8),
            ev(t0 + 0.06, t0 + d, f"{{\\an5\\frz-18\\move(-1200,960,500,960,0,{half})\\bord0\\shad0"
                                  f"\\c{col(c['accent'])}\\fscx20\\t({half},{ms(d)},\\fscx0)\\p1}}{band}", 9)], \
        [(t0, "whoosh", -12)]


@template("end_card", "outro", "End screen: see you tomorrow + next day teaser.",
          {"line": "SEE YOU TOMORROW", "next": "DAY 48 →"}, 3.0, "daily_log")
def end_card(p, th, t0, d):
    c = P(th)
    end = t0 + d
    return [shape(t0, end, 0, 0, f"m 0 0 l {W} 0 {W} {H} 0 {H}", c["bg1"], 0, fade(300, 200), an=7, layer=1),
            text(t0 + 0.2, end, 540, 900, p["line"], th, "title", 92, c["card_text"],
                 "\\move(540,940,540,900,0,350)" + fade(250, 200)),
            shape(t0 + 0.5, end, 540, 1040, rrect(380, 110, 55), c["primary"], 0, POP + fade(0, 200)),
            text(t0 + 0.55, end, 540, 1040, p["next"], th, "title", 50, "#FFFFFF", POP + fade(0, 200))], \
        [(t0 + 0.2, "swipe", -16), (t0 + 0.5, "ding", -20)]


# ===================================================== BATCH 2 (8 Dec 2026)
# More originals: hooks, daily log, gym, travel, business, outros.

@template("countdown_hook", "hooks", "3-2-1 countdown punches in, then the title lands.",
          {"title": "WATCH THIS", "sub": "before your next workout"}, 3.0, "gym_iron")
def countdown_hook(p, th, t0, d):
    c = P(th)
    end = t0 + d
    e, cues = [], []
    for i, n in enumerate(["3", "2", "1"]):
        a = t0 + i * 0.4
        e.append(shape(a, a + 0.4, 540, 940, circle(170), c["primary"], 0,
                       "\\fscx60\\fscy60\\t(0,120,\\fscx100\\fscy100)\\t(250,400,\\1a&HFF&)"))
        e.append(text(a, a + 0.4, 540, 940, n, th, "title", 230, c["text"],
                      "\\fscx160\\fscy160\\t(0,120,\\fscx100\\fscy100)", layer=4))
        cues.append((a, "tick", -10))
    a = t0 + 1.2
    e.append(text(a, end, 540, 900, p["title"], th, "title", 120, c["accent"], POP + fade(0, 160), bord=6,
                  bcol=c["dark"]))
    e.append(text(a + 0.2, end, 540, 1020, p["sub"], th, "body", 50, c["text"], fade(150, 160), bord=4,
                  bcol=c["dark"]))
    cues.append((a, "impact", -10))
    return e, cues


@template("stop_scroll", "hooks", "Flashing 'WAIT.' banner, then the reason to keep watching.",
          {"flash": "WAIT.", "line": "this changed my mornings"}, 2.8, "nepal_sunrise")
def stop_scroll(p, th, t0, d):
    c = P(th)
    end = t0 + d
    e = []
    for k in range(3):
        a = t0 + k * 0.18
        e.append(shape(a, a + 0.09, 0, 0, f"m 0 0 l {W} 0 {W} {H} 0 {H}", c["accent"], 120, an=7, layer=1))
    e += [shape(t0, end, 540, 860, rrect(760, 220, 20), c["primary"], 0, POP + fade(0, 160), layer=2),
          text(t0, end, 540, 860, p["flash"], th, "title", 170, "#FFFFFF", POP + fade(0, 160)),
          text(t0 + 0.6, end, 540, 1040, p["line"], th, "body", 58, c["text"],
               "\\move(540,1080,540,1040,0,250)" + fade(150, 160), bord=4, bcol=c["dark"])]
    return e, [(t0, "impact", -12), (t0 + 0.6, "swipe", -16)]


@template("myth_fact", "hooks", "MYTH gets stamped red, then FACT flips in green.",
          {"myth": "You need 2 hours in the gym", "fact": "45 focused minutes is enough"}, 4.0, "clean_minimal")
def myth_fact(p, th, t0, d):
    c = P(th)
    end = t0 + d
    mid = t0 + d * 0.45
    e = [shape(t0, mid, 540, 900, rrect(900, 340, 36), c["card"], 0, SOFT_IN + fade(120, 120)),
         shape(t0 + 0.1, mid, 540, 790, rrect(230, 70, 14), "#E63946", 0, POP),
         text(t0 + 0.1, mid, 540, 790, "MYTH", th, "title", 46, "#FFFFFF", POP, layer=4),
         text(t0 + 0.2, mid, 540, 930, p["myth"], th, "body", 54, c["card_text"], "\\q0" + fade(120, 120)),
         shape(t0 + 0.9, mid, 540, 930, rrect(len(p["myth"]) * 27 + 40, 10, 5), "#E63946", 0,
               "\\fscx0\\t(0,200,\\fscx100)", layer=5),
         shape(mid, end, 540, 900, rrect(900, 340, 36), c["card"], 0, "\\fscy0\\t(0,200,\\fscy100)" + fade(0, 180)),
         shape(mid + 0.15, end, 540, 790, rrect(230, 70, 14), "#2A9D8F", 0, POP + fade(0, 180)),
         text(mid + 0.15, end, 540, 790, "FACT", th, "title", 46, "#FFFFFF", POP + fade(0, 180), layer=4),
         text(mid + 0.25, end, 540, 930, p["fact"], th, "title", 58, c["card_text"], "\\q0" + fade(150, 180))]
    return e, [(t0, "swipe", -16), (t0 + 0.9, "swipe", -14), (mid, "whoosh", -16), (mid + 0.15, "ding", -16)]


@template("highlight_sentence", "hooks", "A sentence appears word by word; the key word gets a marker block.",
          {"words": ["The", "secret", "is", "boring", "consistency"], "key": 3}, 3.2, "ai_business")
def highlight_sentence(p, th, t0, d):
    c = P(th)
    end = t0 + d
    ws = p["words"]
    lines, cur = [], []
    for w in ws:
        if sum(len(x) + 1 for x in cur) + len(w) > 14 and cur:
            lines.append(cur)
            cur = []
        cur.append(w)
    lines.append(cur)
    e, cues, idx = [], [], 0
    fnt = font(th, "title")
    for li, line in enumerate(lines):
        y = 900 + (li - (len(lines) - 1) / 2) * 130
        parts = []
        for w in line:
            ms0 = int(idx * 180)
            if idx == p["key"]:
                parts.append(f"{{\\alpha&HFF&\\t({ms0},{ms0 + 120},\\alpha&H00&)\\c{col(c['dark'])}"
                             f"\\3c{col(c['accent'])}\\bord0\\t({ms0 + 150},{ms0 + 370},\\bord16)}}{w}"
                             f"{{\\c{col(c['text'])}\\bord0}}")
                cues.append((t0 + ms0 / 1000 + 0.15, "swipe", -14))
            else:
                parts.append(f"{{\\alpha&HFF&\\t({ms0},{ms0 + 120},\\alpha&H00&)}}{w}")
            idx += 1
        e.append(ev(t0, end, f"{{\\an5\\pos(540,{y:.0f}){fnt}\\fs84\\c{col(c['text'])}\\bord0\\shad0"
                              f"{fade(0, 160)}}}" + " ".join(parts), 4))
    return e, cues + [(t0, "tick", -20)]


# ---------------------------------------------------------- daily log 2
@template("alarm_clock", "daily_log", "Clock face; hands spin to the wake-up time, then it rings.",
          {"hour": 5, "minute": 30, "label": "5:30 AM WAKE UP"}, 3.0, "daily_log")
def alarm_clock(p, th, t0, d):
    c = P(th)
    end = t0 + d
    cx, cy = 540, 880
    e = [shape(t0, end, cx, cy, circle(230), c["card"], 0, POP + fade(0, 160), layer=1),
         shape(t0, end, cx, cy, circle(230), c["primary"], 0,
               "\\1a&HFF&\\3c" + col(c["primary"]) + "\\bord12" + POP + fade(0, 160), layer=2)]
    for k in range(12):
        ang = math.radians(k * 30)
        x, y = cx + math.sin(ang) * 185, cy - math.cos(ang) * 185
        e.append(shape(t0 + 0.1, end, x, y, circle(8 if k % 3 else 13), c["card_text"], 0, fade(150, 160), layer=3))
    ha = (p["hour"] % 12) * 30 + p["minute"] * 0.5
    ma = p["minute"] * 6
    for length, width, angle, colr, turns in [(120, 18, ha, c["card_text"], 1), (170, 10, ma, c["primary"], 3)]:
        e.append(ev(t0 + 0.2, end,
                    f"{{\\an2\\pos({cx},{cy})\\org({cx},{cy})\\bord0\\shad0\\c{col(colr)}"
                    f"\\frz{360 * turns:.0f}\\t(0,1100,0.4,\\frz{-angle:.0f}){fade(0, 160)}\\p1}}{rrect(width, length, width / 2)}",
                    4))
    e.append(shape(t0 + 0.2, end, cx, cy, circle(16), c["primary"], 0, fade(0, 160), layer=5))
    ring = "".join(f"\\t({1300 + k * 80},{1340 + k * 80},\\frz6)\\t({1340 + k * 80},{1380 + k * 80},\\frz-6)"
                   for k in range(8))
    e.append(text(t0 + 1.2, end, 540, 1210, p["label"], th, "title", 66, c["primary"], POP + ring + fade(0, 160)))
    return e, [(t0 + 0.2, "riser", -26), (t0 + 1.3, "ding", -12), (t0 + 1.6, "ding", -16)]


FLAME = ("m 60 0 b 90 50 120 80 120 130 b 120 175 92 200 60 200 b 28 200 0 175 0 130 "
         "b 0 100 20 80 30 60 b 38 90 50 100 58 104 b 54 70 50 35 60 0")


@template("streak_flame", "daily_log", "Flame flickers up beside a streak count.",
          {"days": 47, "label": "DAY STREAK"}, 2.8, "nepal_sunrise")
def streak_flame(p, th, t0, d):
    c = P(th)
    end = t0 + d
    flick = "".join(f"\\t({300 + k * 160},{380 + k * 160},\\fscy108\\fscx96)\\t({380 + k * 160},{460 + k * 160},"
                    f"\\fscy100\\fscx100)" for k in range(10))
    e = [shape(t0, end, 540, 960, rrect(760, 300, 40), c["card"], 0, SOFT_IN + fade(120, 160)),
         shape(t0 + 0.1, end, 340, 1010, FLAME, c["accent"], 0, "\\fscy0\\t(0,280,0.5,\\fscy100)" + flick + fade(0, 160),
               an=2, layer=2),
         shape(t0 + 0.2, end, 340, 1005, FLAME, c["primary"], 0,
               "\\fscx55\\fscy0\\t(0,280,0.5,\\fscy55)" + fade(0, 160), an=2, layer=3)]
    e += count_events(t0 + 0.2, end, 430, 930, p["days"], th, 140, c["card_text"], count_s=0.8, an=4)
    e.append(text(t0 + 0.4, end, 435, 1040, p["label"], th, "mono", 40, c["primary"], fade(150, 160), an=4))
    return e, [(t0 + 0.1, "whoosh", -18), (t0 + 1.0, "pop", -14)]


@template("journal_note", "daily_log", "Lined notebook card; today's notes write in line by line.",
          {"title": "Today I learned", "lines": ["Sleep > extra set", "Film first, edit later", "Walk after lunch"]},
          3.8, "daily_log")
def journal_note(p, th, t0, d):
    c = P(th)
    end = t0 + d
    n = len(p["lines"])
    h = 240 + n * 110
    top = 960 - h / 2
    e = [shape(t0, end, 540, 960, rrect(860, h, 24), "#FFFDF5", 0, "\\frz-1.5" + SOFT_IN + fade(120, 160)),
         shape(t0, end, 190, 960, rrect(6, h - 30, 3), "#E76F51", 60, "\\frz-1.5" + fade(120, 160), layer=2),
         text(t0 + 0.1, end, 230, top + 90, p["title"], th, "script", 64, c["primary"], "\\frz-1.5" + fade(120, 160),
              an=4)]
    cues = [(t0, "swipe", -18)]
    for i, line in enumerate(p["lines"]):
        y = top + 200 + i * 110
        a = t0 + 0.5 + i * 0.6
        e.append(shape(t0, end, 230, y + 38, f"m 0 0 l 640 0 640 3 0 3", "#9FC5E8", 40, "\\frz-1.5" + fade(120, 160),
                       an=4, layer=2))
        e.append(text(a, end, 230, y, line, th, "script", 54, "#1B1B1B",
                      f"\\frz-1.5\\clip(200,0,200,1920)\\t(0,500,\\clip(200,0,900,1920))" + fade(0, 160), an=4))
        cues.append((a, "tick", -22))
    return e, cues


@template("calendar_tile", "daily_log", "Tear-off calendar tile flips to today's date.",
          {"month": "DEC", "day": 8, "weekday": "TUESDAY"}, 2.6, "clean_minimal")
def calendar_tile(p, th, t0, d):
    c = P(th)
    end = t0 + d
    e = [shape(t0, end, 540, 940, rrect(420, 460, 36), c["card"], 0, POP + fade(0, 160), layer=1),
         shape(t0, end, 540, 765, rrect(420, 110, 36), c["accent"], 0, POP + fade(0, 160), layer=2),
         shape(t0, end, 540, 805, rrect(420, 30, 0), c["accent"], 0, POP + fade(0, 160), layer=2),
         text(t0 + 0.05, end, 540, 765, p["month"], th, "title", 60, "#FFFFFF", POP + fade(0, 160)),
         # old page tears off
         text(t0 + 0.1, t0 + 0.7, 540, 960, str(p["day"] - 1), th, "title", 200, c["card_text"],
              "\\org(540,1150)\\t(300,600,\\frz-25\\alpha&HFF&)", layer=3),
         text(t0 + 0.55, end, 540, 960, str(p["day"]), th, "title", 200, c["card_text"],
              "\\fscy0\\t(0,200,\\fscy100)" + fade(0, 160), layer=3),
         text(t0 + 0.7, end, 540, 1110, p["weekday"], th, "mono", 38, c["accent"], fade(150, 160), layer=3)]
    return e, [(t0, "pop", -16), (t0 + 0.4, "swipe", -14)]


@template("weather_now", "daily_log", "Sun with spinning rays, temperature counts up, place below.",
          {"temp": 18, "place": "KATHMANDU", "note": "clear sky"}, 2.8, "travel_postcard")
def weather_now(p, th, t0, d):
    c = P(th)
    end = t0 + d
    cx, cy = 360, 920
    e = [shape(t0, end, 540, 940, rrect(820, 320, 40), c["card"], 0, SOFT_IN + fade(120, 160))]
    o = 110   # keep drawing coordinates positive so libass centres it
    rays = " ".join(f"m {o + math.cos(math.radians(a)) * 75:.0f} {o + math.sin(math.radians(a)) * 75:.0f} "
                    f"l {o + math.cos(math.radians(a + 6)) * 105:.0f} {o + math.sin(math.radians(a + 6)) * 105:.0f} "
                    f"{o + math.cos(math.radians(a - 6)) * 105:.0f} {o + math.sin(math.radians(a - 6)) * 105:.0f}"
                    for a in range(0, 360, 45))
    e.append(ev(t0 + 0.1, end, f"{{\\an5\\pos({cx},{cy})\\org({cx},{cy})\\bord0\\shad0\\c{col(c['accent'])}"
                               f"\\t(0,{ms(d)},\\frz-90){fade(150, 160)}\\p1}}{rays}", 2))
    e.append(shape(t0 + 0.1, end, cx, cy, circle(58), c["accent"], 0, POP + fade(0, 160), layer=3))
    e += count_events(t0 + 0.2, end, 500, 900, p["temp"], th, 120, c["card_text"], suffix="°C", count_s=0.8, an=4)
    e.append(text(t0 + 0.4, end, 505, 990, f"{p['place']} · {p['note']}", th, "body", 34, c["primary"],
                  fade(150, 160), an=4))
    return e, [(t0 + 0.1, "pop", -16), (t0 + 0.2, "riser", -28)]


# --------------------------------------------------------------- gym 2
@template("exercise_title", "gym", "Exercise name bar with sets x reps chip slides in low.",
          {"name": "LAT PULLDOWN", "scheme": "4 x 12", "muscle": "BACK"}, 2.8, "gym_iron")
def exercise_title(p, th, t0, d):
    c = P(th)
    end = t0 + d
    y = 1480
    return [shape(t0, end, 60, y, rrect(14, 170, 7), c["accent"], 0, "\\fscy0\\t(0,160,\\fscy100)" + fade(0, 160),
                  an=4, layer=2),
            text(t0 + 0.1, end, 100, y - 35, p["name"], th, "title", 84, c["text"],
                 "\\clip(90,0,90,1920)\\t(0,300,\\clip(90,0,1080,1920))" + fade(0, 160), an=4, bord=5, bcol=c["dark"]),
            shape(t0 + 0.35, end, 100, y + 55, rrect(200, 60, 30), c["primary"], 0, POP + fade(0, 160), an=4),
            text(t0 + 0.35, end, 200, y + 55, p["scheme"], th, "title", 38, "#FFFFFF", POP + fade(0, 160)),
            text(t0 + 0.45, end, 320, y + 55, p["muscle"], th, "mono", 36, c["accent"], fade(150, 160), an=4, bord=3,
                 bcol=c["dark"])], \
        [(t0, "swipe", -16), (t0 + 0.35, "pop", -16)]


@template("split_chips", "gym", "PUSH / PULL / LEGS chips; today's one lights up.",
          {"days": ["PUSH", "PULL", "LEGS"], "today": 1}, 2.6, "gym_iron")
def split_chips(p, th, t0, d):
    c = P(th)
    end = t0 + d
    n = len(p["days"])
    e, cues = [], []
    for i, dname in enumerate(p["days"]):
        x = 540 + (i - (n - 1) / 2) * 300
        a = t0 + i * 0.15
        on = i == p["today"]
        e.append(shape(a, end, x, 400, rrect(260, 110, 55), c["primary"] if on else c["card"], 0 if on else 60,
                       POP + ("\\t(700,900,\\fscx112\\fscy112)\\t(900,1050,\\fscx100\\fscy100)" if on else "")
                       + fade(0, 160)))
        e.append(text(a, end, x, 400, dname, th, "title", 52, "#FFFFFF" if on else "#888888", POP + fade(0, 160)))
        cues.append((a, "tick", -18))
    tx = 540 + (p["today"] - (n - 1) / 2) * 300
    e.append(text(t0 + 0.7, end, tx, 500, "TODAY", th, "mono", 34, c["accent"], POP + fade(0, 160), bord=3,
                  bcol=c["dark"]))
    return e, cues + [(t0 + 0.7, "pop", -12)]


@template("macro_rings", "gym", "Protein / carbs / fat rings fill with gram counts.",
          {"macros": [["PROTEIN", 160, 180], ["CARBS", 220, 300], ["FAT", 55, 70]]}, 3.2, "ai_business")
def macro_rings(p, th, t0, d):
    c = P(th)
    end = t0 + d
    e = [shape(t0, end, 540, 960, rrect(980, 440, 40), c["card"], 0, SOFT_IN + fade(120, 160))]
    colors = [c["accent"], c["primary"], "#2EC4B6"]
    cues = []
    for i, (lab, val, goal) in enumerate(p["macros"]):
        cx = 540 + (i - 1) * 310
        a = t0 + 0.2 + i * 0.2
        frac = min(1, val / goal)
        e.append(shape(a, end, cx, 930, circle(110), "#FFFFFF", 0, "\\1a&HFF&\\3c&H555555&\\bord16" + fade(120, 160),
                       layer=2))
        segs = 40
        k = max(1, int(segs * frac))
        for s in range(k):
            ang = 2 * math.pi * s / segs - math.pi / 2
            x, cy_ = cx + math.cos(ang) * 110, 930 + math.sin(ang) * 110
            sa = a + 0.8 * s / segs
            e.append(shape(sa, end, x, cy_, circle(10), colors[i], 0, fade(0, 160), layer=3))
        e += count_events(a, end, cx, 915, val, th, 58, c["card_text"], suffix="g", count_s=0.8)
        e.append(text(a, end, cx, 965, f"/ {goal}g", th, "mono", 26, c["card_text"], fade(150, 160)))
        e.append(text(a, end, cx, 1100, lab, th, "title", 34, colors[i], fade(150, 160)))
        cues.append((a, "riser", -30))
    return e, cues


@template("water_glasses", "gym", "Eight glasses fill one by one for water intake.",
          {"glasses": 6, "goal": 8, "label": "WATER TODAY"}, 3.0, "travel_postcard")
def water_glasses(p, th, t0, d):
    c = P(th)
    end = t0 + d
    e = [shape(t0, end, 540, 960, rrect(900, 380, 40), c["card"], 0, SOFT_IN + fade(120, 160)),
         text(t0 + 0.05, end, 540, 830, p["label"], th, "title", 48, c["card_text"], fade(120, 160))]
    glass = "m 0 0 l 70 0 l 62 120 l 8 120"
    cues = []
    for i in range(p["goal"]):
        x = 540 + (i - (p["goal"] - 1) / 2) * 100
        e.append(ev(t0 + 0.1, end, f"{{\\an5\\pos({x:.0f},980)\\bord4\\3c{col(c['primary'])}\\1a&HFF&\\shad0"
                                   f"{fade(120, 160)}\\p1}}{glass}", 2))
        if i < p["glasses"]:
            a = t0 + 0.4 + i * 0.2
            e.append(shape(a, end, x, 1037, "m 0 0 l 62 0 l 56 96 l 6 96", "#4CC9F0", 0,
                           "\\fscy0\\t(0,200,\\fscy100)" + fade(0, 160), an=2, layer=1))
            cues.append((a, "pop", -22))
    e.append(text(t0 + 0.5 + p["glasses"] * 0.2, end, 540, 1110, f"{p['glasses']} / {p['goal']}", th, "mono", 44,
                  c["primary"], POP + fade(0, 160)))
    return e, cues


@template("workout_summary", "gym", "End-of-session stats: time, calories, volume, all counting up.",
          {"minutes": 62, "kcal": 540, "kg": 8450}, 3.2, "gym_iron")
def workout_summary(p, th, t0, d):
    c = P(th)
    end = t0 + d
    e = [shape(t0, end, 540, 960, rrect(860, 680, 40), c["card"], 0, SOFT_IN + fade(120, 160)),
         text(t0 + 0.05, end, 540, 700, "SESSION DONE", th, "title", 64, c["accent"], fade(120, 160))]
    cues = [(t0, "swipe", -16)]
    for i, (val, unit, lab) in enumerate([(p["minutes"], " MIN", "TIME"), (p["kcal"], " KCAL", "BURNED"),
                                          (p["kg"], " KG", "VOLUME")]):
        y = 840 + i * 150
        a = t0 + 0.3 + i * 0.3
        e.append(text(a, end, 180, y, lab, th, "mono", 36, "#AAAAAA", fade(120, 160), an=4))
        e += count_events(a, end, 900, y, val, th, 80, c["text"], suffix=unit, count_s=0.7, an=6)
        if i < 2:
            e.append(shape(t0 + 0.2, end, 540, y + 75, rrect(720, 3, 1), "#444444", 0, fade(150, 160)))
        cues.append((a, "tick", -16))
    return e, cues + [(t0 + 1.3, "impact", -16)]


# ------------------------------------------------------------ travel 2
PLANE = "m 0 -10 l 40 -10 l 70 -40 l 84 -40 l 66 -10 l 96 -10 l 108 -24 l 116 -24 l 110 0 l 116 24 l 108 24 l 96 10 " \
        "l 66 10 l 84 40 l 70 40 l 40 10 l 0 10 b -10 10 -10 -10 0 -10"


@template("flight_path", "travel", "Plane flies a dotted arc between two airport codes.",
          {"from": "KTM", "to": "PVG", "from_city": "Kathmandu", "to_city": "Shanghai", "hours": "5h 40m"},
          3.4, "travel_postcard")
def flight_path(p, th, t0, d):
    c = P(th)
    end = t0 + d
    ax, bx, y0 = 200, 880, 1040
    e = [shape(t0, end, 540, 960, rrect(960, 520, 40), c["card"], 0, SOFT_IN + fade(120, 160))]
    for (x, code, city) in [(ax, p["from"], p["from_city"]), (bx, p["to"], p["to_city"])]:
        e.append(text(t0 + 0.1, end, x, 1110, code, th, "title", 70, c["card_text"], fade(120, 160)))
        e.append(text(t0 + 0.1, end, x, 1170, city, th, "body", 30, c["primary"], fade(120, 160)))
    pts = [(ax + (bx - ax) * i / 24, y0 - math.sin(math.pi * i / 24) * 260) for i in range(25)]
    for i, (x, y) in enumerate(pts[::2]):
        e.append(shape(t0 + 0.3 + i * 0.1, end, x, y, circle(6), c["accent"], 0, fade(0, 160), layer=2))
    fly = 1.4
    for i in range(24):
        (x1, y1), (x2, y2) = pts[i], pts[i + 1]
        a = t0 + 0.3 + fly * i / 24
        b = t0 + 0.3 + fly * (i + 1) / 24
        ang = -math.degrees(math.atan2(y2 - y1, x2 - x1))
        e.append(ev(a, b, f"{{\\an5\\move({x1:.0f},{y1:.0f},{x2:.0f},{y2:.0f})\\frz{ang:.1f}\\bord0\\shad0"
                          f"\\c{col(c['primary'])}\\p1}}{PLANE}", 4))
    e.append(ev(t0 + 0.3 + fly, end, f"{{\\an5\\pos({bx},{y0 - 40})\\bord0\\shad0\\c{col(c['primary'])}"
                                     f"\\fscx80\\fscy80{fade(0, 160)}\\p1}}{PLANE}", 4))
    e.append(text(t0 + 0.3 + fly, end, 540, 820, p["hours"], th, "mono", 44, c["accent"], POP + fade(0, 160)))
    return e, [(t0 + 0.3, "riser", -24), (t0 + 1.7, "pop", -14)]


@template("polaroid", "travel", "Polaroid frame drops in with a handwritten caption; centre stays clear.",
          {"caption": "Phewa Lake, 6 AM"}, 3.0, "travel_postcard")
def polaroid(p, th, t0, d):
    c = P(th)
    end = t0 + d
    fw, fh = 820, 980
    frame = (f"m 0 0 l {fw} 0 {fw} {fh} 0 {fh} m 40 40 l 40 {fh - 200} {fw - 40} {fh - 200} {fw - 40} 40")
    drop = "\\frz-4\\move(540,500,540,880,0,300)"
    return [ev(t0, end, f"{{\\an5{drop}\\bord0\\shad6\\4c&H000000&\\4a&HA0&\\c&HFFFFFF&{fade(0, 180)}\\p1}}{frame}", 2),
            text(t0 + 0.3, end, 540, 880 + fh / 2 - 100, p["caption"], th, "script", 60, "#333333",
                 "\\frz-4\\clip(100,0,100,1920)\\t(0,600,\\clip(100,0,1000,1920))" + fade(0, 180), layer=3)], \
        [(t0, "whoosh", -16), (t0 + 0.3, "tick", -20)]


@template("budget_tracker", "travel", "Trip spend counts up against a budget bar.",
          {"spent": 18400, "budget": 25000, "currency": "Rs", "label": "SPENT SO FAR"}, 3.0, "nepal_sunrise")
def budget_tracker(p, th, t0, d):
    c = P(th)
    end = t0 + d
    frac = min(1, p["spent"] / p["budget"])
    bw = 760
    x0 = 540 - bw / 2
    warn = frac > 0.85
    e = [shape(t0, end, 540, 960, rrect(860, 380, 40), c["card"], 0, SOFT_IN + fade(120, 160)),
         text(t0 + 0.05, end, x0, 830, p["label"], th, "mono", 36, c["primary"], fade(120, 160), an=4)]
    e += count_events(t0 + 0.2, end, x0, 920, p["spent"], th, 96, c["card_text"], prefix=p["currency"] + " ",
                      count_s=1.0, an=4)
    e += [shape(t0 + 0.2, end, x0, 1030, rrect(bw, 40, 20), "#DDDDDD", 0, fade(120, 160), an=4, layer=2),
          shape(t0 + 0.2, end, x0, 1030, rrect(bw * frac, 40, 20), "#E63946" if warn else c["primary"], 0,
                "\\fscx0\\t(0,1000,0.5,\\fscx100)" + fade(0, 160), an=4, layer=3),
          text(t0 + 1.2, end, x0 + bw, 1090, f"of {p['currency']} {p['budget']:,}", th, "body", 32, c["card_text"],
               fade(150, 160), an=6)]
    return e, [(t0 + 0.2, "riser", -26), (t0 + 1.2, "ding", -18)]


@template("local_word", "travel", "Learn-a-word card: word, how to say it, what it means.",
          {"word": "Namaste", "say": "nuh-mus-tay", "means": "hello, I bow to you", "lang": "NEPALI"}, 3.4,
          "nepal_sunrise")
def local_word(p, th, t0, d):
    c = P(th)
    end = t0 + d
    return [shape(t0, end, 540, 940, rrect(860, 520, 40), c["card"], 0, SOFT_IN + fade(120, 180)),
            shape(t0 + 0.1, end, 540, 720, rrect(280, 64, 32), c["primary"], 0, POP + fade(0, 180)),
            text(t0 + 0.1, end, 540, 720, p["lang"], th, "mono", 34, "#FFFFFF", POP + fade(0, 180), layer=4),
            text(t0 + 0.25, end, 540, 870, p["word"], th, "script", 120, c["card_text"], SOFT_IN + fade(150, 180)),
            text(t0 + 0.7, end, 540, 990, f"/ {p['say']} /", th, "mono", 40, c["primary"], fade(200, 180)),
            shape(t0 + 1.0, end, 540, 1060, rrect(500, 4, 2), c["accent"], 0, "\\fscx0\\t(0,250,\\fscx100)" + fade(0, 180)),
            text(t0 + 1.1, end, 540, 1120, p["means"], th, "body", 46, c["card_text"], fade(200, 180))], \
        [(t0, "swipe", -16), (t0 + 1.1, "ding", -20)]


@template("altitude_meter", "travel", "Vertical altitude gauge climbs with a metre count (treks, hikes).",
          {"metres": 4130, "place": "Annapurna Base Camp"}, 3.2, "travel_postcard")
def altitude_meter(p, th, t0, d):
    c = P(th)
    end = t0 + d
    x, top, bot = 860, 560, 1360
    e = [shape(t0, end, x, top, rrect(30, bot - top, 15), "#000000", 150, fade(150, 160), an=8),
         shape(t0 + 0.2, end, x, bot, rrect(30, bot - top, 15), c["accent"], 0,
               "\\fscy0\\t(0,1200,0.5,\\fscy100)" + fade(0, 160), an=2, layer=2),
         ev(t0 + 0.2, end, f"{{\\an5\\move({x},{bot},{x},{top},0,1200)\\bord0\\shad0\\c&HFFFFFF&{fade(0, 160)}"
                           f"\\p1}}m 0 0 l 30 -30 l 60 0", 3)]
    for k in range(5):
        y = bot - (bot - top) * k / 4
        e.append(shape(t0, end, x - 40, y, rrect(24, 4, 2), "#FFFFFF", 80, fade(150, 160)))
    e += count_events(t0 + 0.2, end, x - 80, 620, p["metres"], th, 92, "#FFFFFF", suffix=" m", count_s=1.2, an=6,
                      extra="\\bord6\\3c&H000000&")
    e.append(text(t0 + 0.6, end, x - 80, 700, p["place"], th, "body", 40, "#FFFFFF", fade(150, 160), an=6, bord=5,
                  bcol="#000000"))
    return e, [(t0 + 0.2, "riser", -22), (t0 + 1.4, "ding", -16)]


# ---------------------------------------------------------- business 2
@template("notification", "business", "Phone-style notification slides down from the top.",
          {"app": "1% BETTER", "title": "New milestone", "body": "You posted 30 days in a row", "time": "now"}, 2.8,
          "clean_minimal")
def notification(p, th, t0, d):
    c = P(th)
    end = t0 + d
    y = 260
    mv = f"\\move(540,-120,540,{y},0,320)"
    e = [ev(t0, end, f"{{\\an5{mv}\\bord0\\shad8\\4c&H000000&\\4a&HC0&\\c&HFAFAFA&\\t({ms(d) - 300},{ms(d)},"
                     f"\\1a&HFF&\\4a&HFF&)\\p1}}{rrect(940, 200, 40)}", 2),
         ev(t0, end, f"{{\\an5\\move(110,-160,110,{y - 40},0,320)\\bord0\\shad0\\c{col(c['accent'])}"
                     f"\\t({ms(d) - 300},{ms(d)},\\1a&HFF&)\\p1}}{rrect(54, 54, 14)}", 3)]
    for (txt, yy, size, role, colr, x) in [(p["app"], y - 40, 30, "mono", "#666666", 160),
                                           (p["title"], y + 5, 44, "title", "#111111", 100),
                                           (p["body"], y + 55, 36, "body", "#333333", 100)]:
        e.append(ev(t0, end, f"{{\\an4\\move({x},{yy - 380},{x},{yy},0,320){font(th, role)}\\fs{size}"
                             f"\\c{col(colr)}\\bord0\\shad0\\t({ms(d) - 300},{ms(d)},\\alpha&HFF&)}}{txt}", 4))
    e.append(ev(t0, end, f"{{\\an6\\move(980,{y - 420},980,{y - 40},0,320){font(th, 'mono')}\\fs28\\c&H888888&"
                         f"\\bord0\\shad0\\t({ms(d) - 300},{ms(d)},\\alpha&HFF&)}}{p['time']}", 4))
    return e, [(t0 + 0.25, "ding", -14)]


@template("poll_card", "business", "Two-option poll; bars fill to the percentages.",
          {"q": "Morning or night workouts?", "a": ["MORNING", 64], "b": ["NIGHT", 36]}, 3.4, "ai_business")
def poll_card(p, th, t0, d):
    c = P(th)
    end = t0 + d
    e = [shape(t0, end, 540, 960, rrect(900, 560, 40), c["card"], 0, SOFT_IN + fade(120, 160)),
         text(t0 + 0.1, end, 540, 760, p["q"], th, "title", 52, c["text"], "\\q0" + fade(120, 160))]
    cues = []
    win = 0 if p["a"][1] >= p["b"][1] else 1
    for i, (lab, pct) in enumerate([p["a"], p["b"]]):
        y = 920 + i * 160
        a = t0 + 0.4 + i * 0.2
        e.append(shape(a, end, 150, y, rrect(780, 110, 24), "#FFFFFF", 200, fade(120, 160), an=4, layer=2))
        e.append(shape(a + 0.1, end, 150, y, rrect(max(40, 780 * pct / 100), 110, 24),
                       c["accent"] if i == win else c["primary"], 0, "\\fscx0\\t(0,800,0.5,\\fscx100)" + fade(0, 160),
                       an=4, layer=3))
        e.append(text(a, end, 190, y, lab, th, "title", 44, c["dark"] if i == win else "#FFFFFF", fade(120, 160), an=4))
        e += count_events(a + 0.1, end, 900, y, pct, th, 48, "#FFFFFF", suffix="%", count_s=0.8, an=6)
        cues.append((a + 0.1, "riser", -30))
    return e, cues + [(t0 + 1.3, "pop", -14)]


@template("price_tag", "business", "Swinging price tag with a sale strike and the new price.",
          {"old": "$20", "new": "FREE", "label": "MY EDIT KIT"}, 2.8, "nepal_sunrise")
def price_tag(p, th, t0, d):
    c = P(th)
    end = t0 + d
    tag = "m 0 60 l 60 0 l 420 0 l 420 240 l 60 240 l 0 180"
    swing = "\\org(540,600)\\frz14\\t(0,300,\\frz-8)\\t(300,550,\\frz4)\\t(550,750,\\frz0)"
    e = [ev(t0, end, f"{{\\an5\\pos(540,600)\\bord0\\shad0\\c&HAAAAAA&{fade(0, 160)}\\p1}}{rrect(4, 120, 2)}", 1),
         ev(t0, end, f"{{\\an5\\pos(540,900)\\bord0\\shad0\\c{col(c['primary'])}{swing}{fade(0, 160)}\\p1}}{tag}", 2),
         ev(t0, end, f"{{\\an5\\pos(380,900)\\bord0\\shad0\\c{col(c['card'])}{swing}{fade(0, 160)}\\p1}}{circle(16)}", 3),
         text(t0, end, 570, 830, p["label"], th, "mono", 32, "#FFFFFF", swing + fade(0, 160)),
         text(t0 + 0.2, end, 570, 900, p["old"], th, "title", 60, "#FFFFFF", swing + "\\t(900,1000,\\alpha&H80&)" + fade(0, 160)),
         shape(t0 + 0.9, end, 570, 900, rrect(140, 8, 4), c["accent"], 0, "\\fscx0\\t(0,180,\\fscx100)" + fade(0, 160),
               layer=4),
         text(t0 + 1.1, end, 570, 975, p["new"], th, "title", 80, c["accent"], POP + fade(0, 160), layer=4)]
    return e, [(t0, "whoosh", -18), (t0 + 0.9, "swipe", -14), (t0 + 1.1, "impact", -14)]


@template("tool_stack", "business", "App-style tiles pop in a row with names (your tool stack).",
          {"tools": [["CL", "Claude"], ["FF", "ffmpeg"], ["DR", "Resolve"], ["YT", "YouTube"]]}, 3.0, "ai_business")
def tool_stack(p, th, t0, d):
    c = P(th)
    end = t0 + d
    n = len(p["tools"])
    palette = [c["accent"], c["primary"], "#2EC4B6", "#FF006E", "#8338EC"]
    e = [text(t0, end, 540, 780, "MY STACK", th, "mono", 44, c["accent"], fade(120, 160), bord=3, bcol=c["dark"])]
    cues = []
    for i, (ab, name) in enumerate(p["tools"]):
        x = 540 + (i - (n - 1) / 2) * 220
        a = t0 + 0.2 + i * 0.18
        e.append(shape(a, end, x, 940, rrect(170, 170, 42), palette[i % len(palette)], 0, POP + fade(0, 160)))
        e.append(text(a, end, x, 940, ab, th, "title", 64, "#FFFFFF", POP + fade(0, 160)))
        e.append(text(a + 0.1, end, x, 1070, name, th, "body", 34, c["text"], fade(120, 160), bord=3, bcol=c["dark"]))
        cues.append((a, "pop", -16))
    return e, cues


# ------------------------------------------------------------- outro 2
@template("part_two", "outro", "'PART 2' card with a pulsing arrow to tease the next video.",
          {"line": "PART 2", "sub": "tomorrow, same time"}, 2.6, "gym_iron")
def part_two(p, th, t0, d):
    c = P(th)
    end = t0 + d
    arrow = "m 0 0 l 50 40 l 0 80 l 0 55 l -60 55 l -60 25 l 0 25"
    pulse = "".join(f"\\t({300 + k * 400},{500 + k * 400},\\fscx120)\\t({500 + k * 400},{700 + k * 400},\\fscx100)"
                    for k in range(5))
    return [shape(t0, end, 540, 940, rrect(640, 300, 40), c["primary"], 0, POP + fade(0, 160)),
            text(t0 + 0.1, end, 480, 900, p["line"], th, "title", 120, "#FFFFFF", POP + fade(0, 160)),
            shape(t0 + 0.2, end, 780, 900, arrow, c["accent"], 0, pulse + fade(0, 160), layer=3),
            text(t0 + 0.3, end, 540, 1020, p["sub"], th, "body", 44, "#FFFFFF", fade(150, 160))], \
        [(t0, "impact", -14), (t0 + 0.3, "swipe", -18)]


@template("watch_again", "outro", "Circular replay arrow spins with 'watch it again'.",
          {"line": "watch it again"}, 2.4, "clean_minimal")
def watch_again(p, th, t0, d):
    c = P(th)
    end = t0 + d
    cx, cy = 540, 880
    arc = []
    for k in range(0, 300, 12):
        a = math.radians(k)
        arc.append(f"m {math.cos(a) * 120 - 10:.0f} {math.sin(a) * 120 - 10:.0f} l {math.cos(a) * 120 + 10:.0f} "
                   f"{math.sin(a) * 120 - 10:.0f} {math.cos(a) * 120 + 10:.0f} {math.sin(a) * 120 + 10:.0f} "
                   f"{math.cos(a) * 120 - 10:.0f} {math.sin(a) * 120 + 10:.0f}")
    a = math.radians(300)
    hx, hy = math.cos(a) * 120, math.sin(a) * 120
    arc.append(f"m {hx - 30:.0f} {hy - 10:.0f} l {hx + 40:.0f} {hy - 25:.0f} l {hx + 10:.0f} {hy + 45:.0f}")
    return [ev(t0, end, f"{{\\an5\\pos({cx},{cy})\\org({cx},{cy})\\bord0\\shad0\\c{col(c['accent'])}"
                        f"\\t(0,{ms(d)},\\frz-540){fade(150, 160)}\\p1}}{' '.join(arc)}", 2),
            text(t0 + 0.2, end, 540, 1080, p["line"], th, "title", 64, c["text"], fade(150, 160), bord=4,
                 bcol="#FFFFFF")], [(t0, "whoosh", -16)]


# ---------------------------------------------------------------- API
def render_overlay(name, params, theme, t0, dur=None):
    t = REGISTRY[name]
    p = dict(t["defaults"])
    p.update(params or {})
    d = dur or t["dur"]
    return t["fn"](p, theme, t0, d)


def ass_header(theme):
    return f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Base,{theme['fonts']['body']['name']},60,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,60,60,60,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
