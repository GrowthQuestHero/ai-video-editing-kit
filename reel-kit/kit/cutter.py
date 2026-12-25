"""Step 1: find speech, drop dead air, false starts, retakes and fillers.

Two layers:
  1. Audio-only voice activity detection (always works, no model needed).
  2. Word-level transcript rules (only when words.json exists):
     fillers, stutters/repeated phrases, abandoned takes ("last take wins").
Result is an edit list (edl.json) that a person can read and change.
"""
import json
import re
import wave
from difflib import SequenceMatcher

import numpy as np

FILLERS = {"um", "umm", "uh", "uhh", "uhm", "erm", "er", "ah", "ahh", "hmm", "mm", "mhm"}


# ---------------------------------------------------------------- audio VAD
def read_wav_mono(path):
    with wave.open(str(path), "rb") as w:
        sr = w.getframerate()
        ch = w.getnchannels()
        x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float32) / 32768
    if ch > 1:
        x = x.reshape(-1, ch).mean(axis=1)
    return x, sr


def speech_segments(wav_path, cfg):
    """Return [(start, end)] seconds of speech, plus the stats used."""
    x, sr = read_wav_mono(wav_path)
    hop = int(sr * 0.01)                      # 10 ms frames
    win = hop * 3
    n = max(1, (len(x) - win) // hop)
    idx = np.arange(n)[:, None] * hop + np.arange(win)[None, :]
    rms = np.sqrt(np.mean(x[idx] ** 2, axis=1) + 1e-12)
    db = 20 * np.log10(rms)
    floor = float(np.percentile(db, 10))
    loud = float(np.percentile(db, 95))
    # adaptive threshold: a fixed distance above the room noise, never far below the voice
    thr = cfg.get("threshold_db")
    if thr is None:
        thr = max(floor + 9, loud - 28)
    voiced = db > thr

    # hysteresis: fill short gaps, then drop tiny blips
    min_sil = int(cfg["min_silence"] / 0.01)
    min_sp = int(cfg["min_speech"] / 0.01)
    segs, i = [], 0
    while i < n:
        if voiced[i]:
            j = i
            while j < n and voiced[j]:
                j += 1
            segs.append([i, j])
            i = j
        else:
            i += 1
    merged = []
    for s in segs:
        if merged and s[0] - merged[-1][1] < min_sil:
            merged[-1][1] = s[1]
        else:
            merged.append(s)
    merged = [s for s in merged if s[1] - s[0] >= min_sp]

    dur = len(x) / sr
    out = []
    for a, b in merged:
        s = max(0.0, a * 0.01 - cfg["pad_before"])
        e = min(dur, b * 0.01 + 0.03 + cfg["pad_after"])
        if out and s <= out[-1][1] + cfg["merge_gap"]:
            out[-1][1] = e
        else:
            out.append([s, e])
    stats = {"noise_floor_db": round(floor, 1), "voice_db_p95": round(loud, 1),
             "threshold_db": round(thr, 1), "duration": round(dur, 3)}
    return [(round(a, 3), round(b, 3)) for a, b in out], stats


# ------------------------------------------------------------ transcript
def load_words(path):
    """Accept our own [{word,start,end}] or whisper-cli JSON made with -ml 1."""
    data = json.loads(open(path, encoding="utf-8").read())
    words = []
    if isinstance(data, dict) and "transcription" in data:
        for seg in data["transcription"]:
            text = seg.get("text", "").strip()
            if not text:
                continue
            a = seg["offsets"]["from"] / 1000
            b = seg["offsets"]["to"] / 1000
            parts = text.split()
            step = (b - a) / max(1, len(parts))
            for k, p in enumerate(parts):
                words.append({"word": p, "start": a + k * step, "end": a + (k + 1) * step})
    else:
        words = [{"word": w["word"], "start": float(w["start"]), "end": float(w["end"])} for w in data]
    return [w for w in words if norm(w["word"]) or w["word"].strip()]


def norm(word):
    return re.sub(r"[^a-z0-9']", "", word.lower())


def _phrases(words, gap):
    out, cur = [], []
    for i, w in enumerate(words):
        if cur and w["start"] - words[cur[-1]]["end"] > gap:
            out.append(cur)
            cur = []
        cur.append(i)
    if cur:
        out.append(cur)
    return out


def retake_drops(words, cfg):
    """Return a list of (start, end, reason, text) ranges to remove."""
    drops = []
    n = len(words)
    dead = [False] * n
    toks = [norm(w["word"]) for w in words]

    def kill(a, b, reason):
        if any(dead[a:b + 1]):
            return
        for k in range(a, b + 1):
            dead[k] = True
        drops.append((words[a]["start"], words[b]["end"], reason,
                      " ".join(w["word"] for w in words[a:b + 1])))

    # 1) abandoned takes: a phrase whose opening is repeated by a later phrase
    phrases = _phrases(words, cfg["phrase_gap"])
    for pi, p in enumerate(phrases):
        pt = [toks[i] for i in p if toks[i] not in FILLERS]
        if len(pt) < 2:
            continue
        for q in phrases[pi + 1: pi + 1 + cfg["retake_lookahead"]]:
            qt = [toks[i] for i in q if toks[i] not in FILLERS]
            if len(qt) < 2 or pt[:2] != qt[:2]:
                continue
            head = qt[:len(pt)]
            if SequenceMatcher(None, pt, head).ratio() >= cfg["retake_similarity"]:
                kill(p[0], p[-1], "retake (later take kept)")
                break

    # 2) immediate repeats / stutters inside the speech: "so today so today I"
    for size in range(6, 0, -1):
        i = 0
        while i + 2 * size <= n:
            a = toks[i:i + size]
            b = toks[i + size:i + 2 * size]
            if a == b and all(a) and not any(dead[i:i + 2 * size]):
                if size > 1 or len(a[0]) <= 4:   # single repeated word only for short words
                    kill(i, i + size - 1, "repeat/stutter")
                    i += size
                    continue
            i += 1

    # 3) fillers
    for i, t in enumerate(toks):
        if t in FILLERS and not dead[i]:
            kill(i, i, "filler")

    return sorted(drops)


# --------------------------------------------------------------- ranges
def subtract(keeps, drops, min_len=0.12):
    out = []
    for s, e in keeps:
        pieces = [(s, e)]
        for ds, de, *_ in drops:
            nxt = []
            for a, b in pieces:
                if de <= a or ds >= b:
                    nxt.append((a, b))
                    continue
                if ds > a:
                    nxt.append((a, ds))
                if de < b:
                    nxt.append((de, b))
            pieces = nxt
        out.extend(p for p in pieces if p[1] - p[0] >= min_len)
    return [(round(a, 3), round(b, 3)) for a, b in out]


def build_edl(source, meta, speech, stats, drops, cfg, words=None):
    keeps = subtract(speech, drops) if drops else speech
    if words:
        # drop slivers left over from padding: a kept piece must contain a surviving word
        alive = [w for w in words
                 if not any(ds <= (w["start"] + w["end"]) / 2 <= de for ds, de, *_ in drops)]
        keeps = [(a, b) for a, b in keeps
                 if any(min(b, w["end"]) - max(a, w["start"]) > 0.05 for w in alive)]
    segs = []
    for i, (a, b) in enumerate(keeps):
        segs.append({"id": i + 1, "start": a, "end": b, "keep": True})
    kept = sum(b - a for a, b in keeps)
    return {
        "source": str(source),
        "source_info": meta,
        "audio_stats": stats,
        "settings": cfg,
        "removed": [{"start": round(a, 3), "end": round(b, 3), "reason": r, "text": t}
                    for a, b, r, t in drops],
        "segments": segs,
        "summary": {"original_s": stats["duration"], "kept_s": round(kept, 3),
                    "removed_pct": round(100 * (1 - kept / max(stats["duration"], 1e-6)), 1),
                    "cuts": max(0, len(segs) - 1)},
    }
