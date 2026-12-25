# Reel kit: 58 animations for vertical videos

![18 of the 58 animations](previews/SAMPLE.jpg)

[See all 58](previews/GALLERY.jpg)

One raw talking video goes in, one 1080x1920 reel comes out: silence and retakes cut, captions word by word, zooms, sounds, and any of the 58 animations on top.
Everything is original code. The sounds are calculated with numpy. No paid files, no internet needed.

## What you need

- Python 3.9 or newer with `numpy` (`pip3 install numpy`)
- `ffmpeg` with libass. On a Mac: `brew install ffmpeg-full` (the plain `ffmpeg` can't draw text). On Ubuntu: `sudo apt install ffmpeg`
- For captions and automatic retake cuts: `whisper-cli` from [whisper.cpp](https://github.com/ggml-org/whisper.cpp) and the model file `ggml-small.bin`. Put the model in `models/` or set `WHISPER_MODEL` to its path. Without it, only silence is cut and there are no captions.

## Quick start

```bash
cd reel-kit
python3 reel.py auto ~/path/to/my_video.mp4 --name my_first_reel
```

The finished reel is `jobs/my_first_reel/my_first_reel_reel.mp4`.

No video at hand? This makes a test video with a computer voice and turns it into a reel:

```bash
python3 reel.py test-clip
python3 reel.py auto test/test_talking_head.mp4 --name demo
```

## Step by step

| Command | What it does | What to look at |
|---|---|---|
| `python3 reel.py transcribe VIDEO --name N` | finds the time of every word | `jobs/N/words.json` |
| `python3 reel.py cut VIDEO --name N` | removes silence, false starts, repeated takes and filler words | `jobs/N/CUT_REPORT.md`, `jobs/N/edl.json` |
| `python3 reel.py captions N` | writes the captions and your animations | `jobs/N/captions.ass` |
| `python3 reel.py render N` | crop, zooms, sounds, loudness -14 LUFS | `jobs/N/N_reel.mp4`, `jobs/N/qc.json` |
| `python3 reel.py templates` | lists all animations | `templates/INDEX.md` |

You can change `edl.json` by hand: set `"keep": false` on a part, change its `"zoom"`, or add an animation:

```json
"overlays": [
  {"template": "day_stamp", "at": 0.0, "params": {"day": 48}},
  {"template": "rep_counter", "at": 6.5, "params": {"reps": 10}, "theme": "gym_iron"}
]
```

All animations with their settings are in [templates/INDEX.md](templates/INDEX.md), and each has a preview clip with sound in `previews/`.

## Your own look

`styles/default.json` holds fonts, colours, caption size and place, zooms and sound levels. Copy it to `styles/yourname.json` and add `--style styles/yourname.json`.
There are 6 ready themes:

![The 6 themes](previews/THEMES.jpg)

## Good to know

- Your source video is never changed. Each run writes only inside `jobs/<name>/`.
- The crop does not follow your face. Set `focus_x` and `focus_y` in the style file if you don't sit in the middle.

Tested on Linux. The code is under the MIT licence. The fonts in `assets/fonts` have their own free licences, see `assets/fonts/licenses`.
