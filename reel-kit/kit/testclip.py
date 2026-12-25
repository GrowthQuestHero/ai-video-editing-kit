"""Build a synthetic talking-head clip with known mistakes, for testing the kit.

Uses ffmpeg's flite voice, or the Mac's own voice. It contains an abandoned take, a filler,
a stutter and long pauses, and writes the matching words.json (approximate
word timings) so the retake rules can be checked without whisper.
"""
import json
import shutil
import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np

SR = 48000
SCRIPT = [
    ("hey so today I want to", 1.3),
    ("hey so today I want to show you how I edit my reels for free", 0.9),
    ("um", 0.7),
    ("the first trick is to cut every single pause", 1.6),
    ("then add the the captions so people can follow along", 1.1),
    ("and finally a little zoom on every cut keeps it moving", 0.8),
]


def _say(text, path):
    out = ["-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", str(path)]
    flite = ["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"flite=text='{text}':voice=slt"]
    if subprocess.run(flite + out, capture_output=True).returncode != 0:      # this ffmpeg has no flite voice
        if not shutil.which("say"):
            raise RuntimeError("no computer voice found (ffmpeg with flite, or a Mac); use a video of your own")
        subprocess.run(["say", "-o", f"{path}.aiff", text], check=True)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f"{path}.aiff"] + out, check=True)
    with wave.open(str(path), "rb") as w:
        return np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float32) / 32768


def _trim(x, thr=0.01):
    idx = np.where(np.abs(x) > thr)[0]
    return x[idx[0]: idx[-1] + 1] if len(idx) else x


def make(out_dir):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix="reelkit_"))
    rng = np.random.default_rng(0)
    audio, words, t = [np.zeros(int(SR * 0.6))], [], 0.6
    for i, (text, gap) in enumerate(SCRIPT):
        x = _trim(_say(text, tmp / f"_p{i}.wav"))
        dur = len(x) / SR
        toks = text.split()
        weights = np.array([len(w) + 1 for w in toks], float)
        edges = np.concatenate([[0], np.cumsum(weights) / weights.sum()]) * dur
        for k, w in enumerate(toks):
            words.append({"word": w, "start": round(t + edges[k], 3), "end": round(t + edges[k + 1], 3)})
        audio += [x, np.zeros(int(SR * gap))]
        t += dur + gap
    sig = np.concatenate(audio)
    sig = sig + rng.standard_normal(len(sig)) * 0.002          # room tone
    wav = tmp / "_voice.wav"
    with wave.open(str(wav), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(sig, -1, 1) * 32767).astype("<i2").tobytes())
    video = out_dir / "test_talking_head.mp4"
    dur = len(sig) / SR
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"testsrc2=size=1920x1080:rate=30:d={dur:.3f}",
                    "-i", str(wav), "-vf", "drawtext=text='%{pts\\:hms}':fontsize=90:fontcolor=white:"
                    "box=1:boxcolor=black@0.6:x=(w-tw)/2:y=h-200",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "160k", "-shortest", str(video)], check=True)
    (out_dir / "test_talking_head.words.json").write_text(json.dumps(words, indent=1))
    return video
