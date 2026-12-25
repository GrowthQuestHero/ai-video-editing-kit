# AI Video Editing Kit

Free 3D pop-ups, 58 animations and scripts for editing videos with an AI assistant such as Claude. The assistant plans the edit, the scripts cut, animate, mix and check the video on your own computer. Free to use, also for paid work.

![Some of the 3D pop-ups](assets/preview.jpg)

**To download everything:** click the green **Code** button at the top of this page, then **Download ZIP**.

## What do you want to do?

| I want to | Go to |
| --- | --- |
| put 3D pop-ups in my video | [assets/popups](assets/popups): 35 pop-ups, each as a PNG and as a moving MOV with a see-through background. They work in CapCut, Premiere Pro, DaVinci Resolve and others |
| turn one talking video into a reel | [reel-kit](reel-kit): one command cuts the silence and adds captions, zooms and sounds. Comes with 58 animations and 6 themes |
| edit a bigger video with an AI assistant | `engine` and [guides/JOBS.md](guides/JOBS.md): transcript, cut, plan, look test, motion, sound, final video and checks |
| make a 3D explainer Short | [assets/3d-kit](assets/3d-kit): a man, scenes, a red arrow, captions, sounds and covers |
| put a new voice on a finished video | [revoice](revoice/HOW_TO.md) (Mac only) |
| edit better | [guides/EDITING_RULES.md](guides/EDITING_RULES.md): one page of rules, learned from real edits |

Also here: `graphics` (the code for captions, number cards, checklists and chapter cards), `popup-source` (the Blender scripts behind the pop-ups) and `assets/other` (a birthday clip, two phones with AI faces, a label, a ruler, a glowing frame).

## Set up the engine

You need Python 3.9 or newer and ffmpeg with text support. On a Mac:

    brew install ffmpeg-full whisper-cpp
    python3 -m venv .venv && source .venv/bin/activate
    pip install numpy pillow
    mkdir -p models && curl -L -o models/ggml-small.bin https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-small.bin

On Ubuntu use `sudo apt install ffmpeg` in the first line and build [whisper.cpp](https://github.com/ggml-org/whisper.cpp) yourself. Whisper and its model (about 470 MB) are only needed for videos where you talk. Run `source .venv/bin/activate` again whenever you open a new terminal.

Test it. This makes its own sample clips and runs all seven jobs in a few minutes:

    bash tests/run_test.sh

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
- Tested: the engine on a Mac and on Linux, the reel kit and the 3D set on Linux. Not tested: Windows, and `revoice` and `popup-source` after they moved into this kit. `popup-source` needs Blender's Python package (`bpy`) and scikit-image.

## Licence

MIT, see [LICENSE](LICENSE). Fonts, the 3D man and three.js have their own free licences, see [THIRD_PARTY.md](THIRD_PARTY.md).
