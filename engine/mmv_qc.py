"""Machine QC (objective checks only) and the delivery manifest.

Creative checks (story, taste, Roman-Nepali spelling, rep counts) stay with the creator; this file never guesses them.
"""
import hashlib, json, os, re, subprocess, time

DEVANAGARI = re.compile("[ऀ-ॿ]")


def ffprobe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", path],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    return json.loads(r.stdout or "{}")


def loudness(path):
    r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", path, "-vn", "-af",
                        "loudnorm=I=-14:TP=-1:LRA=11:print_format=json", "-f", "null", "-"],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    j = json.loads(r.stderr[r.stderr.rfind("{"):r.stderr.rfind("}") + 1])
    return float(j["input_i"]), float(j["input_tp"])


def black_and_frozen(path):
    r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", path, "-an", "-vf",
                        "scale=320:-2,blackdetect=d=0.5:pix_th=0.06,freezedetect=n=0.001:d=2", "-f", "null", "-"],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    black = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", r.stderr)
    frozen = re.findall(r"freeze_start: ([\d.]+)", r.stderr)
    return [[float(a), float(b)] for a, b in black], [float(x) for x in frozen]


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def qc_video(path, kind, expect_dur=None, deep=True, allow_black=None):
    """kind: long (1920x1080, or 3840x2160 when MMV_RES=4k) | short (1080x1920) | preview (any)."""
    info = ffprobe(path)
    v = next((s for s in info.get("streams", []) if s["codec_type"] == "video"), None)
    a = next((s for s in info.get("streams", []) if s["codec_type"] == "audio"), None)
    dur = float(info.get("format", {}).get("duration", 0))
    res = {"file": os.path.basename(path), "bytes": os.path.getsize(path), "duration": round(dur, 2)}
    c = {}
    if v:
        res.update(width=v["width"], height=v["height"], vcodec=v["codec_name"], fps=v.get("r_frame_rate"),
                   pix_fmt=v.get("pix_fmt"))
    if a:
        res.update(acodec=a["codec_name"], sample_rate=a.get("sample_rate"))
    four_k = os.environ.get("MMV_RES", "1080").lower() in ("4k", "2160")
    want = {"long": (3840, 2160) if four_k else (1920, 1080), "short": (1080, 1920)}.get(kind)
    c["streams"] = "PASS" if v and a else "FAIL"
    if want:
        c["resolution"] = "PASS" if v and (v["width"], v["height"]) == want else "FAIL"
        c["codec"] = "PASS" if v and v["codec_name"] == "h264" and a and a["codec_name"] == "aac" and v.get("pix_fmt") == "yuv420p" else "FAIL"
    if kind == "short":
        c["short_length_40_60s"] = "PASS" if 40 <= dur <= 60 else "FAIL"
    if expect_dur is not None:
        res["expected_duration"] = round(expect_dur, 2)
        c["duration_matches_edit"] = "PASS" if abs(dur - expect_dur) <= 0.5 else "FAIL"
    if a:
        i, tp = loudness(path)
        res.update(lufs=round(i, 1), true_peak=round(tp, 1))
        c["loudness_-14_LUFS"] = "PASS" if abs(i + 14) <= 1 else "FAIL"
        c["true_peak_-1_dBTP"] = "PASS" if tp <= -1.0 else "FAIL"
    if deep and v:
        black, frozen = black_and_frozen(path)
        # dark frames inside the brand intro/outro are part of their design, not a gap
        black = [b for b in black if not any(b[0] >= s0 - 0.1 and b[1] <= s1 + 0.1 for s0, s1 in (allow_black or []))]
        res.update(black=black, frozen_starts=frozen)
        c["no_black_gaps"] = "PASS" if not black else "FAIL"
    res["checks"] = c
    res["result"] = "PASS" if all(x == "PASS" for x in c.values()) else "FAIL"
    return res


def text_checks(texts):
    """Captions/graphics text: Devanagari is a hard fail; [?] markers must be cleared before burn-in."""
    bad = [t for t in texts if DEVANAGARI.search(t)]
    unsure = [t for t in texts if "[?]" in t]
    return {"no_devanagari": "PASS" if not bad else "FAIL", "no_unsure_markers": "PASS" if not unsure else "FAIL",
            "devanagari": bad[:5], "unsure": unsure[:5]}


def manifest(folder, expect=None):
    """Write MANIFEST.json + MANIFEST.md for every file in `folder`, then re-read each file to verify the md5."""
    expect = expect or {}
    rows = []
    for f in sorted(os.listdir(folder)):
        p = os.path.join(folder, f)
        if not os.path.isfile(p) or f.startswith(".") or f.startswith("MANIFEST"):
            continue
        row = {"file": f, "bytes": os.path.getsize(p), "md5": md5(p)}
        if f.lower().endswith((".mp4", ".mov")):
            kind = "short" if re.search(r"short|9x16", f, re.I) else "long"
            row["qc"] = qc_video(p, kind, expect.get(f), deep=False)
        elif f.lower().endswith((".jpg", ".png")):
            s = next(iter(ffprobe(p).get("streams", [])), {})
            row["size"] = f"{s.get('width')}x{s.get('height')}"
        elif f.lower().endswith((".md", ".txt", ".srt")):
            row["empty"] = os.path.getsize(p) == 0
            row["text"] = text_checks([open(p, encoding="utf-8", errors="replace").read()])
        rows.append(row)
    for r in rows:  # verification pass: the files on disk are the ones listed
        r["verified"] = md5(os.path.join(folder, r["file"])) == r["md5"]
    ok = all(r["verified"] and not r.get("empty") and r.get("qc", {}).get("result", "PASS") == "PASS"
             and r.get("text", {}).get("no_devanagari", "PASS") == "PASS" for r in rows)
    man = {"folder": os.path.abspath(folder), "made": time.strftime("%Y-%m-%d %H:%M:%S"), "files": rows,
           "result": "PASS" if ok and rows else "FAIL"}
    json.dump(man, open(os.path.join(folder, "MANIFEST.json"), "w"), indent=1)
    with open(os.path.join(folder, "MANIFEST.md"), "w") as fh:
        fh.write(f"# Delivery manifest — {man['result']}\n\n{man['made']}\n\n| file | bytes | md5 | checks |\n|---|---|---|---|\n")
        for r in rows:
            q = r.get("qc")
            info = (f"{q.get('width')}x{q.get('height')} {q.get('vcodec')}/{q.get('acodec')} {q['duration']} s "
                    f"{q.get('lufs')} LUFS {q.get('true_peak')} dBTP {q['result']}") if q else (r.get("size") or ("EMPTY" if r.get("empty") else "ok"))
            fh.write(f"| {r['file']} | {r['bytes']} | {r['md5']} | {info} |\n")
    return man
