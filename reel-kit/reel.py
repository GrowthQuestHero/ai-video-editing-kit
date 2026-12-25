#!/usr/bin/env python3
"""REEL EDITING KIT: one raw talking-head video in, one finished vertical reel out.

  python3 reel.py sfx                      build the original sound effects (assets/sfx)
  python3 reel.py test-clip                make a synthetic talking-head clip for testing
  python3 reel.py transcribe VIDEO         word timings with local whisper (Mac)
  python3 reel.py cut VIDEO                find speech, drop dead air / retakes -> jobs/<name>/edl.json
  python3 reel.py captions JOB             write animated captions (needs words.json)
  python3 reel.py render JOB               render jobs/<name>/<name>_reel.mp4 + qc.json
  python3 reel.py auto VIDEO               all of the above in one go
  python3 reel.py templates                list the animation templates (previews in previews/)

Options: --name NAME  --style styles/default.json  --jobs 2  --lang en
Never overwrites the source video. Re-running a step overwrites only files inside its job folder.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent
sys.path.insert(0, str(KIT))

from kit import captions, cutter, render, sfx  # noqa: E402

SFX_DIR = KIT / "assets" / "sfx"
JOBS = KIT / "jobs"

WHISPER_CANDIDATES = [
    os.environ.get("WHISPER_CLI", ""),
    shutil.which("whisper-cli") or "",
    "/opt/homebrew/bin/whisper-cli",
    "/usr/local/bin/whisper-cli",
]
MODEL_CANDIDATES = [
    os.environ.get("WHISPER_MODEL", ""),
    str(KIT / "models" / "ggml-small.bin"),
    str(KIT / "models" / "ggml-base.bin"),
]


def load_style(path):
    return json.loads(Path(path).read_text())


def job_dir_for(video, name):
    d = JOBS / (name or Path(video).stem)
    d.mkdir(parents=True, exist_ok=True)
    return d


def extract_audio(video, wav, rate=16000):
    render.run(["ffmpeg", "-y", "-v", "error", "-i", str(video), "-vn", "-ac", "1", "-ar", str(rate),
                "-c:a", "pcm_s16le", str(wav)])


# ------------------------------------------------------------------ commands
def cmd_sfx(a):
    made = sfx.build_all(SFX_DIR)
    print("\n".join(str(p) for p in made))


def cmd_transcribe(a, job=None):
    job = job or job_dir_for(a.video, a.name)
    exe = next((p for p in WHISPER_CANDIDATES if p and Path(p).is_file()), None)
    model = next((p for p in MODEL_CANDIDATES if p and Path(p).is_file()), None)
    if not exe or not model:
        print("whisper-cli or model not found; skipping transcript (cuts will use audio only)")
        return None
    wav = job / "audio16k.wav"
    extract_audio(a.video, wav)
    base = job / "whisper"
    render.run([exe, "-m", model, "-f", str(wav), "-l", a.lang, "-ml", "1", "-sow", "-oj", "-of", str(base),
                "-t", "4", "-np"])
    words = cutter.load_words(base.with_suffix(".json"))
    (job / "words.json").write_text(json.dumps(words, indent=1, ensure_ascii=False))
    print(f"{len(words)} words -> {job / 'words.json'}  (model: {Path(model).name})")
    return job / "words.json"


def cmd_cut(a, job=None):
    style = load_style(a.style)
    video = Path(a.video).expanduser().resolve()
    job = job or job_dir_for(video, a.name)
    meta = render.probe(video)
    if not meta["has_audio"]:
        raise SystemExit("video has no audio track; nothing to cut on")
    wav = job / "audio16k.wav"
    if not wav.exists():
        extract_audio(video, wav)
    speech, stats = cutter.speech_segments(wav, style["cut"])
    drops, words = [], None
    wpath = job / "words.json"
    if wpath.exists():
        words = cutter.load_words(wpath)
        drops = cutter.retake_drops(words, style["cut"])
    edl = cutter.build_edl(video, meta, speech, stats, drops, style["cut"], words)
    (job / "edl.json").write_text(json.dumps(edl, indent=2))
    s = edl["summary"]
    lines = [f"# Cut report: {video.name}", "",
             f"Original {s['original_s']:.1f} s, kept {s['kept_s']:.1f} s ({s['removed_pct']}% removed), "
             f"{s['cuts']} cuts.", "",
             f"Audio: noise floor {stats['noise_floor_db']} dB, voice {stats['voice_db_p95']} dB, "
             f"speech threshold {stats['threshold_db']} dB.",
             f"Transcript used: {'yes' if wpath.exists() else 'no (dead air only; run transcribe for retakes)'}", ""]
    if edl["removed"]:
        lines += ["## Removed by transcript rules", ""]
        lines += [f"- {r['start']:.2f}-{r['end']:.2f} s, {r['reason']}: \"{r['text']}\"" for r in edl["removed"]]
        lines.append("")
    lines += ["## Kept segments (set \"keep\": false in edl.json to drop one)", ""]
    lines += [f"- #{g['id']}: {g['start']:.2f}-{g['end']:.2f} s ({g['end'] - g['start']:.2f} s)"
              for g in edl["segments"]]
    (job / "CUT_REPORT.md").write_text("\n".join(lines) + "\n")
    print(f"{s['cuts']} cuts, {s['removed_pct']}% removed -> {job / 'edl.json'}")
    return job


def cmd_captions(a, job=None):
    """Write captions.ass (from words.json) and overlays.ass (from edl.json "overlays")."""
    style = load_style(a.style)
    job = Path(job or a.job)
    edl = json.loads((job / "edl.json").read_text())
    wpath = job / "words.json"
    if wpath.exists():
        groups, n = captions.build_ass(cutter.load_words(wpath), edl["segments"], style, job / "captions.ass")
        print(f"{n} words in {groups} caption cards -> {job / 'captions.ass'}")
    else:
        print("no words.json: captions skipped")
    overlays = edl.get("overlays", [])
    if overlays:
        from templates import library as tl
        theme = style if "palette" in style else load_style(KIT / "styles" / "ai_business.json")
        events, cues = [], []
        for o in overlays:
            if o["template"] not in tl.REGISTRY:
                print(f"  unknown template {o['template']}, skipped (see templates/INDEX.md)")
                continue
            th = load_style(KIT / "styles" / f"{o['theme']}.json") if o.get("theme") else theme
            ev, cu = tl.render_overlay(o["template"], o.get("params"), th, float(o["at"]), o.get("dur"))
            events += ev
            cues += [{"at": at, "sound": snd, "gain_db": g} for at, snd, g in cu]
        (job / "overlays.ass").write_text(tl.ass_header(theme) + "\n".join(events) + "\n", encoding="utf-8")
        (job / "overlays_sfx.json").write_text(json.dumps(cues, indent=1))
        print(f"{len(overlays)} animations -> {job / 'overlays.ass'}")


def cmd_templates(a):
    from templates import library as tl
    for name, t in tl.REGISTRY.items():
        print(f"{t['group']:10s} {name:16s} {t['dur']:.1f}s  {t['desc']}")


def cmd_render(a, job=None):
    style = load_style(a.style)
    job = Path(job or a.job)
    if not (SFX_DIR / "whoosh.wav").exists():
        sfx.build_all(SFX_DIR)
    qc = render.render(job, style, SFX_DIR, jobs=a.jobs)
    print(json.dumps(qc, indent=2))
    return qc


def cmd_auto(a):
    job = job_dir_for(a.video, a.name)
    beside = Path(a.video).with_suffix(".words.json")      # word times you already have, like the ones of the test clip
    if beside.exists() and not (job / "words.json").exists():
        shutil.copyfile(beside, job / "words.json")
    if not (job / "words.json").exists():
        cmd_transcribe(a, job)
    cmd_cut(a, job)
    cmd_captions(a, job)
    return cmd_render(a, job)


def cmd_test_clip(a):
    from kit import testclip
    out = testclip.make(KIT / "test")
    print(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["sfx", "test-clip", "transcribe", "cut", "captions", "render", "auto", "templates"])
    ap.add_argument("target", nargs="?", help="video file (transcribe/cut/auto) or job folder (captions/render)")
    ap.add_argument("--name")
    ap.add_argument("--style", default=str(KIT / "styles" / "default.json"))
    ap.add_argument("--jobs", type=int, default=2)
    ap.add_argument("--lang", default="en", help="whisper language, for example en or es; 'en' also keeps mixed speech in English letters")
    a = ap.parse_args()
    a.video = a.job = a.target
    if a.command in ("transcribe", "cut", "captions", "render", "auto") and not a.target:
        ap.error(f"{a.command} needs a target")
    if a.command in ("captions", "render") and not Path(a.target).is_dir():
        a.job = str(JOBS / a.target)
    {"sfx": cmd_sfx, "test-clip": cmd_test_clip, "transcribe": cmd_transcribe, "cut": cmd_cut,
     "captions": cmd_captions, "render": cmd_render, "auto": cmd_auto, "templates": cmd_templates}[a.command](a)


if __name__ == "__main__":
    try:
        main()
    except (RuntimeError, FileNotFoundError) as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)
