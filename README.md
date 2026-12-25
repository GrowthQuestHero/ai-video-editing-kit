# AI Video Editing Kit

Scripts, graphics and 3D pop-ups for editing videos with an AI assistant such as Claude. The assistant plans the edit in small JSON files, and the scripts cut, animate, mix and check the video on your own computer. Free to use, also for paid work.

![Some of the 3D pop-ups](assets/preview.jpg)

## Just want the pop-ups?

Open [assets/popups](assets/popups). Each one is a PNG with a see-through background and a MOV that moves. Drop them into CapCut, Premiere Pro, DaVinci Resolve or any other editor.

## What is inside

| Folder | What it is |
| --- | --- |
| `assets/popups` | 35 3D pop-ups: gym exercises, arrows, faces, signs |
| `assets/3d-kit` | A small 3D set for explainer Shorts: a man, scenes, a red arrow, captions, sounds, covers. It has its own README |
| `assets/other` | A birthday clip, two phones with AI faces, a label, a ruler, a glowing frame |
| `engine` | `mmv.py`: transcript, cut, beat plan, look test, motion, sound, final video and checks |
| `graphics` | The code that draws captions, number cards, checklists and chapter cards |
| `revoice` | Puts a new voiceover on a finished video (Mac only) |
| `popup-source` | The Blender scripts behind the pop-ups |
| `guides` | How the seven jobs work and what the JSON files look like |

## Set up the engine

Tested on a Mac only. You need Python 3.9 or newer and ffmpeg.

    brew install ffmpeg whisper-cpp
    python3 -m venv .venv && source .venv/bin/activate
    pip install numpy pillow
    mkdir -p models && curl -L -o models/ggml-small.bin https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-small.bin

Run `source .venv/bin/activate` again whenever you open a new terminal. The last line gets the speech model (about 470 MB). You need it only for videos where you talk.

Test it. This makes its own sample clips and runs all seven jobs in a few minutes:

    zsh tests/run_test.sh

## Make a video

1. Put `logo.jpg`, `intro.mp4` and `outro.mp4` in `my_brand`. No intro or outro? Add `--no-intro-outro` to job 7.
2. Put your music and sounds in `audio`.
3. Open this folder in Claude Code (or a similar assistant) and write: *Edit the clips in this folder with engine/mmv.py. Topic: ...*

By hand it looks like this:

    python3 engine/mmv.py init my_clips --work work/video1 --final work/video1_final --kind talking --day 1 --master me.mp4
    python3 engine/mmv.py job1 work/video1
    python3 engine/mmv.py approve work/video1 1

[guides/JOBS.md](guides/JOBS.md) explains every job. The files in `tests/fixtures` are small working examples.

## Good to know

- Nothing is uploaded. Everything runs on your computer.
- Always watch the finished video yourself. The checks find black frames, wrong loudness and graphics over a face, but not a bad story.
- The pop-up scripts need Blender's Python package (`bpy`) and scikit-image. `revoice` and `popup-source` were not tested again after they moved into this kit.

## Licence

MIT, see [LICENSE](LICENSE). Fonts, the 3D man and three.js have their own free licences, see [THIRD_PARTY.md](THIRD_PARTY.md).
