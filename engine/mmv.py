#!/usr/bin/env python3
"""mmv.py - the repeatable steps of the creator's "make-my-video" edit system, as one script.

Only needs python3 + ffmpeg/ffprobe (numpy only for `sync`). Installs nothing.
Never deletes or overwrites: every output gets a new name (_v2, _v3 ...) unless you pass --force,
and `organize` only MOVES files into READY_TO_UPLOAD / older_versions.

Long renders stop themselves after --budget seconds (default 140) and pick up where they left
off when you run the same command again (the Mac VM kills commands after ~150 s).

make-my-video flow (one project, seven jobs, approval gate after each): see README.md and mmv_flow.py
  init / status / approve / job1 ... job7 / qc / manifest

Tool commands (run `python3 mmv.py <command> -h` for options):
  probe      DAYFOLDER                      list every video/audio/image -> FOOTAGE_LIST.md + .json   (Job 1)
  sync       MASTER OTHER [OTHER...]        audio offset of each file vs the master take              (Job 1)
  cut        CUT.json OUT.mp4 --src DIR     render a cut list to a talking-only preview (resumable)  (Job 2)
  pacing     BEATS.json CUT.json            pacing check of a beat map (hook 1.5-3 s, max 6 s plain)  (Job 3)
  sheet      VIDEO OUT.jpg                  contact sheet: 1 frame every N s with timestamps (QC)     (Jobs 5-7)
  loud       FILE [FILE...]                 integrated LUFS, true peak, loudness range                (Jobs 6-7)
  master     IN OUT.wav                     two-pass loudnorm to -14 LUFS / -1 dBTP (limit -1.5)      (Job 6)
  mux        VIDEO AUDIO OUT.mp4            put the final mix on the picture (AAC 320k 48 kHz)        (Jobs 6-7)
  encode4k   IN OUT.mp4                     4K H.264 CRF17 final, in resumable chunks + concat        (Job 7)
  logo       VIDEO LOGO OUT.mp4             round channel-logo badge (bottom-left; --short = top-left)(Job 7)
  split      BIGFILE                        24 MB parts + md5 for moving big files                    (Job 7)
  join       FIRST_PART                     join the parts back and check md5                          (Job 7)
  organize   DAYxx_FINAL                    finals -> READY_TO_UPLOAD, earlier versions -> older_versions (Job 7)
"""
import argparse, glob, hashlib, json, os, re, shutil, subprocess, sys, time

# Prefer the full ffmpeg build (drawtext/libass) when it is installed; the plain Homebrew one lacks them.
if os.path.isdir("/opt/homebrew/opt/ffmpeg-full/bin"):
    os.environ["PATH"] = "/opt/homebrew/opt/ffmpeg-full/bin:" + os.environ.get("PATH", "")

VIDEO_EXT = {".mp4", ".mov", ".m4v", ".mkv", ".mts"}
AUDIO_EXT = {".wav", ".mp3", ".m4a", ".aac", ".flac"}
IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp", ".heic"}


# ---------- helpers ----------
def run(cmd, quiet=True, cwd=None):
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, cwd=cwd)
    if r.returncode != 0:
        sys.exit("ffmpeg failed:\n" + " ".join(cmd) + "\n" + r.stderr[-1500:])
    return r


def ff(*args):
    return ["ffmpeg", "-nostdin", "-hide_banner", "-v", "error", "-y", *args]


# RENDER RULES (the creator 16 Dec, keep the Mac cool): finals 1080p30, 4K only when he writes "4K" in his command
# (job7 --4k / encode4k --res 4k / MMV_RES=4k). Every encode uses h264_videotoolbox (Mac hardware encoder).
def res4k():
    return os.environ.get("MMV_RES", "1080").lower() in ("4k", "2160")


def final_wh(vertical=False):
    w, h = (3840, 2160) if res4k() else (1920, 1080)
    return (h, w) if vertical else (w, h)


def venc(w, h):
    """Video encoder args: h264_videotoolbox at a bitrate for the frame size. Off a Mac (cloud sandbox tests only)
    there is no VideoToolbox, so it falls back to libx264 and says so."""
    px = w * h
    mb = 3 if px <= 960 * 540 else 6 if px <= 1280 * 720 else 12 if px <= 1920 * 1080 else 40
    if sys.platform == "darwin":
        return ["-c:v", "h264_videotoolbox", "-b:v", f"{mb}M", "-maxrate", f"{mb * 3 // 2}M", "-bufsize", f"{mb * 2}M",
                "-profile:v", "high", "-pix_fmt", "yuv420p"]
    print("note: not a Mac, no VideoToolbox here: using libx264 (test only)", file=sys.stderr)
    return ["-c:v", "libx264", "-preset", "veryfast", "-b:v", f"{mb}M", "-profile:v", "high", "-pix_fmt", "yuv420p"]


def safe_out(path, force=False):
    """Never overwrite: foo.mp4 -> foo_v2.mp4 -> foo_v3.mp4 ..."""
    if force or not os.path.exists(path):
        return path
    base, ext = os.path.splitext(path)
    base = re.sub(r"_v\d+$", "", base)
    n = 2
    while os.path.exists(f"{base}_v{n}{ext}"):
        n += 1
    return f"{base}_v{n}{ext}"


def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", path],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    return json.loads(r.stdout or "{}")


def duration(path):
    return float(probe(path).get("format", {}).get("duration", 0) or 0)


def fps_of(s):
    try:
        a, b = s.get("avg_frame_rate", "0/1").split("/")
        return round(float(a) / float(b), 2) if float(b) else 0
    except Exception:
        return 0


def hms(t):
    t = max(0, t)
    return f"{int(t // 60)}:{t % 60:05.2f}"


class Budget:
    def __init__(self, sec):
        self.t0, self.sec = time.time(), sec

    def over(self):
        return time.time() - self.t0 > self.sec


# ---------- Job 1 ----------
def cmd_probe(a):
    rows = []
    for root, dirs, files in os.walk(a.folder):
        # skip work/output folders so only the raw footage is listed
        dirs[:] = sorted(d for d in dirs if not d.startswith(("_", ".")) and not re.search(r"FINAL|_WORK|older_versions|READY_TO", d))
        for f in sorted(files):
            p = os.path.join(root, f)
            ext = os.path.splitext(f)[1].lower()
            if ext not in VIDEO_EXT | AUDIO_EXT | IMAGE_EXT:
                continue
            info = probe(p)
            v = next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), {})
            au = next((s for s in info.get("streams", []) if s.get("codec_type") == "audio"), {})
            w, h = v.get("width", 0), v.get("height", 0)
            rot = str(v.get("tags", {}).get("rotate", "0"))
            for sd in v.get("side_data_list", []) or []:
                if "rotation" in sd:
                    rot = str(sd["rotation"])
            if rot in ("90", "-90", "270", "-270"):
                w, h = h, w
            img = ext in IMAGE_EXT
            rows.append(dict(path=os.path.relpath(p, a.folder), kind="image" if img else
                             ("video" if v else "audio"), w=w, h=h, fps=fps_of(v) if v and not img else 0,
                             dur=0 if img else round(float(info.get("format", {}).get("duration", 0) or 0), 2),
                             audio=bool(au), mb=round(os.path.getsize(p) / 1e6, 1),
                             orient="vertical" if h > w else ("horizontal" if w else "")))
    out_md = safe_out(os.path.join(a.out or a.folder, "FOOTAGE_LIST.md"), a.force)
    with open(out_md, "w") as fh:
        fh.write(f"# Footage list: {os.path.basename(os.path.abspath(a.folder))}\n\n")
        fh.write("| # | File | Kind | Size | fps | Length | Audio | MB |\n|---|---|---|---|---|---|---|---|\n")
        for i, r in enumerate(rows, 1):
            fh.write(f"| {i} | {r['path']} | {r['kind']} {r['orient']} | {r['w']}x{r['h']} | "
                     f"{r['fps'] or ''} | {hms(r['dur']) if r['dur'] else ''} | {'yes' if r['audio'] else ''} | {r['mb']} |\n")
        tot = sum(r["dur"] for r in rows if r["kind"] == "video")
        fh.write(f"\nTotal video: {hms(tot)} in {sum(r['kind']=='video' for r in rows)} files.\n")
    with open(os.path.splitext(out_md)[0] + ".json", "w") as fh:
        json.dump(rows, fh, indent=1)
    print(open(out_md).read())
    print("saved", out_md)


def _env(path, start, length, sr=4000):
    import numpy as np
    r = subprocess.run(ff("-ss", str(start), "-t", str(length), "-i", path, "-vn", "-ac", "1", "-ar", str(sr),
                          "-f", "s16le", "-"), stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    x = np.frombuffer(r.stdout, dtype=np.int16).astype(np.float32)
    x = x - x.mean() if len(x) else x
    return x / (np.abs(x).max() + 1e-9)


def cmd_sync(a):
    import numpy as np
    sr = 4000
    m = _env(a.master, a.start, a.length, sr)
    for o in a.others:
        x = _env(o, max(0, a.start - a.search), a.length + 2 * a.search, sr)
        n = 1 << int(np.ceil(np.log2(len(m) + len(x))))
        c = np.fft.irfft(np.fft.rfft(x, n) * np.conj(np.fft.rfft(m, n)), n)
        k = int(np.argmax(c))
        if k > n // 2:
            k -= n
        off = k / sr + max(0, a.start - a.search) - a.start  # other_time = master_time + off
        peak = c.max() / (np.sqrt((m ** 2).sum() * (x ** 2).sum()) + 1e-9)
        sure = "good" if peak > 0.25 else ("check" if peak > 0.1 else "NO MATCH")
        print(f"{os.path.basename(o)}: other_time = master_time {off:+.3f} s  (match {peak:.2f}, {sure})")


# ---------- Job 2 ----------
def _load_cut(path):
    c = json.load(open(path))
    if isinstance(c, dict):
        c = c.get("clips") or c.get("cut") or next(v for v in c.values() if isinstance(v, list))
    out = []
    for i, k in enumerate(c):
        if isinstance(k, dict):
            out.append(dict(file=k.get("file") or k.get("src"), a=float(k.get("src_in", k.get("in", 0))),
                            b=float(k.get("src_out", k.get("out", 0))), text=k.get("text", ""), sec=k.get("sec", ""),
                            cropx=float(k.get("cropx", 0.5))))
        else:
            out.append(dict(file=k[0], a=float(k[1]), b=float(k[2]), text="", sec="", cropx=0.5))
    return out


def cmd_cut(a):
    clips = _load_cut(a.cut)
    h = a.height
    w = int(round(h * 16 / 9 / 2)) * 2 if not a.vertical else int(round(h * 9 / 16 / 2)) * 2
    work = os.path.splitext(a.out)[0] + "_pieces"
    os.makedirs(work, exist_ok=True)
    bud = Budget(a.budget)
    for i, c in enumerate(clips):
        p = os.path.join(work, f"c{i:04d}.mp4")
        if os.path.exists(p) and os.path.getsize(p) > 0:
            continue
        if bud.over():
            print(f"PAUSED at clip {i}/{len(clips)}. Run the same command again to continue.")
            return
        src = c["file"] if os.path.isabs(c["file"]) else os.path.join(a.src, c["file"])
        # cropx = where the face is across the frame (0 left, 0.5 centre, 1 right); matters for 9:16
        vf = (f"fps={a.fps},scale={w}:{h}:force_original_aspect_ratio=increase,"
              f"crop={w}:{h}:(iw-{w})*{c['cropx']}:(ih-{h})/2,setsar=1")
        tmp = os.path.join(work, "tmp.mp4")
        run(ff("-ss", f"{c['a']:.3f}", "-i", src, "-t", f"{c['b'] - c['a']:.3f}", "-vf", vf,
               *venc(w, h), "-af", "aresample=48000,afade=t=in:d=0.01", "-c:a", "aac", "-b:a", "160k",
               "-ar", "48000", "-ac", "2", "-video_track_timescale", "15360", tmp))
        os.replace(tmp, p)
    lst = os.path.join(work, "list.txt")
    with open(lst, "w") as fh:
        for i in range(len(clips)):
            fh.write(f"file 'c{i:04d}.mp4'\n")
    out = safe_out(a.out, a.force)
    run(ff("-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", "-movflags", "+faststart", out))
    tot = sum(c["b"] - c["a"] for c in clips)
    print(f"DONE {out}  ({len(clips)} clips, {hms(tot)})")


# ---------- Job 3 ----------
def cmd_pacing(a):
    clips = _load_cut(a.cut)
    beats = json.load(open(a.beats))
    t, rows, bad = 0.0, [], []
    last_pic, last_cut = None, -99
    for n, b in enumerate(beats):
        if isinstance(b, dict):
            c0, c1, pic, treat = b["clip_start"], b["clip_end"], b.get("picture", ""), b.get("treatment", "")
            zoom = b.get("zoom", "")
            graphic = b.get("graphic", "")
        else:
            c0, c1, pic, treat, graphic, zoom = b[0], b[1], b[2], b[3], b[4], b[5]
        zoom = "" if str(zoom).strip() in ("-", "none", "0") else zoom
        graphic = "" if str(graphic).strip() in ("-", "none") else graphic
        d = sum(clips[i]["b"] - clips[i]["a"] for i in range(c0, c1 + 1))
        sec = clips[c0]["sec"]
        plain = str(treat).strip().upper() in ("AR", "A-ROLL", "A-ROLL ONLY", "SCREEN", "SR")
        hook = str(sec).upper().startswith("HOOK") or t < a.hook
        notes = []
        if plain and not zoom and not graphic and d > 6:
            notes.append(f"{d:.1f} s of plain picture (max 6)")
        if hook and d > 3.0 and not graphic and not zoom:
            notes.append(f"hook beat {d:.1f} s with no change (aim 1.5-3)")
        cam = str(pic).strip().upper() in ("A", "B", "C", "D")  # camera angles only, not cards/screens
        if cam and last_pic and pic != last_pic and t - last_cut < 2.0:
            notes.append("camera angle change within 2 s of the last one")
        if cam and pic != last_pic:
            last_cut, last_pic = t, pic
        elif not cam:
            last_pic = None
        rows.append((n, t, d, pic, treat, notes))
        if notes:
            bad.append((n, t, notes))
        t += d
    print(f"{len(beats)} beats, {hms(t)} total, average {t / max(1, len(beats)):.1f} s per beat")
    for n, s, notes in bad:
        print(f"  beat {n} at {hms(s)}: " + "; ".join(notes))
    print("PACING: PASS" if not bad else f"PACING: {len(bad)} beat(s) to fix")


# ---------- QC ----------
def cmd_sheet(a):
    d = duration(a.video)
    t0, t1 = a.start, min(d, a.end or d)
    times = []
    t = t0
    while t < t1:
        times.append(t)
        t += a.every
    times = times[: a.cols * a.max_rows]
    if not times:
        sys.exit("No frames in that time range.")
    rows = (len(times) + a.cols - 1) // a.cols
    tmpd = os.path.abspath(os.path.splitext(a.out)[0] + "_frames")
    os.makedirs(tmpd, exist_ok=True)
    for i, t in enumerate(times):
        run(ff("-ss", f"{t:.2f}", "-i", os.path.abspath(a.video), "-frames:v", "1", "-vf",
               f"scale={a.tile}:-2,drawtext=text='{hms(t).replace(':', chr(92) + ':')}':x=6:y=6:fontsize=20:"
               f"fontcolor=white:box=1:boxcolor=black@0.6:expansion=none", "-update", "1", f"f{i:04d}.jpg"), cwd=tmpd)
    out = os.path.abspath(safe_out(a.out, a.force))
    # run inside the frames folder: a "%" in a folder name (e.g. "1% Better Media") breaks ffmpeg image patterns
    run(ff("-framerate", "1", "-i", "f%04d.jpg", "-vf", f"tile={a.cols}x{rows}:padding=4",
           "-frames:v", "1", "-q:v", "3", "-update", "1", "_sheet.jpg"), cwd=tmpd)
    os.replace(os.path.join(tmpd, "_sheet.jpg"), out)
    print("saved", out, f"({len(times)} frames, every {a.every} s)")


def loud_stats(path, ss=None, t=None):
    cmd = ["ffmpeg", "-nostdin", "-hide_banner"]
    if ss is not None:
        cmd += ["-ss", str(ss)]
    cmd += ["-i", path]
    if t is not None:
        cmd += ["-t", str(t)]
    cmd += ["-vn", "-af", "loudnorm=I=-14:TP=-1:LRA=11:print_format=json", "-f", "null", "-"]
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    j = json.loads(r.stderr[r.stderr.rfind("{"):r.stderr.rfind("}") + 1])
    return j


def cmd_loud(a):
    for f in a.files:
        j = loud_stats(f, a.start, a.length)
        i, tp = float(j["input_i"]), float(j["input_tp"])
        ok = "PASS" if abs(i + 14) <= 1 and tp <= -1.0 else "CHECK"
        print(f"{os.path.basename(f)}: {i:.1f} LUFS, true peak {tp:.1f} dBTP, LRA {float(j['input_lra']):.1f}  "
              f"[{ok} vs -14 LUFS / -1 dBTP]")


def cmd_master(a):
    """Gain to the target, then a true-peak limiter; corrects the gain once more if needed."""
    out = safe_out(a.out, a.force)
    lim = 10 ** ((a.tp - 0.5) / 20)  # -1.5 dBTP: the AAC encode later adds a little overshoot
    gain = a.lufs - float(loud_stats(a.inp)["input_i"])
    for _ in range(6):
        # limit at 4x oversampling so inter-sample (true) peaks are caught, not only sample peaks
        af = (f"aresample=192000,aformat=channel_layouts=stereo,volume={gain:.2f}dB,"
              f"alimiter=limit={lim:.4f}:attack=5:release=80:level=false,aresample=48000")
        run(ff("-i", a.inp, "-vn", "-af", af, "-ar", "48000", "-c:a", "pcm_s24le", out))
        j2 = loud_stats(out)
        miss = a.lufs - float(j2["input_i"])
        over = float(j2["input_tp"]) - (a.tp - 0.5)
        if abs(miss) < 0.3 and over <= 0:
            break
        gain += miss
        if over > 0:
            lim *= 10 ** (-(over + 0.1) / 20)
    print(f"saved {out}: {float(j2['input_i']):.1f} LUFS, {float(j2['input_tp']):.1f} dBTP")


def cmd_mux(a):
    out = safe_out(a.out, a.force)
    run(ff("-i", a.video, "-i", a.audio, "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac",
           "-b:a", "320k", "-ar", "48000", "-shortest", "-movflags", "+faststart", out))
    print("saved", out, hms(duration(out)))


# ---------- Job 7 ----------
def cmd_encode4k(a):
    """The final encode. Name kept for old notes: it makes 1080p unless --res 4k (or MMV_RES=4k)."""
    if a.res:
        os.environ["MMV_RES"] = a.res
    d = (a.to if a.to is not None else duration(a.inp)) - a.ss  # --ss/--to: encode only that range
    work = os.path.splitext(a.out)[0] + "_chunks"
    os.makedirs(work, exist_ok=True)
    n = int((d + a.chunk - 0.001) // a.chunk) + 1
    bud = Budget(a.budget)
    w, h = final_wh(a.vertical)
    for i in range(n):
        p = os.path.join(work, f"k{i:03d}.mp4")
        s = i * a.chunk
        if s >= d:
            n = i
            break
        if os.path.exists(p) and os.path.getsize(p) > 0:
            continue
        if bud.over():
            print(f"PAUSED at chunk {i}/{n}. Run the same command again to continue.")
            return
        tmp = os.path.join(work, "tmp.mp4")
        chain = f"fps={a.fps},scale={w}:{h}:flags=lanczos,unsharp=5:5:0.4,setsar=1"
        if a.logo:
            fc = f"[0:v]{chain}[b];" + _logo_fc(w, h, a.logo_size, 0.92, a.vertical, "b")
            vargs = ["-loop", "1", "-i", a.logo, "-filter_complex", fc, "-map", "[v]"]  # looped: a single-frame logo dropped out mid-video (Day 5)
        else:
            vargs = ["-vf", chain]
        run(ff("-ss", f"{a.ss + s:.3f}", "-i", a.inp, *vargs[:4], "-t", f"{min(a.chunk, d - s):.3f}", "-an", *vargs[4:],
               *venc(w, h), "-video_track_timescale", "15360", tmp))
        os.replace(tmp, p)
    lst = os.path.join(work, "list.txt")
    with open(lst, "w") as fh:
        for i in range(n):
            fh.write(f"file 'k{i:03d}.mp4'\n")
    vid = os.path.join(work, "video_only.mp4")
    run(ff("-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", vid))
    out = safe_out(a.out, a.force)
    if a.video_only:
        run(ff("-i", vid, "-c", "copy", "-movflags", "+faststart", out))
        print(f"DONE {out}  {w}x{h}, video only, {hms(duration(out))}")
        return
    run(ff("-i", vid, "-i", a.audio or a.inp, "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac",
           "-b:a", "320k", "-ar", "48000", "-shortest", "-movflags", "+faststart", out))
    print(f"DONE {out}  {w}x{h}, {hms(duration(out))}")


def _logo_fc(W, H, frac, opacity, short, base="0:v"):
    size = int(min(W, H) * frac) // 2 * 2
    m = int(min(W, H) * 0.035)
    x, y = (m, m + int(H * 0.04)) if short else (m, H - size - m)
    return (f"[1:v]scale={size}:{size},format=rgba,geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':"
            f"a='255*lte(hypot(X-{size / 2},Y-{size / 2}),{size / 2 - 1})*{opacity}'[lg];"
            f"[{base}][lg]overlay={x}:{y}:format=auto:shortest=1,scale=out_range=tv,format=yuv420p[v]")


def cmd_logo(a):
    info = probe(a.video)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    W, H = v["width"], v["height"]
    out = safe_out(a.out, a.force)
    fc = _logo_fc(W, H, a.size, a.opacity, a.short)
    run(ff("-i", a.video, "-loop", "1", "-i", a.logo, "-filter_complex", fc, "-map", "[v]", "-map", "0:a?", *venc(W, H),
           "-c:a", "copy", "-movflags", "+faststart", out))
    print("saved", out)


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as fh:
        for blk in iter(lambda: fh.read(1 << 20), b""):
            h.update(blk)
    return h.hexdigest()


def cmd_split(a):
    size = int(a.mb * 1024 * 1024)
    outdir = a.out or (a.file + "_parts")
    os.makedirs(outdir, exist_ok=True)
    name = os.path.basename(a.file)
    n = 0
    with open(a.file, "rb") as fh:
        while True:
            blk = fh.read(size)
            if not blk:
                break
            with open(os.path.join(outdir, f"{name}.part{n:03d}"), "wb") as o:
                o.write(blk)
            n += 1
    with open(os.path.join(outdir, f"{name}.md5"), "w") as o:
        o.write(f"{md5(a.file)}  {name}  {n} parts\n")
    print(f"{n} parts in {outdir}, md5 saved")


def cmd_join(a):
    first = a.first
    base = re.sub(r"\.part\d+$", "", first)
    parts = sorted(glob.glob(glob.escape(base) + ".part*"))
    out = safe_out(a.out or base, a.force)
    with open(out, "wb") as o:
        for p in parts:
            with open(p, "rb") as fh:
                shutil.copyfileobj(fh, o)
    want = open(base + ".md5").read().split()[0] if os.path.exists(base + ".md5") else None
    got = md5(out)
    print(f"joined {len(parts)} parts -> {out}\nmd5 {got} " + ("MATCH" if want == got else
          ("NO md5 file to compare" if want is None else f"MISMATCH (expected {want})")))


def cmd_organize(a):
    final = a.final
    ready = os.path.join(final, "READY_TO_UPLOAD")
    older = os.path.join(final, "older_versions")
    os.makedirs(ready, exist_ok=True)
    os.makedirs(older, exist_ok=True)
    files = [f for f in sorted(os.listdir(final)) if os.path.isfile(os.path.join(final, f)) and not f.startswith(".")]

    def stem(f):
        s = os.path.splitext(f)[0]
        s = re.sub(r"(_with_logo|_FINAL|_final|_v\d+)+", "", s)
        return s + os.path.splitext(f)[1].lower()

    def rank(f):
        s = os.path.splitext(f)[0]
        v = re.findall(r"_v(\d+)", s)
        return (("FINAL" in s.upper()) + ("with_logo" in s) * 2, int(v[-1]) if v else 1,
                os.path.getmtime(os.path.join(final, f)))

    groups = {}
    for f in files:
        groups.setdefault(stem(f), []).append(f)
    moves = []
    for g, fs in groups.items():
        fs.sort(key=rank)
        best = fs[-1]
        moves.append((best, ready))
        moves += [(f, older) for f in fs[:-1]]
    for f, dst in moves:
        tgt = safe_out(os.path.join(dst, f))
        print(f"{'READY ' if dst == ready else 'older '} {f}" + (f"  (as {os.path.basename(tgt)})" if tgt != os.path.join(dst, f) else ""))
        if not a.dry:
            shutil.move(os.path.join(final, f), tgt)
    if not moves:
        print("No loose files to sort (everything is already in READY_TO_UPLOAD / older_versions).")
    print("(dry run, nothing moved)" if a.dry else "done. Nothing was deleted.")


# ---------- CLI ----------
def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = p.add_subparsers(dest="cmd", required=True)

    def add(name, fn, *args, **kw):
        q = sp.add_parser(name)
        for x in args:
            q.add_argument(*x[0], **x[1])
        q.add_argument("--force", action="store_true", help="allow overwriting the output name")
        q.set_defaults(fn=fn)
        return q

    A = lambda *n, **k: (n, k)
    add("probe", cmd_probe, A("folder"), A("--out", default=None, help="where to save (default: the folder)"))
    add("sync", cmd_sync, A("master"), A("others", nargs="+"), A("--start", type=float, default=20),
        A("--length", type=float, default=40), A("--search", type=float, default=30))
    add("cut", cmd_cut, A("cut"), A("out"), A("--src", default="."), A("--height", type=int, default=540),
        A("--fps", type=int, default=30), A("--vertical", action="store_true"), A("--budget", type=float, default=140))
    add("pacing", cmd_pacing, A("beats"), A("cut"), A("--hook", type=float, default=40))
    add("sheet", cmd_sheet, A("video"), A("out"), A("--every", type=float, default=5), A("--start", type=float, default=0),
        A("--end", type=float, default=None), A("--cols", type=int, default=8), A("--max-rows", type=int, default=12),
        A("--tile", type=int, default=320))
    add("loud", cmd_loud, A("files", nargs="+"), A("--start", type=float, default=None), A("--length", type=float, default=None))
    add("master", cmd_master, A("inp"), A("out"), A("--lufs", type=float, default=-14), A("--tp", type=float, default=-1))
    add("mux", cmd_mux, A("video"), A("audio"), A("out"))
    add("encode4k", cmd_encode4k, A("inp"), A("out"), A("--audio", default=None, help="final mix (default: input's audio)"),
        A("--chunk", type=float, default=20), A("--fps", type=int, default=30), A("--crf", type=int, default=17),
        A("--preset", default="veryfast"), A("--vertical", action="store_true"), A("--budget", type=float, default=140),
        A("--logo", default=None, help="channel logo image to burn in as a round badge"),
        A("--logo-size", type=float, default=0.11), A("--ss", type=float, default=0.0),
        A("--to", type=float, default=None), A("--video-only", action="store_true"),
        A("--res", choices=["1080", "4k"], default=None, help="default 1080; 4k only when the creator writes 4K"))
    add("logo", cmd_logo, A("video"), A("logo"), A("out"), A("--size", type=float, default=0.11),
        A("--opacity", type=float, default=0.92), A("--short", action="store_true"), A("--crf", type=int, default=17),
        A("--preset", default="veryfast"))
    add("split", cmd_split, A("file"), A("--mb", type=float, default=24), A("--out", default=None))
    add("join", cmd_join, A("first"), A("--out", default=None))
    add("organize", cmd_organize, A("final"), A("--dry", action="store_true", help="only show what would move"))
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import mmv_flow  # the make-my-video flow: init/status/approve/job1-7/qc/manifest
    mmv_flow.register(sp)
    a = p.parse_args()
    if getattr(a, "flow", False):
        return a.fn(a)
    for k in ("folder", "master", "others", "cut", "beats", "video", "files", "inp", "audio", "logo", "file", "first", "final"):
        v = getattr(a, k, None)
        for f in (v if isinstance(v, list) else [v]):
            if f and not os.path.exists(f):
                sys.exit(f"Not found: {f}")
    a.fn(a)


if __name__ == "__main__":
    main()
