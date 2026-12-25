# The seven jobs

Run everything with `python3 engine/mmv.py ...`. `W` is the work folder of the video, `F` the folder for the final files.
Each job starts only after the one before it is approved: `python3 engine/mmv.py approve W 1`.

| Job | Claude writes (in WORK) | Command | Script output | Machine checks |
|---|---|---|---|---|
| 0 | — | `init SRC --work W --final F --kind talking\|gym --day N --master FILE [--angle B=FILE] [--language ne]` | `W/mmv_project.json` | — |
| 1 Transcript + sync | `01_TRANSCRIPT_to_fix.md` (questions, offsets, `[?]`) | `job1 W [--no-transcribe]` | FOOTAGE_LIST, `01_TRANSCRIPT_raw.md`, `01_words.json` (word timings), sync offsets | numbers list, low-confidence words |
| 2 Cut | `02_cut.json` | `job2 W` | `02_cut_preview_540p.mp4` | files exist, in/out inside the clip, part lengths |
| 3 Beat map | `03_beats.json` (+ `03_BEAT_MAP.md`) | `job3 W` | — | every clip once in order, graphic types, Devanagari, `[?]`, pacing |
| 4 Look test | `04_look.json` `[{name, beat, t}]`; face boxes in `mmv_project.json` | `job4 W` | `04_LOOK_TEST/` 1080p stills (4K with --4k) + FACEBOX copies + sheet | graphics never on the face |
| 5 Motion | — | `job5 W [--vertical]` | `05_preview_1080p.mp4` + sheet | length = edit ±0.5 s, face, black gaps |
| 6 Sound | `06_sound.json` | `job6 W [--hook S]` | `06_preview_1080p_sound.mp4` + `_report.json` | music covers timeline, no music silence outside declared gaps, voice ≥ 6 dB over music, −14 LUFS ±1, ≤ −1 dBTP |
| 7 Final | `07_short_cut.json`, `07_short_beats.json`, `07_short_sound.json`; then YOUTUBE_PACKAGE.md, CREDITS, 3 thumbnails (v1-v3) + GPT_THUMBNAIL_PROMPTS.md | `job7 W --name Day_NN [--hook S] [--intro F --outro F] [--no-intro-outro] [--4k]` | 1080p long (4K only with --4k, when you ask for 4K) (cold open → brand intro → rest → brand outro, logo only on the main video) + 9:16 Short with logo (no intro/outro) in FINAL, `07_QC_REPORT.md` with the chapter shift | 1920x1080 (3840x2160 with --4k) / 1080x1920, H.264 (h264_videotoolbox) + AAC yuv420p, length (edit + intro + outro), loudness, true peak ≤ −1.5, black gaps (outside the bumpers), intro_present, outro_present, Short 40–60 s |
| deliver | — | `organize F` then `manifest F/READY_TO_UPLOAD` | READY_TO_UPLOAD + MANIFEST.md/json | md5 re-verified, every video re-QC'd, no empty text files |

Other commands: `status W` (where the project is), `qc FILE --kind long|short`, and the tools `probe sync cut pacing sheet loud master mux encode4k logo split join organize` (see `mmv.py -h`).

## File formats (details in the module docstrings)
- Cut clip: `{"file", "src_in", "src_out", "text", "sec", "cropx" (face position for 9:16), "audio": false (mute camera)}`.
- Beat: `{"clip_start", "clip_end", "picture": "A|B|…", "treatment": "AR|AR+CAP|AR+SIDE|CANVAS|SCREEN|CHAPTER", "zoom": "|push|punch", "graphics": [...], "screen": {"file","t","rect"}}` — `mmv_motion.py`.
- Graphic types (mint: caption, number, headline, checklist, tag, pill, chapter, box; gym: gymtag, gymtitle, gymcap) and options — `mmv_gfx.py`. Mint drawing comes from graphics/mint_canvas/mintlib.py.
- Sound spec — `mmv_sound.py` (music `level_lufs` = un-ducked loudness, looped with 2 s crossfades, never silence-padded).

