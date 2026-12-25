"""Render an edit list into a vertical 1080x1920 reel.

Pipeline (every step leaves a file you can inspect in the job folder):
  segments/seg_###.mkv  each kept range, cropped to 9:16, with its zoom level
  joined.mkv            segments stitched (no re-encode)
  mix.wav               voice + sound effects, mixed in numpy
  <name>_reel.mp4       final: loudness-normalised AAC, H.264, faststart
"""
import json
import subprocess
import wave
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

SR = 48000


def run(cmd, quiet=True):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"command failed: {' '.join(map(str, cmd))}\n{r.stderr[-2000:]}")
    return r


def probe(path):
    r = run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", str(path)])
    d = json.loads(r.stdout)
    v = next((s for s in d["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in d["streams"] if s["codec_type"] == "audio"), None)
    info = {"duration": float(d["format"]["duration"]), "has_audio": a is not None}
    if v:
        num, den = (v.get("avg_frame_rate") or "30/1").split("/")
        rot = 0
        for sd in v.get("side_data_list", []) or []:
            rot = int(sd.get("rotation", 0) or 0)
        rot = int((v.get("tags") or {}).get("rotate", rot))
        w, h = int(v["width"]), int(v["height"])
        if abs(rot) in (90, 270):
            w, h = h, w
        info.update(width=w, height=h, fps=round(float(num) / float(den or 1), 3))
    return info


def _crop_filter(style, zoom):
    W, H = style["width"], style["height"]
    fx, fy = style.get("focus_x", 0.5), style.get("focus_y", 0.4)
    zw, zh = int(round(W * zoom / 2)) * 2, int(round(H * zoom / 2)) * 2
    return (f"fps={style['fps']},scale={zw}:{zh}:force_original_aspect_ratio=increase,"
            f"crop={W}:{H}:(iw-{W})*{fx}:(ih-{H})*{fy},setsar=1")


def _encode_segment(src, seg, zoom, out, style):
    dur = seg["end"] - seg["start"]
    af = f"aresample={SR},afade=t=in:d=0.012,afade=t=out:st={max(0, dur - 0.018):.3f}:d=0.018"
    run(["ffmpeg", "-y", "-v", "error", "-ss", f"{seg['start']:.3f}", "-i", str(src), "-t", f"{dur:.3f}",
         "-vf", _crop_filter(style, zoom), "-af", af, "-ac", "2",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p",
         "-c:a", "pcm_s16le", str(out)])
    return out


def _read_wav(path):
    with wave.open(str(path), "rb") as w:
        x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float32) / 32768
        return x.reshape(-1, w.getnchannels())


def _write_wav(path, x):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(x.shape[1])
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


def render(job_dir, style, sfx_dir, jobs=2, log=print):
    job_dir = Path(job_dir)
    edl = json.loads((job_dir / "edl.json").read_text())
    src = Path(edl["source"])
    segs = [s for s in edl["segments"] if s.get("keep", True)]
    if not segs:
        raise RuntimeError("edit list has no kept segments")
    seg_dir = job_dir / "segments"
    seg_dir.mkdir(exist_ok=True)

    zooms = style["zoom_pattern"]
    plan = []
    for i, s in enumerate(segs):
        z = float(s.get("zoom", zooms[i % len(zooms)]))
        plan.append((s, z, seg_dir / f"seg_{i + 1:03d}.mkv"))

    log(f"encoding {len(plan)} segments ...")
    with ThreadPoolExecutor(max_workers=jobs) as ex:
        list(ex.map(lambda p: _encode_segment(src, p[0], p[1], p[2], style), plan))

    lst = job_dir / "segments.txt"
    lst.write_text("".join(f"file '{p[2].resolve()}'\n" for p in plan))
    joined = job_dir / "joined.mkv"
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(joined)])

    # ---- audio: voice + SFX at cut points
    voice_wav = job_dir / "voice.wav"
    run(["ffmpeg", "-y", "-v", "error", "-i", str(joined), "-vn", "-ac", "2", "-ar", str(SR),
         "-c:a", "pcm_s16le", str(voice_wav)])
    mix = _read_wav(voice_wav).copy()
    cues = []
    t = 0.0
    sfx_cfg = style.get("sfx", {})
    for i, (s, z, _) in enumerate(plan):
        if i > 0 and sfx_cfg.get("on_zoom_change") and z != plan[i - 1][1]:
            cues.append((t, sfx_cfg["on_zoom_change"]))
        t += s["end"] - s["start"]
    extra = list(edl.get("sfx", []))                 # manual cues: {"at": seconds, "sound": "pop"}
    if (job_dir / "overlays_sfx.json").exists():
        extra += json.loads((job_dir / "overlays_sfx.json").read_text())
    for c in extra:
        cues.append((float(c["at"]), c))
    for at, c in cues:
        name, gain_db, offset = c["sound"], c.get("gain_db", -20), c.get("offset", 0)
        f = Path(sfx_dir) / f"{name}.wav"
        if not f.exists():
            log(f"  missing sfx {name}, skipped")
            continue
        fx = _read_wav(f) * (10 ** (gain_db / 20))
        start = max(0, int((at + offset) * SR))
        end = min(len(mix), start + len(fx))
        if end > start:
            mix[start:end] += fx[: end - start]
    mix_wav = job_dir / "mix.wav"
    _write_wav(mix_wav, mix)

    # ---- final encode with 2-pass loudness normalisation
    L = style.get("loudness", {"I": -14, "TP": -1.5, "LRA": 11})
    meas = run(["ffmpeg", "-v", "info", "-i", str(mix_wav), "-af",
                f"loudnorm=I={L['I']}:TP={L['TP']}:LRA={L['LRA']}:print_format=json", "-f", "null", "-"])
    txt = meas.stderr
    m = json.loads(txt[txt.rfind("{"): txt.rfind("}") + 1])
    ln = (f"loudnorm=I={L['I']}:TP={L['TP']}:LRA={L['LRA']}:measured_I={m['input_i']}:"
          f"measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:"
          f"offset={m['target_offset']}:linear=true,aresample={SR}")

    name = job_dir.name
    out = job_dir / f"{name}_reel.mp4"
    fonts = Path(__file__).resolve().parents[1] / "assets" / "fonts"
    layers = []
    if (job_dir / "overlays.ass").exists():
        layers.append(job_dir / "overlays.ass")
    if style.get("captions", {}).get("enabled") and (job_dir / "captions.ass").exists():
        layers.append(job_dir / "captions.ass")
    vf = ["-vf", ",".join(f"ass={p.resolve()}:fontsdir={fonts}" for p in layers)] if layers else []
    vcodec = (["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p"] if vf
              else ["-c:v", "copy"])
    run(["ffmpeg", "-y", "-v", "error", "-i", str(joined), "-i", str(mix_wav), "-map", "0:v", "-map", "1:a",
         *vf, *vcodec, "-af", ln, "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest",
         str(out)])

    # ---- QC
    info = probe(out)
    expected = sum(s["end"] - s["start"] for s, _, _ in plan)
    q = run(["ffmpeg", "-v", "info", "-i", str(out), "-af", "loudnorm=print_format=json", "-f", "null", "-"]).stderr
    qm = json.loads(q[q.rfind("{"): q.rfind("}") + 1])
    checks = {
        "size_ok": (info.get("width"), info.get("height")) == (style["width"], style["height"]),
        "duration_ok": abs(info["duration"] - expected) < 0.25,
        "loudness_ok": abs(float(qm["input_i"]) - L["I"]) <= 1.0,
        "peak_ok": float(qm["input_tp"]) <= -0.5,
    }
    qc = {"output": str(out), "width": info.get("width"), "height": info.get("height"),
          "duration": round(info["duration"], 3), "expected_duration": round(expected, 3),
          "lufs": float(qm["input_i"]), "true_peak": float(qm["input_tp"]),
          "sfx_cues": len(cues), "checks": checks, "result": "PASS" if all(checks.values()) else "FAIL"}
    (job_dir / "qc.json").write_text(json.dumps(qc, indent=2))
    return qc
