"""J5 motion renderer (and J4 stills): beats -> picture + graphics + zoom, one resumable file per beat.

Inputs (all written by Claude, checked by this script):
  cut   = 02_cut.json   list of clips {file, src_in, src_out, text, sec, [cropx], [audio]}
  beats = 03_beats.json list of beats  {clip_start, clip_end, picture, treatment, zoom, sfx, graphics: [..]}
          (the Day 4 list form [c0, c1, picture, treatment, graphic, zoom, sfx, ...] is read too)
picture:   "A" (master camera) | "B"/"C" (other angles, synced by offset) | "SCREEN"
treatment: AR | AR+CAP | AR+SIDE (graphics on the camera picture), CANVAS (mint canvas + face card),
           SCREEN (screen recording crop + face card), CHAPTER (full-frame chapter card)
zoom:      "" | "push" (100->108 %) | "punch" (115 %)
Voice is always the master angle's sound of the cut clips (clip "audio": false = silent, e.g. gym music rights).
"""
import json, os, re, subprocess, sys

import mmv_gfx as G

FF = ["ffmpeg", "-nostdin", "-hide_banner", "-v", "error", "-y"]


def _run(cmd):
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if r.returncode:
        sys.exit("ffmpeg failed:\n" + " ".join(cmd)[:3000] + "\n" + r.stderr[-2000:])


def load_beats(path):
    out = []
    for b in json.load(open(path)):
        if isinstance(b, dict):
            out.append(b)
            continue
        b = list(b) + [""] * 9
        out.append(dict(clip_start=b[0], clip_end=b[1], picture=b[2], treatment=b[3], graphic_note=b[4],
                        zoom=b[5], sfx=b[6], graphics=[]))
    for b in out:
        z = str(b.get("zoom", "")).lower()
        b["zoom"] = "punch" if "punch" in z else ("push" if "push" in z else "")
        b.setdefault("graphics", [])
        if not b["graphics"] and b.get("graphic_note"):  # Day 4 note: cap "text"
            mm = re.match(r'\s*cap\s+"(.+)"', str(b["graphic_note"]))
            if mm:
                b["graphics"] = [{"type": "caption", "text": mm.group(1)}]
    return out


def _src(proj, name):
    return name if os.path.isabs(name) else os.path.join(proj["src"], name)


def beat_clips(proj, cut, b):
    return cut[int(b["clip_start"]):int(b["clip_end"]) + 1]


def beat_len(cut, b):
    return sum(c["b"] - c["a"] for c in cut[int(b["clip_start"]):int(b["clip_end"]) + 1])


def _cover(W, H, cropx=0.5):
    return (f"scale={W}:{H}:force_original_aspect_ratio=increase,"
            f"crop={W}:{H}:(iw-{W})*{cropx}:(ih-{H})/2,setsar=1")


def render_beat(proj, cut, b, out, W, H, fps=30, still_t=None, grade=None):
    """Render one beat to `out` (mp4), or one frame at still_t seconds into the beat to `out` (jpg/png)."""
    clips = beat_clips(proj, cut, b)
    D = sum(c["b"] - c["a"] for c in clips)
    pic = str(b.get("picture", "A")).upper()
    treat = str(b.get("treatment", "AR")).upper()
    tmpdir = os.path.join(os.path.dirname(out), "_tmp", os.path.splitext(os.path.basename(out))[0])
    os.makedirs(tmpdir, exist_ok=True)
    inputs, fc, n = [], [], 0

    def add_input(args):
        nonlocal n
        inputs.extend(args)
        n += 1
        return n - 1

    # --- camera/screen picture (vbase), and voice (abase)
    angles = proj.get("angles", {})
    offs = proj.get("offsets", {})
    cam = pic if pic in angles else "A"
    vlabels, alabels = [], []
    for i, c in enumerate(clips):
        off = float(offs.get(cam, 0.0)) if cam != "A" else 0.0
        vi = add_input(["-ss", f"{c['a'] + off:.3f}", "-t", f"{c['b'] - c['a']:.3f}", "-i", _src(proj, angles.get(cam, c["file"]) if cam != "A" else c["file"])])
        fc.append(f"[{vi}:v]fps={fps},{_cover(W, H, c.get('cropx', 0.5))},trim=duration={c['b'] - c['a']:.3f},setpts=PTS-STARTPTS[v{i}]")
        vlabels.append(f"[v{i}]")
        if cam != "A":
            ai = add_input(["-ss", f"{c['a']:.3f}", "-t", f"{c['b'] - c['a']:.3f}", "-i", _src(proj, c["file"])])
        else:
            ai = vi
        vol = "1" if c.get("audio", proj.get("camera_audio", True)) else "0"
        fc.append(f"[{ai}:a]aresample=48000,aformat=channel_layouts=stereo,volume={vol},atrim=duration={c['b'] - c['a']:.3f},"
                  f"asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st={max(0, c['b'] - c['a'] - 0.012):.3f}:d=0.012[a{i}]")
        alabels.append(f"[a{i}]")
    fc.append("".join(vlabels) + f"concat=n={len(clips)}:v=1:a=0[cam]")
    fc.append("".join(alabels) + f"concat=n={len(clips)}:v=0:a=1[voice]")
    cur = "cam"
    if grade:
        fc.append(f"[{cur}]{grade}[gr]")
        cur = "gr"
    nf = max(1, int(round(D * fps)))
    if b.get("zoom") == "push" and treat not in ("CANVAS", "SCREEN", "CHAPTER"):
        fc.append(f"[{cur}]scale={W * 2}:{H * 2},zoompan=z='1+0.08*in/{nf}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
                  f":d=1:s={W}x{H}:fps={fps}[zm]")
        cur = "zm"
    elif b.get("zoom") == "punch" and treat not in ("CANVAS", "SCREEN", "CHAPTER"):
        fc.append(f"[{cur}]crop=iw/1.15:ih/1.15,scale={W}:{H},setsar=1[zm]")
        cur = "zm"

    # --- treatments that replace the camera picture
    if treat in ("CANVAS", "SCREEN", "CHAPTER"):
        face = cur
        if treat == "CHAPTER":
            g = next((g for g in b["graphics"] if g["type"] == "chapter"), {"type": "chapter", "title": ""})
            p = os.path.join(tmpdir, "chapter.png")
            G.render(g, W, H).convert("RGB").save(p)
            bi = add_input(["-loop", "1", "-framerate", str(fps), "-t", f"{D:.3f}", "-i", p])
            fc.append(f"[{bi}:v]format=yuv420p,setsar=1[bg]")
            fc.append(f"[{face}]nullsink")
            cur = "bg"
        else:
            if treat == "CANVAS":
                p = os.path.join(tmpdir, "canvas.png")
                G.canvas(W, H).save(p)
                bi = add_input(["-loop", "1", "-framerate", str(fps), "-t", f"{D:.3f}", "-i", p])
                fc.append(f"[{bi}:v]format=yuv420p,setsar=1[bg]")
            else:
                s = b["screen"]  # {"file", "t", "rect": [x0, y0, x1, y1] fractions of the recording}
                r = s.get("rect", [0, 0, 1, 1])
                si = add_input(["-ss", f"{float(s.get('t', 0)):.3f}", "-t", f"{D:.3f}", "-i", _src(proj, s["file"])])
                fc.append(f"[{si}:v]fps={fps},crop=iw*{r[2] - r[0]}:ih*{r[3] - r[1]}:iw*{r[0]}:ih*{r[1]},"
                          f"{_cover(W, H)}[bg]")
            ov, hole, (x, y, fw, fh) = G.face_card_parts(W, H, proj.get("day_label", ""))
            po, ph = os.path.join(tmpdir, "facecard.png"), os.path.join(tmpdir, "facehole.png")
            ov.save(po)
            hole.save(ph)
            oi = add_input(["-loop", "1", "-framerate", str(fps), "-t", f"{D:.3f}", "-i", po])
            hi = add_input(["-loop", "1", "-framerate", str(fps), "-t", f"{D:.3f}", "-i", ph])
            fb = proj.get("facebox", {}).get(cam)  # [x0,y0,x1,y1] fractions of the camera frame
            if fb:
                cx, cy = (fb[0] + fb[2]) / 2, (fb[1] + fb[3]) / 2
                hh = min(1.0, (fb[3] - fb[1]) * 2.2)
                crop = f"crop=ih*{hh}*{fw / fh}:ih*{hh}:max(0\\,min(iw-ow\\,iw*{cx}-ow/2)):max(0\\,min(ih-oh\\,ih*{cy}-oh/2))"
            else:
                r_ = fw / fh  # works for 16:9 and for an already vertical (9:16) camera picture
                crop = f"crop=min(iw\\,ih*{r_}):min(ih\\,iw/{r_})"
            fc.append(f"[{face}]{crop},scale={fw}:{fh},setsar=1,format=rgba[fv]")
            fc.append(f"[{hi}:v]format=gray,scale={fw}:{fh}[fm]")
            fc.append("[fv][fm]alphamerge[fa]")
            fc.append(f"[bg][{oi}:v]overlay=0:0[bg2]")
            fc.append(f"[bg2][fa]overlay={x}:{y}[cv]")
            cur = "cv"

    # --- graphics: fade + 40 px ease-out slide in (300 ms), fade out 200 ms
    report = []
    fbpx = None
    fb = proj.get("facebox", {}).get(cam)
    if fb and treat not in ("CANVAS", "SCREEN", "CHAPTER"):
        # face box is in fractions of the 16:9 camera frame; map it through the cover-scale + crop (9:16 too)
        sc = max(W / 16, H / 9)
        sw, shh = 16 * sc, 9 * sc
        cx = clips[0].get("cropx", 0.5)
        ox, oy = (sw - W) * cx, (shh - H) / 2
        fbpx = (max(0, fb[0] * sw - ox), max(0, fb[1] * shh - oy), min(W, fb[2] * sw - ox), min(H, fb[3] * shh - oy))
    for k, g in enumerate(x for x in b["graphics"] if x["type"] != "chapter"):
        img = G.render(g, W, H)
        cover = G.overlap(img, fbpx)
        report.append({"type": g["type"], "text": g.get("text") or g.get("big") or g.get("lines"), "face_overlap": round(cover, 3)})
        p = os.path.join(tmpdir, f"g{k}.png")
        img.save(p)
        t0 = float(g.get("t0", 0.15))
        t1 = float(g.get("t1", D - 0.05))
        t1 = min(t1, D)
        gi = add_input(["-loop", "1", "-framerate", str(fps), "-t", f"{D:.3f}", "-i", p])
        fc.append(f"[{gi}:v]format=rgba,fade=t=in:st={t0:.3f}:d=0.3:alpha=1,"
                  f"fade=t=out:st={max(t0 + 0.3, t1 - 0.2):.3f}:d=0.2:alpha=1[g{k}]")
        fc.append(f"[{cur}][g{k}]overlay=x=0:y='40*pow(1-min(1\\,max(0\\,(t-{t0:.3f})/0.35))\\,3)':"
                  f"enable='between(t\\,{t0:.3f}\\,{t1:.3f})'[o{k}]")
        cur = f"o{k}"
    fc.append(f"[{cur}]format=yuv420p[vout]")
    graph = ";".join(fc)
    if still_t is not None:
        graph += ";[voice]anullsink"
        _run(FF + inputs + ["-filter_complex", graph, "-map", "[vout]", "-ss", f"{still_t:.3f}", "-frames:v", "1",
                            "-update", "1", "-q:v", "2", out])
    else:
        tmp = out + ".part.mp4"
        _run(FF + inputs + ["-filter_complex", graph, "-map", "[vout]", "-map", "[voice]", "-t", f"{D:.3f}",
                            *__import__("mmv").venc(W, H), "-r", str(fps),
                            "-c:a", "pcm_s16le", "-ar", "48000", "-video_track_timescale", "15360", tmp])
        os.replace(tmp, out)
    return D, report


def render_all(proj, cut, beats, outdir, W, H, fps, budget_s, grade=None):
    """Resumable: beats already rendered are skipped. Returns (done, total, facecheck rows)."""
    import time
    t0 = time.time()
    os.makedirs(outdir, exist_ok=True)
    rows = []
    done = 0
    for i, b in enumerate(beats):
        p = os.path.join(outdir, f"b{i:04d}.mov")
        rp = p + ".json"
        if os.path.exists(p) and os.path.exists(rp):
            rows.append(json.load(open(rp)))
            done += 1
            continue
        if budget_s and time.time() - t0 > budget_s:
            break
        D, rep = render_beat(proj, cut, b, p, W, H, fps, grade=grade)
        row = {"beat": i, "dur": round(D, 3), "graphics": rep}
        json.dump(row, open(rp, "w"))
        rows.append(row)
        done += 1
    return done, len(beats), rows


def concat(outdir, n, out, fps=30):
    lst = os.path.join(outdir, "list.txt")
    with open(lst, "w") as fh:
        for i in range(n):
            fh.write(f"file 'b{i:04d}.mov'\n")
    _run(FF + ["-f", "concat", "-safe", "0", "-i", lst, "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
               "-movflags", "+faststart", out])
