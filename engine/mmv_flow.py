"""make-my-video flow: one project file, seven jobs, an approval gate after each.

  mmv.py init SRC --work W --final F --kind talking|gym --day N --master FILE [--angle B=FILE] [--facebox A=x0,y0,x1,y1]
  mmv.py status W
  mmv.py job1 W  ...  mmv.py job7 W      (each refuses to start until the previous job is approved)
  mmv.py approve W N                     (run ONLY after the creator says OK to job N's result)
  mmv.py qc FILE --kind long|short       mmv.py manifest FOLDER

The project file W/mmv_project.json records sources, angles, sync offsets, face boxes, outputs and approvals,
so a new session continues from it without re-probing anything.
"""
import argparse, glob, json, os, re, shutil, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
STUDIO = os.path.dirname(HERE)
PY = sys.executable
# your own files: put them in my_brand/ or set these environment variables
BRAND = os.path.join(STUDIO, "my_brand")
WHISPER = os.environ.get("WHISPER_CLI") or shutil.which("whisper-cli") or "whisper-cli"
MODEL = os.environ.get("WHISPER_MODEL") or os.path.join(STUDIO, "models", "ggml-small.bin")
LOGO = os.environ.get("KIT_LOGO") or os.path.join(BRAND, "logo.jpg")
# the creator's standing preference: every LONG video gets the brand intro + outro, Shorts never.
INTRO = os.environ.get("KIT_INTRO") or os.path.join(BRAND, "intro.mp4")
OUTRO = os.environ.get("KIT_OUTRO") or os.path.join(BRAND, "outro.mp4")
BUMPER_LUFS = -14.5  # was -16: on a 22 s video the 13 s of bumpers pulled the whole file to -15.2 LUFS (Day 5)
STATE = "mmv_project.json"
JOBS = {1: "transcript + sync", 2: "cut", 3: "beat map", 4: "look test", 5: "motion preview", 6: "sound", 7: "final package"}


# ---------- project state ----------
def load(work):
    p = os.path.join(work, STATE)
    if not os.path.exists(p):
        sys.exit(f"No {STATE} in {work}. Start with: mmv.py init ...")
    return json.load(open(p))


def save(work, st):
    p = os.path.join(work, STATE)
    json.dump(st, open(p + ".tmp", "w"), indent=1)
    os.replace(p + ".tmp", p)


def gate(st, n, force=False):
    prev = st["stages"].get(str(n - 1), {})
    if n > 1 and not prev.get("approved") and not force:
        sys.exit(f"STOP: job {n - 1} ({JOBS[n - 1]}) is not approved. Show the creator its result; after his OK run "
                 f"`mmv.py approve {st['work']} {n - 1}`.")


def done(work, st, n, outputs, checks=None):
    st["stages"][str(n)] = {"done": time.strftime("%Y-%m-%d %H:%M:%S"), "outputs": outputs, "checks": checks or {},
                            "approved": None}
    for k in range(n + 1, 8):  # a redo invalidates later approvals
        if str(k) in st["stages"]:
            st["stages"][str(k)]["approved"] = None
    save(work, st)
    print(f"JOB {n} DONE ({JOBS[n]}). Outputs: " + ", ".join(os.path.relpath(o, work) for o in outputs))
    if checks:
        print("Checks: " + ", ".join(f"{k} {v}" for k, v in checks.items()))
    print(f"Waiting for the creator's OK before job {n + 1}." if n < 7 else "Waiting for the creator's OK on the package.")


def mmv(*args):
    r = subprocess.run([PY, "-B", os.path.join(HERE, "mmv.py"), *map(str, args)], text=True)
    if r.returncode:
        sys.exit(f"mmv.py {args[0]} failed")


def _cut(work):
    sys.path.insert(0, HERE)
    import mmv as M
    p = _latest(work, "02_cut*.json")
    return M._load_cut(p), p


def _latest(work, pattern):
    fs = sorted((f for f in glob.glob(os.path.join(work, pattern)) if not f.endswith("_report.json")), key=os.path.getmtime)
    if not fs:
        sys.exit(f"Missing {pattern} in {work} (Claude writes it in this job).")
    return fs[-1]


def _version(path):
    """never overwrite: x.mp4 -> x_v2.mp4 ..."""
    if not os.path.exists(path):
        return path
    b, e = os.path.splitext(path)
    b = re.sub(r"_v\d+$", "", b)
    n = 2
    while os.path.exists(f"{b}_v{n}{e}"):
        n += 1
    return f"{b}_v{n}{e}"


# ---------- commands ----------
def cmd_init(a):
    work = os.path.abspath(a.work)
    if os.path.exists(os.path.join(work, STATE)) and not a.force:
        sys.exit(f"{work} already has a project. Use status, or --force to start again.")
    os.makedirs(work, exist_ok=True)
    os.makedirs(a.final, exist_ok=True)
    angles = {"A": a.master}
    for x in a.angle or []:
        k, v = x.split("=", 1)
        angles[k.upper()] = v
    fbox = {}
    for x in a.facebox or []:
        k, v = x.split("=", 1)
        fbox[k.upper()] = [float(t) for t in v.split(",")]
    st = dict(work=work, src=os.path.abspath(a.src), final=os.path.abspath(a.final), kind=a.kind, day=a.day,
              day_label=f"DAY {a.day}/30" if a.day else "", angles=angles, offsets={}, facebox=fbox,
              screens=a.screen or [], language=a.language, camera_audio=a.kind != "gym", stages={},
              created=time.strftime("%Y-%m-%d %H:%M:%S"))
    save(work, st)
    print(f"Project ready: {work} ({a.kind}, master {a.master}, angles {list(angles)})")


def cmd_status(a):
    st = load(a.work)
    print(f"{st['kind']} | day {st['day']} | src {st['src']}")
    for n in range(1, 8):
        s = st["stages"].get(str(n))
        state = "not started" if not s else ("APPROVED " + s["approved"] if s["approved"] else "done, waiting for OK")
        print(f"  J{n} {JOBS[n]:<16} {state}")
    nxt = next((n for n in range(1, 8) if not (st["stages"].get(str(n)) or {}).get("approved")), None)
    print(f"Next: job {nxt}" if nxt else "All seven jobs approved.")


def cmd_approve(a):
    st = load(a.work)
    s = st["stages"].get(str(a.n))
    if not s:
        sys.exit(f"Job {a.n} has not run yet.")
    s["approved"] = time.strftime("%Y-%m-%d %H:%M:%S")
    s["note"] = a.note or ""
    save(a.work, st)
    print(f"Job {a.n} approved.")


# J1 ----------------------------------------------------------------
def _words(json_path, offset=0.0):
    j = json.load(open(json_path))
    words, segs = [], []
    for s in j.get("transcription", []):
        segs.append({"from": s["offsets"]["from"] / 1000 + offset, "to": s["offsets"]["to"] / 1000 + offset,
                     "text": s["text"].strip()})
        for t in s.get("tokens", []):
            tx = t["text"]
            if tx.startswith("[_") or not tx.strip():
                continue
            f, to = t["offsets"]["from"] / 1000 + offset, t["offsets"]["to"] / 1000 + offset
            if tx.startswith(" ") or not words:
                words.append({"w": tx.strip(), "from": f, "to": to, "p": round(t.get("p", 1), 2)})
            else:
                words[-1]["w"] += tx
                words[-1]["to"] = to
                words[-1]["p"] = round(min(words[-1]["p"], t.get("p", 1)), 2)
    return words, segs


def cmd_job1(a):
    st = load(a.work)
    work = st["work"]
    mmv("probe", st["src"], "--out", work)
    outs = [os.path.join(work, "FOOTAGE_LIST.md")]
    master = os.path.join(st["src"], st["angles"]["A"])
    for k, f in st["angles"].items():
        if k == "A":
            continue
        r = subprocess.run([PY, "-B", os.path.join(HERE, "mmv.py"), "sync", master, os.path.join(st["src"], f),
                            "--start", str(a.sync_start), "--length", "40", "--search", str(a.search)],
                           stdout=subprocess.PIPE, text=True)
        print(r.stdout.strip())
        m = re.search(r"master_time ([+-][\d.]+) s\s+\(match ([\d.]+)", r.stdout)
        if m:
            st["offsets"][k] = float(m.group(1))
            st.setdefault("sync_match", {})[k] = float(m.group(2))
    tr = os.path.join(work, "01_transcript")
    os.makedirs(tr, exist_ok=True)
    takes = [st["angles"]["A"]] + list(a.extra_takes or [])
    allw, md = [], ["# Machine transcript (NOT verified): check words, names and numbers\n"]
    if st["kind"] == "gym" and a.no_transcribe:
        takes = []
    for f in takes:
        src = os.path.join(st["src"], f)
        wav = os.path.join(tr, os.path.splitext(f)[0] + ".wav")
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", src, "-vn", "-ar", "16000", "-ac", "1",
                        "-c:a", "pcm_s16le", wav], check=True)
        base = os.path.join(tr, os.path.splitext(f)[0])
        lang = "en" if st["language"] == "en" else st["language"]
        subprocess.run([WHISPER, "-m", MODEL, "-f", wav, "-l", lang, "-ojf", "-of", base, "-t", "4", "-np"],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        os.remove(wav)
        words, segs = _words(base + ".json")
        for w in words:
            w["file"] = f
        allw += words
        md.append(f"\n## {f}\n")
        for s in segs:
            md.append(f"- [{s['from']:.2f}-{s['to']:.2f}] {s['text']}")
    json.dump(allw, open(os.path.join(work, "01_words.json"), "w"))
    nums = sorted({w["w"].strip(".,!?") for w in allw if re.search(r"\d", w["w"])})
    low = [f"{w['w']} @{w['file']} {w['from']:.1f}s" for w in allw if w["p"] < 0.4]
    md.append("\n## Numbers he says (verify against screenshots)\n" + (", ".join(nums) or "(none)"))
    md.append("\n## Low-confidence words (mark [?] or ask)\n" + ("\n".join(low[:60]) or "(none)"))
    if st["language"] == "ne":
        md.append("\nNepali: write in English letters (Roman Nepali) only; never Devanagari.")
    raw = os.path.join(work, "01_TRANSCRIPT_raw.md")
    open(raw, "w").write("\n".join(md) + "\n")
    save(work, st)
    done(work, st, 1, outs + [raw, os.path.join(work, "01_words.json")],
         {"sync": ", ".join(f"{k} {v:+.3f}s (match {st['sync_match'][k]})" for k, v in st["offsets"].items()) or "single angle"})
    print("Claude: now write 01_TRANSCRIPT_to_fix.md (questions first, offsets, transcript with [?]).")


# J2 ----------------------------------------------------------------
def cmd_job2(a):
    st = load(a.work)
    gate(st, 2, a.force_gate)
    work = st["work"]
    clips, p = _cut(work)
    errs = []
    from mmv_motion import _src
    import mmv as M
    durs = {}
    for i, c in enumerate(clips):
        f = _src(st, c["file"])
        if not os.path.exists(f):
            errs.append(f"clip {i}: missing {c['file']}")
            continue
        durs.setdefault(f, M.duration(f))
        if not (0 <= c["a"] < c["b"] <= durs[f] + 0.05):
            errs.append(f"clip {i}: bad in/out {c['a']}-{c['b']} (file {durs[f]:.2f} s)")
    if errs:
        sys.exit("CUT LIST ERRORS:\n" + "\n".join(errs))
    out = _version(os.path.join(work, "02_cut_preview_540p.mp4"))
    mmv("cut", p, out, "--src", st["src"], "--height", "540", "--budget", "100000", *(["--vertical"] if a.vertical else []))
    parts = {}
    for c in clips:
        parts[c["sec"] or "-"] = parts.get(c["sec"] or "-", 0) + c["b"] - c["a"]
    tot = sum(parts.values())
    print("Parts: " + ", ".join(f"{k} {v:.1f}s" for k, v in parts.items()) + f" | total {tot:.1f}s")
    done(work, st, 2, [p, out], {"clips": len(clips), "total_s": round(tot, 1)})


# J3 ----------------------------------------------------------------
def cmd_job3(a):
    st = load(a.work)
    gate(st, 3, a.force_gate)
    work = st["work"]
    clips, cp = _cut(work)
    bp = _latest(work, "03_beats*.json")
    from mmv_motion import load_beats
    import mmv_qc as Q
    beats = load_beats(bp)
    errs, expect = [], 0
    for i, b in enumerate(beats):
        if int(b["clip_start"]) != expect:
            errs.append(f"beat {i} starts at clip {b['clip_start']}, expected {expect} (every clip exactly once, in order)")
        expect = int(b["clip_end"]) + 1
        for g in b["graphics"]:
            if g.get("type") not in ("caption", "number", "headline", "checklist", "tag", "pill", "chapter", "box",
                                     "gymtag", "gymtitle", "gymcap"):
                errs.append(f"beat {i}: unknown graphic {g.get('type')}")
        if str(b.get("treatment", "")).upper() == "SCREEN" and not b.get("screen"):
            errs.append(f"beat {i}: SCREEN needs a 'screen' {{file, t, rect}}")
    if expect != len(clips):
        errs.append(f"beats cover clips 0-{expect - 1}, cut has {len(clips)}")
    texts = [str(g.get(k, "")) for b in beats for g in b["graphics"] for k in ("text", "label", "title", "lines", "items")]
    tc = Q.text_checks(texts)
    if tc["no_devanagari"] == "FAIL":
        errs.append("Devanagari in graphic text: " + "; ".join(tc["devanagari"]))
    if errs:
        sys.exit("BEAT MAP ERRORS:\n" + "\n".join(errs))
    r = subprocess.run([PY, "-B", os.path.join(HERE, "mmv.py"), "pacing", bp, cp], stdout=subprocess.PIPE, text=True)
    print(r.stdout.strip())
    done(work, st, 3, [bp], {"beats": len(beats), "pacing": "PASS" if "PACING: PASS" in r.stdout else "see list",
                             "unsure_text": tc["no_unsure_markers"]})


# J4 ----------------------------------------------------------------
def cmd_job4(a):
    st = load(a.work)
    gate(st, 4, a.force_gate)
    work = st["work"]
    from mmv_motion import load_beats, render_beat
    import mmv_gfx as G
    from PIL import Image, ImageDraw
    clips, _ = _cut(work)
    beats = load_beats(_latest(work, "03_beats*.json"))
    look = json.load(open(_latest(work, "04_look*.json")))  # [{"name", "beat", "t"}]
    out = os.path.join(work, "04_LOOK_TEST")
    os.makedirs(out, exist_ok=True)
    if a.four_k:
        os.environ["MMV_RES"] = "4k"
    import mmv as M
    W, H = M.final_wh(a.vertical)
    grade = G.GYM_GRADE if st["kind"] == "gym" else None
    outs, worst = [], 0.0
    for i, L in enumerate(look):
        b = beats[L["beat"]]
        p = _version(os.path.join(out, f"LOOK_{i + 1}_{L['name']}.jpg"))
        _, rep = render_beat(st, clips, b, p, W, H, still_t=float(L.get("t", 1.0)), grade=grade)
        fb = st["facebox"].get(str(b.get("picture", "A")).upper())
        if fb and str(b.get("treatment", "AR")).upper() not in ("CANVAS", "SCREEN", "CHAPTER"):
            im = Image.open(p).convert("RGB")
            ImageDraw.Draw(im).rectangle((fb[0] * W, fb[1] * H, fb[2] * W, fb[3] * H), outline=(255, 0, 80), width=8)
            im.save(p.replace(".jpg", "_FACEBOX.jpg"), quality=90)
        worst = max([worst] + [g["face_overlap"] for g in rep])
        outs.append(p)
    sheet = _version(os.path.join(out, "LOOK_TEST_ALL.jpg"))
    ims = [Image.open(p).resize((960, 540) if not a.vertical else (540, 960)) for p in outs]
    cols = min(3, len(ims))
    sh = Image.new("RGB", (ims[0].width * cols, ims[0].height * ((len(ims) + cols - 1) // cols)))
    for i, im in enumerate(ims):
        sh.paste(im, ((i % cols) * im.width, (i // cols) * im.height))
    sh.save(sheet, quality=88)
    done(work, st, 4, outs + [sheet], {"stills": len(outs), "graphics_on_face": "PASS" if worst == 0 else f"FAIL ({worst:.0%})"})


# J5 ----------------------------------------------------------------
def _render_video(st, work, clips, beats, name, W, H, budget):
    from mmv_motion import render_all, concat
    import mmv_gfx as G
    grade = G.GYM_GRADE if st["kind"] == "gym" else None
    bdir = os.path.join(work, name + "_beats")
    n_done, n, rows = render_all(st, clips, beats, bdir, W, H, 30, budget, grade=grade)
    if n_done < n:
        print(f"PAUSED at beat {n_done}/{n}. Run the same command again to continue.")
        sys.exit(0)
    out = _version(os.path.join(work, name + ".mp4"))
    concat(bdir, n, out)
    worst = max([0.0] + [g["face_overlap"] for r in rows for g in r["graphics"]])
    on_face = [f"beat {r['beat']}: {g['type']} {g['face_overlap']:.0%}" for r in rows for g in r["graphics"] if g["face_overlap"] > 0]
    return out, sum(r["dur"] for r in rows), worst, on_face


def cmd_job5(a):
    st = load(a.work)
    gate(st, 5, a.force_gate)
    work = st["work"]
    from mmv_motion import load_beats
    import mmv_qc as Q
    clips, _ = _cut(work)
    beats = load_beats(_latest(work, "03_beats*.json"))
    W, H = (1080, 1920) if a.vertical else (1920, 1080)
    out, D, worst, on_face = _render_video(st, work, clips, beats, "05_preview_1080p", W, H, a.budget)
    sheet = out.replace(".mp4", "_sheet.jpg")
    mmv("sheet", out, sheet, "--every", "2")
    q = Q.qc_video(out, "preview", D)
    done(work, st, 5, [out, sheet], {"duration_matches_edit": q["checks"].get("duration_matches_edit"),
                                     "graphics_on_face": "PASS" if not on_face else "FAIL: " + "; ".join(on_face[:5]),
                                     "no_black_gaps": q["checks"].get("no_black_gaps")})


# J6 ----------------------------------------------------------------
def _sound(st, work, video, spec_path, stem, hook_s):
    import mmv_sound as S
    spec = json.load(open(spec_path))
    mixw, res = S.mix(video, spec, os.path.join(work, stem + "_audio"), hook_s)
    master = os.path.join(work, stem + "_audio", "mix_master.wav")
    mmv("master", mixw, master, "--force")
    out = _version(os.path.join(work, stem + ".mp4"))
    mmv("mux", video, master, out)
    import mmv_qc as Q
    i, tp = Q.loudness(out)
    res["final_lufs"], res["final_true_peak"] = round(i, 1), round(tp, 1)
    res["checks"]["loudness_-14_LUFS"] = "PASS" if abs(i + 14) <= 1 else "FAIL"
    res["checks"]["true_peak_-1_dBTP"] = "PASS" if tp <= -1.0 else "FAIL"
    json.dump(res, open(out.replace(".mp4", "_report.json"), "w"), indent=1)
    return out, res


def cmd_job6(a):
    st = load(a.work)
    gate(st, 6, a.force_gate)
    work = st["work"]
    video = st["stages"]["5"]["outputs"][0]
    out, res = _sound(st, work, video, _latest(work, "06_sound*.json"), "06_preview_1080p_sound", a.hook)
    st["hook_s"] = a.hook  # job7 puts the brand intro at the clip boundary nearest this
    print(json.dumps({k: res[k] for k in ("voice_over_music_db", "music_planned_s", "music_needed_s",
                                         "music_last_audible_s", "final_lufs", "final_true_peak")}))
    done(work, st, 6, [out, out.replace(".mp4", "_report.json")], res["checks"])


# J7 ----------------------------------------------------------------
def _mmss(t):
    return f"{int(t // 60):02d}:{t % 60:05.2f}"


def _lufs_of(path):
    r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", path, "-vn", "-af", "loudnorm=print_format=json",
                        "-f", "null", "-"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    e = r.stderr; return float(json.loads(e[e.rfind("{"):e.rfind("}") + 1])["input_i"])


def _small_gray(path, t):
    import numpy as np
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{t:.3f}", "-i", path, "-frames:v", "1",
                        "-vf", "scale=64:36,format=gray", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    return np.frombuffer(r.stdout, dtype=np.uint8).astype(float)


def _same_picture(a_path, ta, b_path, tb):
    x, y = _small_gray(a_path, ta), _small_gray(b_path, tb)
    return x.size == y.size and x.size > 0 and float(abs(x - y).mean()) < 10


def _long_with_outro(work, snd, master, logo, out, a):
    """main video (logo on) -> brand outro. Talking videos: no intro, so chapters don't move."""
    import mmv as M
    import mmv_qc as Q
    outro = a.outro or OUTRO
    if not os.path.exists(outro):
        sys.exit(f"Brand outro clip not found: {outro} (pass --outro FILE, or --no-intro-outro only if the creator says so)")
    D = M.duration(snd)
    parts = os.path.join(work, "_tmp", os.path.splitext(os.path.basename(out))[0] + "_parts")
    os.makedirs(parts, exist_ok=True)
    pa, po = os.path.join(parts, "A_main.mp4"), os.path.join(parts, "O_outro.mp4")
    if not os.path.exists(pa):
        mmv("encode4k", snd, pa, "--video-only", "--logo", logo, "--budget", "100000")
    if not os.path.exists(po):
        W, H = M.final_wh()
        vf = (f"fps=30,scale={W}:{H}:force_original_aspect_ratio=decrease:flags=lanczos,"
              f"pad={W}:{H}:(ow-iw)/2:(oh-ih)/2,unsharp=5:5:0.4,setsar=1,format=yuv420p")
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", outro, "-vf", vf, "-an", *M.venc(W, H),
                        "-video_track_timescale", "15360", po], check=True)
    dA, dO = M.duration(pa), M.duration(po)
    gO = BUMPER_LUFS - _lufs_of(outro)
    an = "aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo"
    fc = (f"[0:a]{an},apad,atrim=0:{dA:.4f}[a0];[1:a]{an},volume={gO:.2f}dB,apad,atrim=0:{dO:.4f}[a1];"
          "[a0][a1]concat=n=2:v=0:a=1[a]")
    wav, lst, vid = (os.path.join(parts, n) for n in ("audio.wav", "list.txt", "video.mp4"))
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", master, "-i", outro, "-filter_complex", fc,
                    "-map", "[a]", "-c:a", "pcm_s24le", wav], check=True)
    with open(lst, "w") as fh:
        fh.write("file 'A_main.mp4'\nfile 'O_outro.mp4'\n")
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", vid],
                   check=True)
    lim, tries = -1.8, os.path.join(parts, "try.mp4")
    for _ in range(4):
        af = f"aresample=192000,alimiter=limit={10 ** (lim / 20):.4f}:attack=5:release=80:level=false,aresample=48000"
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", vid, "-i", wav, "-map", "0:v:0", "-map", "1:a:0",
                        "-c:v", "copy", "-af", af, "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-shortest",
                        "-movflags", "+faststart", tries], check=True)
        tp = Q.loudness(tries)[1]
        if tp <= -1.5:
            break
        lim -= tp + 1.5 + 0.1
    os.replace(tries, out)
    print(f"Brand outro {dO:.2f} s at the end (talking video: no intro); chapters unchanged")
    return {"outro_s": dO, "outro_gain_db": round(gO, 1), "expected": D + dO, "spans": [[dA, dA + dO]],
            "outro_present": "PASS" if _same_picture(out, dA + dO / 2, po, dO / 2) else "FAIL"}


def _long_with_bumpers(st, work, snd, master, logo, out, a):
    """cold open -> brand intro -> rest -> brand outro. Logo only on the main video.
    The main parts and the bumpers are encoded once each at the final settings and joined without re-encoding."""
    import mmv as M
    intro, outro = a.intro or INTRO, a.outro or OUTRO
    for f in (intro, outro):
        if not os.path.exists(f):
            sys.exit(f"Brand intro/outro clip not found: {f} (pass --intro/--outro FILE, or --no-intro-outro "
                     "only if the creator says so)")
    fps = 30
    D = M.duration(snd)
    hook = a.hook if a.hook is not None else st.get("hook_s", 30.0)
    clips, _ = _cut(work)
    bounds, t = [], 0.0
    for c in clips[:-1]:
        t += c["b"] - c["a"]
        bounds.append(t)
    bounds = [b for b in bounds if 1.0 <= b <= D - 1.0] or [min(hook, D / 2)]
    at = round(min(bounds, key=lambda b: abs(b - hook)) * fps) / fps
    parts = os.path.join(work, "_tmp", os.path.splitext(os.path.basename(out))[0] + "_parts")
    os.makedirs(parts, exist_ok=True)
    pa, pb = os.path.join(parts, "A_cold_open.mp4"), os.path.join(parts, "B_rest.mp4")
    for p, lo, hi in ((pa, 0, at), (pb, at, D)):
        if not os.path.exists(p):
            mmv("encode4k", snd, p, "--ss", f"{lo:.3f}", "--to", f"{hi:.3f}", "--video-only", "--logo", logo,
                "--budget", "100000")
    W, H = M.final_wh()
    vf = (f"fps={fps},scale={W}:{H}:force_original_aspect_ratio=decrease:flags=lanczos,"
          f"pad={W}:{H}:(ow-iw)/2:(oh-ih)/2,unsharp=5:5:0.4,setsar=1,format=yuv420p")
    pi, po = os.path.join(parts, "I_intro.mp4"), os.path.join(parts, "O_outro.mp4")
    for src, p in ((intro, pi), (outro, po)):
        if not os.path.exists(p):
            subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", src, "-vf", vf, "-an", *M.venc(W, H),
                            "-video_track_timescale", "15360", p], check=True)
    dA, dI, dB, dO = (M.duration(p) for p in (pa, pi, pb, po))
    gI, gO = BUMPER_LUFS - _lufs_of(intro), BUMPER_LUFS - _lufs_of(outro)
    an = "aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo"
    fc = (f"[0:a]{an},atrim=0:{at:.4f},asetpts=PTS-STARTPTS,afade=t=out:st={max(0, at - 0.4):.4f}:d=0.4,apad,atrim=0:{dA:.4f}[a0];"
          f"[1:a]{an},volume={gI:.2f}dB,apad,atrim=0:{dI:.4f}[a1];"
          f"[0:a]{an},atrim={at:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.4,apad,atrim=0:{dB:.4f}[a2];"
          f"[2:a]{an},volume={gO:.2f}dB,apad,atrim=0:{dO:.4f}[a3];"
          "[a0][a1][a2][a3]concat=n=4:v=0:a=1[a]")
    wav = os.path.join(parts, "audio.wav")
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", master, "-i", intro, "-i", outro,
                    "-filter_complex", fc, "-map", "[a]", "-c:a", "pcm_s24le", wav], check=True)
    lst = os.path.join(parts, "list.txt")
    with open(lst, "w") as fh:
        for p in (pa, pi, pb, po):
            fh.write(f"file '{os.path.basename(p)}'\n")
    vid = os.path.join(parts, "video.mp4")
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", vid],
                   check=True)
    # AAC can push true peak up a little: limit (4x oversampled) and re-mux until the file is <= -1.5 dBTP
    import mmv_qc as Q
    lim, tries = -1.8, os.path.join(parts, "try.mp4")
    for _ in range(4):
        af = (f"aresample=192000,alimiter=limit={10 ** (lim / 20):.4f}:attack=5:release=80:level=false,"
              "aresample=48000")
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", vid, "-i", wav, "-map", "0:v:0", "-map", "1:a:0",
                        "-c:v", "copy", "-af", af, "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-shortest",
                        "-movflags", "+faststart", tries], check=True)
        tp = Q.loudness(tries)[1]
        if tp <= -1.5:
            break
        lim -= tp + 1.5 + 0.1
    os.replace(tries, out)
    t_i, t_o = dA + dI / 2, dA + dI + dB + dO / 2
    ok = lambda b: "PASS" if b else "FAIL"
    res = {"at": at, "hook_asked": hook, "intro_s": dI, "outro_s": dO, "intro_gain_db": round(gI, 1),
           "outro_gain_db": round(gO, 1), "expected": D + dI + dO,
           "spans": [[dA, dA + dI], [dA + dI + dB, dA + dI + dB + dO]],
           "intro_present": ok(_same_picture(out, t_i, pi, dI / 2) and not _same_picture(out, t_i, snd, at)),
           "outro_present": ok(_same_picture(out, t_o, po, dO / 2))}
    print(f"Brand intro {dI:.2f} s at {_mmss(at)} (hook {hook:.1f} s snapped to a cut), outro {dO:.2f} s at the end; "
          f"chapters after {_mmss(at)} +{dI:.2f} s")
    return res


def cmd_job7(a):
    st = load(a.work)
    gate(st, 7, a.force_gate)
    # RENDER RULES: 1080p unless the creator wrote "4K" in his command (then pass --4k). Child mmv.py calls inherit MMV_RES.
    os.environ["MMV_RES"] = "4k" if a.four_k else "1080"
    work, final = st["work"], st["final"]
    import mmv_qc as Q
    from mmv_motion import load_beats
    name = a.name or f"Day_{st['day']}"
    outs, checks = [], {}
    snd = st["stages"]["6"]["outputs"][0]
    master = os.path.join(work, "06_preview_1080p_sound_audio", "mix_master.wav")
    long_ = _version(os.path.join(final, f"{name}_FINAL_{'4K' if a.four_k else '1080p'}_with_logo.mp4"))
    logo = a.logo or LOGO
    if not os.path.exists(logo):
        sys.exit(f"Channel logo not found: {logo} (pass --logo FILE)")
    D = Q.qc_video(snd, "preview", deep=False)["duration"]
    bump = None
    # the creator 10 Dec: gym long videos get intro + outro; talking (digital marketing / AI series) gets the outro only
    with_intro = st.get("kind") == "gym" or a.with_intro
    if a.no_intro_outro:
        mmv("encode4k", snd, long_, "--audio", master, "--budget", "100000", "--logo", logo)
        q = Q.qc_video(long_, "long", D)
    elif not with_intro:
        bump = _long_with_outro(work, snd, master, logo, long_, a)
        q = Q.qc_video(long_, "long", bump["expected"], allow_black=bump["spans"])
        q["checks"]["outro_present"] = bump["outro_present"]
        q["result"] = "PASS" if all(x == "PASS" for x in q["checks"].values()) else "FAIL"
        q["bumpers"] = bump
        checks["outro_present"] = bump["outro_present"]
    else:
        bump = _long_with_bumpers(st, work, snd, master, logo, long_, a)
        q = Q.qc_video(long_, "long", bump["expected"], allow_black=bump["spans"])
        q["checks"]["intro_present"] = bump["intro_present"]
        q["checks"]["outro_present"] = bump["outro_present"]
        q["result"] = "PASS" if all(x == "PASS" for x in q["checks"].values()) else "FAIL"
        q["bumpers"] = bump
        checks["intro_present"], checks["outro_present"] = bump["intro_present"], bump["outro_present"]
    checks["long"] = q["result"]
    outs.append(long_)
    # Short: its own cut + beats (vertical, cropx per clip), own sound spec
    sc = glob.glob(os.path.join(work, "07_short_cut*.json"))
    if sc:
        import mmv as M
        sclips = M._load_cut(sorted(sc, key=os.path.getmtime)[-1])
        sbeats = load_beats(_latest(work, "07_short_beats*.json"))
        sv, D, worst, on_face = _render_video(st, work, sclips, sbeats, "07_short_1080x1920", 1080, 1920, a.budget)
        ss, sres = _sound(st, work, sv, _latest(work, "07_short_sound*.json"), "07_short_sound", 3.0)
        short = _version(os.path.join(final, f"{name}_SHORT_9x16_with_logo.mp4"))
        mmv("logo", ss, logo, short, "--short")
        qs = Q.qc_video(short, "short", D)
        checks["short"] = qs["result"]
        checks["short_graphics_on_face"] = "PASS" if not on_face else "FAIL"
        outs.append(short)
    rep = {"long": q, "short": qs if sc else None}
    json.dump(rep, open(os.path.join(work, "07_QC_REPORT.json"), "w"), indent=1)
    with open(os.path.join(work, "07_QC_REPORT.md"), "w") as fh:
        fh.write("# QC report (machine checks)\n\n")
        for k, r in rep.items():
            if r:
                fh.write(f"## {k}: {r['result']}\n" + "\n".join(f"- {c}: {v}" for c, v in r["checks"].items()) +
                         f"\n- {r.get('width')}x{r.get('height')}, {r['duration']} s, {r.get('lufs')} LUFS, {r.get('true_peak')} dBTP\n\n")
        if bump and "at" not in bump:
            fh.write(f"## Brand outro\n- outro {bump['outro_s']:.2f} s at the end, no intro (talking video); chapters unchanged\n\n")
        elif bump:
            fh.write(f"## Brand intro/outro\n- intro {bump['intro_s']:.2f} s at {_mmss(bump['at'])} (after the cold open), "
                     f"outro {bump['outro_s']:.2f} s at the end\n- YouTube chapters: every chapter at or after "
                     f"{_mmss(bump['at'])} moves +{bump['intro_s']:.2f} s\n\n")
        fh.write("Human checks (the creator): story, captions spelling (Roman Nepali), rep counts, music taste, thumbnail.\n")
    mmv("organize", final, "--dry")
    done(work, st, 7, outs + [os.path.join(work, "07_QC_REPORT.md")], checks)
    print("Claude: write YOUTUBE_PACKAGE.md + CREDITS, make the thumbnail, then after the creator's OK run "
          f"`mmv.py organize \"{final}\"` and `mmv.py manifest \"{os.path.join(final, 'READY_TO_UPLOAD')}\"`.")


def cmd_qc(a):
    import mmv_qc as Q
    r = Q.qc_video(a.file, a.kind, a.expect)
    print(json.dumps(r, indent=1))
    sys.exit(0 if r["result"] == "PASS" else 1)


def cmd_manifest(a):
    import mmv_qc as Q
    m = Q.manifest(a.folder)
    print(f"MANIFEST {m['result']}: {len(m['files'])} files -> {os.path.join(a.folder, 'MANIFEST.md')}")
    for r in m["files"]:
        q = r.get("qc")
        if (q and q["result"] != "PASS") or r.get("empty") or not r["verified"]:
            print("  problem:", r["file"], q["checks"] if q else ("empty" if r.get("empty") else "md5"))


def register(sp):
    def add(name, fn, *args):
        q = sp.add_parser(name)
        for x in args:
            q.add_argument(*x[0], **x[1])
        q.set_defaults(fn=fn, flow=True)
        return q
    A = lambda *n, **k: (n, k)
    G = A("--force-gate", action="store_true", help="skip the approval gate (only if the creator says so in words)")
    add("init", cmd_init, A("src"), A("--work", required=True), A("--final", required=True),
        A("--kind", choices=["talking", "gym"], default="talking"), A("--day", default=""), A("--master", required=True),
        A("--angle", action="append"), A("--facebox", action="append"), A("--screen", action="append"),
        A("--language", default="en"), A("--force", action="store_true"))
    add("status", cmd_status, A("work"))
    add("approve", cmd_approve, A("work"), A("n", type=int), A("--note", default=""))
    add("job1", cmd_job1, A("work"), A("--sync-start", type=float, default=20), A("--search", type=float, default=30),
        A("--extra-takes", nargs="*"), A("--no-transcribe", action="store_true"))
    add("job2", cmd_job2, A("work"), A("--vertical", action="store_true"), G)
    add("job3", cmd_job3, A("work"), G)
    add("job4", cmd_job4, A("work"), A("--vertical", action="store_true"),
        A("--4k", dest="four_k", action="store_true", help="only when the creator writes 4K"), G)
    add("job5", cmd_job5, A("work"), A("--vertical", action="store_true"), A("--budget", type=float, default=0), G)
    add("job6", cmd_job6, A("work"), A("--hook", type=float, default=30), G)
    add("job7", cmd_job7, A("work"), A("--name", default=None), A("--logo", default=None),
        A("--budget", type=float, default=0), A("--intro", default=None), A("--outro", default=None),
        A("--hook", type=float, default=None, help="intro position (s); default: job6's --hook"),
        A("--no-intro-outro", action="store_true", help="only when the creator says so for this video"),
        A("--with-intro", action="store_true", help="talking video with the intro too (default: outro only)"),
        A("--4k", dest="four_k", action="store_true", help="4K final: only when the creator writes 4K in his command"), G)
    add("qc", cmd_qc, A("file"), A("--kind", choices=["long", "short", "preview"], default="preview"),
        A("--expect", type=float, default=None))
    add("manifest", cmd_manifest, A("folder"))
