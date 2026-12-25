# Revoice: a new voiceover on a finished video (Mac only)

It cuts your new recording to the lines of a script, takes the last good try of each line, puts it on the old video and can show your face in a small bubble.

You need: the edited video, a recording of you reading every line (repeat a line if you slip), and a script.

    1 [OPEN] First line.
    2 [PULLDOWN] Second line.
    3 [OUTRO] Last line.

Setup, once: `swiftc -O revoice/look.swift -o revoice/look` and install `uv`. The first run downloads the free Whisper speech model.

    python3 revoice/revoice.py --video old.mp4 --voice voice.mp4 --script script.md --out my_video --sections "pulldown=0:19" --music none

`--music keep` only if the old video has music and no talking. `--bubble on|off` shows or hides the face bubble.
Then read `QC.txt` and `UNCLEAR.md` in the output folder. Wrong take: run again with `--take "15=265.2-277.4"` (line = seconds in the recording).
Watch the whole video once before you publish it.
