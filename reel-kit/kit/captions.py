"""Word-timed, animated captions written as an .ass file (burned in by ffmpeg/libass).

Words are mapped from source time to the cut timeline, grouped into short
chunks, and each chunk pops in; the word being spoken is highlighted.
"""
import re


def _ass_time(t):
    t = max(0.0, t)
    h = int(t // 3600)
    m = int(t % 3600 // 60)
    s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def _ass_color(hex_rgb, alpha=0):
    h = hex_rgb.lstrip("#")
    r, g, b = h[0:2], h[2:4], h[4:6]
    return f"&H{alpha:02X}{b}{g}{r}".upper()


def map_words(words, segments):
    """Source-time words -> output-time words, dropping anything that was cut."""
    out, cum = [], 0.0
    segs = [s for s in segments if s.get("keep", True)]
    starts = []
    for s in segs:
        starts.append(cum)
        cum += s["end"] - s["start"]
    for w in words:
        mid = (w["start"] + w["end"]) / 2
        for s, c in zip(segs, starts):
            if s["start"] <= mid < s["end"]:
                a = c + max(0.0, w["start"] - s["start"])
                b = c + min(s["end"], w["end"]) - s["start"]
                out.append({"word": w["word"], "start": a, "end": max(b, a + 0.06)})
                break
    return out


def chunk(words, max_words=3, max_gap=0.35, max_chars=18):
    chunks, cur = [], []
    for w in words:
        text_len = sum(len(x["word"]) + 1 for x in cur) + len(w["word"])
        if cur and (len(cur) >= max_words or w["start"] - cur[-1]["end"] > max_gap or text_len > max_chars
                    or re.search(r"[.!?,]$", cur[-1]["word"])):
            chunks.append(cur)
            cur = []
        cur.append(w)
    if cur:
        chunks.append(cur)
    return chunks


def build_ass(words, segments, style, out_path):
    c = style["captions"]
    W, H = style["width"], style["height"]
    mapped = map_words(words, segments)
    groups = chunk(mapped, c.get("max_words", 3))
    base, hi, edge = _ass_color(c["color"]), _ass_color(c["highlight"]), _ass_color(c["outline_color"])
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,{c['font']},{c['size']},{base},{base},{edge},&H96000000,0,0,0,0,100,100,1,0,1,{c['outline']},{c.get('shadow', 3)},2,60,60,{c['margin_v']},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = []
    for gi, g in enumerate(groups):
        end_all = groups[gi + 1][0]["start"] if gi + 1 < len(groups) else g[-1]["end"] + 0.3
        end_all = min(end_all, g[-1]["end"] + 0.6)
        for wi, w in enumerate(g):
            a = w["start"] if wi else g[0]["start"]
            b = g[wi + 1]["start"] if wi + 1 < len(g) else end_all
            parts = []
            for k, x in enumerate(g):
                t = x["word"].upper() if c.get("uppercase", True) else x["word"]
                t = t.replace("{", "(").replace("}", ")")
                parts.append(f"{{\\c{hi}}}{t}{{\\c{base}}}" if k == wi else t)
            anim = f"{{\\b{c.get('weight', 700)}}}"
            if wi == 0:   # pop in: 78% -> 108% -> 100%
                anim += "{\\fscx78\\fscy78\\t(0,90,\\fscx108\\fscy108)\\t(90,170,\\fscx100\\fscy100)}"
            lines.append(f"Dialogue: 0,{_ass_time(a)},{_ass_time(b)},Cap,,0,0,0,,{anim}{' '.join(parts)}")
    out_path.write_text(head + "\n".join(lines) + "\n", encoding="utf-8")
    return len(groups), len(mapped)
