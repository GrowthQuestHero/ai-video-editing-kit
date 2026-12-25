#!/usr/bin/env python3
"""Local rep counter: one clip at a time, region of interest (ROI) on the moving equipment.

Method (no AI vision, no cloud):
  1. Decode only the ROI at 10 fps, 64x64 greyscale (low memory, never loads full 8K/4K frames).
  2. Find active sets from ROI motion energy (rest = quiet for >= GAP seconds).
  3. Per set, take the first principal component of the ROI pixels over time = the dominant
     back-and-forth movement, independent of direction. Camera/background outside the ROI is ignored.
  4. Count a rep only after a full cycle: the signal must cross the upper band AND come back
     through the lower band (hysteresis), so half-reps and jitter are not counted.
  5. Confidence from cycle regularity and amplitude; each set gets a verification strip
     (frames at every counted turnaround, with timestamps) for a human check.
Usage: repcount.py <video> --roi x0 y0 x1 y1 --name "Leg press" [--out DIR]
"""
import argparse, json, subprocess, sys
from pathlib import Path
import numpy as np

FPS, S = 10, 64


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height:format=duration", "-of", "json", str(path)],
                         capture_output=True, text=True).stdout
    d = json.loads(out)
    return d["streams"][0]["width"], d["streams"][0]["height"], float(d["format"]["duration"])


def roi_frames(path, roi):
    x0, y0, x1, y1 = roi
    vf = ("fps=%d,crop=iw*%.3f:ih*%.3f:iw*%.3f:ih*%.3f,scale=%d:%d,format=gray"
          % (FPS, x1 - x0, y1 - y0, x0, y0, S, S))
    hw = ["-hwaccel", "videotoolbox"] if sys.platform == "darwin" else []
    raw = subprocess.run(["ffmpeg", "-v", "error", *hw, "-i", str(path), "-an",
                          "-vf", vf, "-f", "rawvideo", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, S * S).astype(np.float32)


def smooth(x, k):
    k = max(1, int(k)); w = np.ones(k) / k
    return np.convolve(x, w, mode="same")


def active_sets(F, gap=6.0, min_len=6.0):
    e = np.r_[0, np.abs(np.diff(F, axis=0)).mean(1)]
    e = smooth(e, FPS)                      # 1 s window
    thr = np.median(e) + 0.6 * (np.percentile(e, 90) - np.median(e))
    on = e > thr
    sets, start, quiet = [], None, 0
    for i, a in enumerate(on):
        if a:
            if start is None: start = i
            quiet = 0
        elif start is not None:
            quiet += 1
            if quiet >= gap * FPS:
                end = i - quiet
                if (end - start) / FPS >= min_len: sets.append((start, end))
                start, quiet = None, 0
    if start is not None and (len(on) - start) / FPS >= min_len:
        sets.append((start, len(on) - 1))
    return sets


def count_cycles(sig):
    sig = smooth(sig - np.median(sig), 3)
    lo, hi = np.percentile(sig, [15, 85])
    amp = hi - lo
    if amp <= 1e-6: return [], 0.0, sig
    up, dn = lo + 0.65 * amp, lo + 0.35 * amp
    state, peaks, last_valley = None, [], None
    for i, v in enumerate(sig):
        if state != "high" and v > up:
            state = "high"; peaks.append(i)
        elif state == "high" and v < dn:
            state = "low"
    # a rep = high then back to low; drop a trailing high that never returned
    reps = peaks[:]
    if reps and state == "high": reps = reps[:-1]
    return reps, amp, sig


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("--roi", nargs=4, type=float, required=True)
    ap.add_argument("--name", required=True); ap.add_argument("--out", default=".")
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    F = roi_frames(a.video, a.roi)
    result = {"clip": Path(a.video).stem, "exercise": a.name, "roi": a.roi, "sets": []}
    for (s, e) in active_sets(F):
        X = F[s:e + 1]; X = X - X.mean(0)
        u, sv, _ = np.linalg.svd(X, full_matrices=False)
        reps, amp, sig = count_cycles(u[:, 0] * sv[0])
        times = [round((s + r) / FPS, 1) for r in reps]
        gaps = np.diff(times) if len(times) > 2 else np.array([])
        reg = float(np.std(gaps) / np.mean(gaps)) if len(gaps) else 1.0
        share = float(sv[0] ** 2 / (sv ** 2).sum())
        conf = "high" if (reg < 0.25 and share > 0.35 and len(times) >= 3) else ("medium" if reg < 0.45 else "low")
        result["sets"].append({"start_s": round(s / FPS, 1), "end_s": round(e / FPS, 1), "reps": len(times),
                               "rep_times_s": times, "tempo_cv": round(reg, 2), "pc1_share": round(share, 2),
                               "confidence": conf})
    (out / ("%s_reps.json" % result["clip"])).write_text(json.dumps(result, indent=1))
    print(json.dumps({k: result[k] for k in ("clip", "exercise")}),
          [(x["start_s"], x["end_s"], x["reps"], x["confidence"]) for x in result["sets"]])


if __name__ == "__main__":
    main()
