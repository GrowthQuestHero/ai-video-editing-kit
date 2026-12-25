"""Render a short preview clip (with sound) for every template, plus gallery sheets.

  python3 templates/preview.py            all templates + theme cards + GALLERY.jpg
  python3 templates/preview.py rep_counter --theme nepal_sunrise
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT))
from kit import render as R  # noqa: E402
from templates import library as L  # noqa: E402

FONTS = KIT / "assets" / "fonts"
SFX = KIT / "assets" / "sfx"
BGS = KIT / "assets" / "backgrounds"
OUT = KIT / "previews"
STYLES = KIT / "styles"


def theme(name):
    return json.loads((STYLES / f"{name}.json").read_text())


def background(th):
    """Soft vertical gradient with film grain, made from scratch."""
    BGS.mkdir(parents=True, exist_ok=True)
    out = BGS / f"{th['name']}.png"
    if out.exists():
        return out
    h, w = 1920, 1080
    c1 = np.array([int(th["palette"]["bg1"][i:i + 2], 16) for i in (1, 3, 5)], float)
    c2 = np.array([int(th["palette"]["bg2"][i:i + 2], 16) for i in (1, 3, 5)], float)
    y = np.linspace(0, 1, h)[:, None, None]
    x = np.linspace(-1, 1, w)[None, :, None]
    img = c1 * (1 - y) + c2 * y
    img = img * (1 - 0.18 * (x ** 2))                    # gentle vignette
    img += np.random.default_rng(7).normal(0, 4, (h, w, 1))
    img = np.clip(img, 0, 255).astype(np.uint8)
    img = np.broadcast_to(img, (h, w, 3)).copy()
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}",
                    "-i", "-", str(out)], input=img.tobytes(), check=True)
    return out


def silhouette(dur):
    """Grey stand-in for the talking head so overlay placement can be judged."""
    body = L.rrect(620, 700, 300)
    return [L.ev(0, dur, f"{{\\an8\\pos(540,1300)\\bord0\\shad0\\c&H808080&\\1a&HB0&\\p1}}{body}", 0),
            L.ev(0, dur, f"{{\\an5\\pos(540,1050)\\bord0\\shad0\\c&H808080&\\1a&HB0&\\p1}}{L.circle(190)}", 0)]


def mix_audio(cues, dur, path):
    sr = R.SR
    mix = np.zeros((int(sr * (dur + 0.5)), 2), np.float32)
    for at, name, gain in cues:
        f = SFX / f"{name}.wav"
        if not f.exists():
            continue
        fx = R._read_wav(f) * (10 ** (gain / 20))
        s = max(0, int(at * sr))
        e = min(len(mix), s + len(fx))
        if e > s:
            mix[s:e] += fx[: e - s]
    R._write_wav(path, mix[: int(sr * dur)])


def preview(name, theme_name=None, out_dir=OUT, lead=0.3, tail=0.4, scale=540):
    t = L.REGISTRY[name]
    th = theme(theme_name or t["theme"])
    dur = lead + t["dur"] + tail
    events, cues = L.render_overlay(name, {}, th, lead)
    work = out_dir / "_work"
    work.mkdir(parents=True, exist_ok=True)
    ass = work / f"{name}.ass"
    ass.write_text(L.ass_header(th) + "\n".join(silhouette(dur) + events) + "\n", encoding="utf-8")
    wav = work / f"{name}.wav"
    mix_audio(cues, dur, wav)
    out_dir.mkdir(parents=True, exist_ok=True)
    mp4 = out_dir / f"{t['group']}__{name}.mp4"
    bg = background(th)
    R.run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-framerate", "30", "-i", str(bg), "-i", str(wav),
           "-t", f"{dur:.2f}", "-vf", f"ass={ass}:fontsdir={FONTS},scale={scale}:-2",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", str(mp4)])
    still = work / f"{name}.jpg"
    at = lead + t["dur"] * (0.5 if name == "color_wipe" else 0.72)
    R.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{at:.2f}", "-i", str(mp4), "-frames:v", "1",
           "-vf", "scale=270:480", str(still)])
    return mp4, still, cues


def theme_card(name, out_dir=OUT):
    th = theme(name)
    p, c = th["palette"], th["captions"]
    light = sum(int(p["bg1"][i:i + 2], 16) for i in (1, 3, 5)) > 450
    ink = p["card_text"] if light else p["text"]
    lines = [L.text(0, 2, 540, 300, name.replace("_", " ").upper(), th, "title", 80, ink, bord=0)]
    for i, k in enumerate(["primary", "accent", "card", "card_text"]):
        x = 240 + i * 200
        lines.append(L.shape(0, 2, x, 470, L.circle(70), p[k], 0, "\\bord4\\3c&HFFFFFF&"))
    lines.append(L.shape(0, 2, 540, 820, L.rrect(860, 420, 40), p["card"], 0))
    lines.append(L.text(0, 2, 540, 720, "Title font", th, "title", 80, p["card_text"]))
    lines.append(L.text(0, 2, 540, 830, "Body font for lists and labels", th, "body", 44, p["card_text"]))
    lines.append(L.text(0, 2, 540, 920, "06:12 AM · DAY 47", th, "mono", 44, p["primary"]))
    hi = L.col(c["highlight"])
    word = lambda s: s.upper() if c.get("uppercase", True) else s
    lines.append(L.ev(0, 2, f"{{\\an5\\pos(540,1360)\\fn{c['font']}\\b{c.get('weight', 700)}\\fs{c['size']}"
                            f"\\c{L.col(c['color'])}\\bord{c['outline']}\\3c&H000000&\\shad3}}"
                            f"{word('one')} {{\\c{hi}}}{word('percent')}{{\\c{L.col(c['color'])}}} {word('better')}", 3))
    lines.append(L.text(0, 2, 540, 1500, "caption style", th, "mono", 34, ink))
    lines.append(L.text(0, 2, 540, 1700, th["description"], th, "body", 34, ink, "\\q0"))
    work = out_dir / "_work"
    work.mkdir(parents=True, exist_ok=True)
    ass = work / f"theme_{name}.ass"
    ass.write_text(L.ass_header(th) + "\n".join(lines) + "\n", encoding="utf-8")
    out = out_dir / f"THEME__{name}.jpg"
    R.run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", str(background(th)), "-frames:v", "1",
           "-vf", f"ass={ass}:fontsdir={FONTS},scale=540:-2", str(out)])
    return out


def sheet(images, labels, out, cols=6):
    work = out.parent / "_work"
    tiles = []
    for i, (img, lab) in enumerate(zip(images, labels)):
        tile = work / f"tile_{i:03d}.jpg"
        R.run(["ffmpeg", "-y", "-v", "error", "-i", str(img), "-vf",
               f"scale=270:480,pad=270:530:0:0:white,drawtext=fontfile={FONTS / 'Poppins-Bold.ttf'}:"
               f"text='{lab}':fontsize=18:fontcolor=black:x=(w-tw)/2:y=495", str(tile)])
        tiles.append(tile)
    if len(tiles) % cols:
        blank = work / "tile_blank.jpg"
        R.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "color=white:s=270x530", "-frames:v", "1",
               str(blank)])
        while len(tiles) % cols:
            tiles.append(blank)
    rows = len(tiles) // cols
    lst = work / "tiles.txt"
    lst.write_text("".join(f"file '{t}'\n" for t in tiles))
    R.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
           "-vf", f"tile={cols}x{rows}:padding=6:color=white", "-frames:v", "1", str(out)])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("name", nargs="?")
    ap.add_argument("--theme")
    a = ap.parse_args()
    from kit import sfx
    if not (SFX / "whoosh.wav").exists():
        sfx.build_all(SFX)
    if a.name:
        print(preview(a.name, a.theme)[0])
        return
    stills, labels, index = [], [], []
    for name, t in L.REGISTRY.items():
        mp4, still, cues = preview(name)
        stills.append(still)
        labels.append(name)
        index.append({"name": name, "group": t["group"], "theme": t["theme"], "seconds": t["dur"],
                      "desc": t["desc"], "params": t["defaults"], "preview": f"previews/{mp4.name}",
                      "sounds": sorted({c[1] for c in cues})})
        print("ok", name)
    sheet(stills, labels, OUT / "GALLERY.jpg")
    cards = [theme_card(p.stem) for p in sorted(STYLES.glob("*.json")) if "palette" in json.loads(p.read_text())]
    sheet(cards, [c.stem.replace("THEME__", "") for c in cards], OUT / "THEMES.jpg", cols=3)
    (KIT / "templates" / "index.json").write_text(json.dumps(index, indent=1))
    print(OUT / "GALLERY.jpg")


if __name__ == "__main__":
    main()
