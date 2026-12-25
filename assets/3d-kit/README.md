# 3D_TEMPLATES: the kit behind "Make it. Short. Style: story. Fast."

This page is the how-to. Read only this file and the two in `new_short/`; copy shots from `example_gas_pump/film.js` when you need more ideas.

| Folder | What it is |
|---|---|
| `1_character` | the man (yellow T-shirt), his poses, faces, grips. `previews/poses.jpg`, `previews/grips.jpg` |
| `2_scene` | `gas_station.js` (outdoor) and `room.js` (kitchen, office, bathroom, garage with a counter) |
| `3_red_arrow` | the arrow with its bounce. It moves itself out of the way of the hook box and the frame edges |
| `4_captions` | centre captions and the red hook box, made from the word times |
| `5_sounds` | 21 own sounds and a music loop, plus the mixer (-14 LUFS) |
| `6_cover` | cover layout with the safe box x 174-906, y 220-1440 |
| `new_short` | a complete small Short (click pen). Copy it, then swap object, scene and script |
| `example_gas_pump` | the gas pump Short in this kit |
| `studio_objects` | second look: dark grey studio, objects only, no people (Three.js + Remotion): studio, lights, camera moves, barbell, muscle, bottle, gauge. Has its own README |
| `engine` | renderer, voice, cameras (`shots.js`), shape helpers (`kit.js`), `fast3d.py` |

## The run (minutes from the creator's message)
0. **0:00** Copy the kit to the local disk (the project folder is slow): `cp -r /mnt/project-files/ASSETS/library/3D_TEMPLATES ~/k && cd ~/k && bash engine/setup_cloud.sh`
1. **0:30** `python3 engine/fast3d.py new <slug> --topic "<topic>" --started <time of the message, UTC, like 2026-12-22T11:02:12Z>` prints the work folder.
2. **1:00** `story.json`: paste the script word for word. Set `hook`, `yellow`, `shots` (a new shot every 1 to 2 s), `arrows`, `clicks`, `sounds`, `cover`. Then `fast3d.py voice <folder>`: prints every word time and stops if a word is missing.
3. **2:00** Write `object.js` (outside in his hand, inside for the cutaway, one function that moves it) and `film.js` (one line per shot). Check the mechanism is true first: one quick search.
4. **6:00** `fast3d.py look <folder>` draws one picture per shot plus the cover into `sheet.jpg`. Look, fix, repeat only for the shots you changed: `look <folder> hook,wheel`.
5. **9:00** Fill in `PACKAGE.md` and `CHATGPT_COVER_PROMPT.md`. `fast3d.py preview <folder>`: the one 540p preview and a sheet with captions. Fix what is wrong.
6. **11:00** `fast3d.py final <folder>`: sound, cover, all frames, checks, then the 4 files in `FINISHED_VIDEOS/SHORTS/<date>_<slug>/`. Prints "took mm:ss". A 26 s Short needs about 5 minutes here.
7. Copy the 4 files to the same folder on the Mac.  If one shot is broken: `final <folder> --only <shot>`.

## story.json
Every time can be: seconds, a phrase of the script (`"tiny hole"`), the second time it is said (`"click#2"`), the end of a phrase (`"every push>"`), `["phrase", 0.2]` to shift it, or `"shot:name"`. No guessed times: the words are the clock.
- `shots`: `["name", when, shift]`. A shot starts 0.06 s before its word.
- `clicks`: the loud click. Music goes silent around it, the hook box and the caption jump with it.
- `sounds`: `[sound, start, end or null, dB]`. Loops need an end. Whooshes on cuts, pops on arrows and the loud click are added by themselves. `big` = shots with the big whoosh. Names: click_soft, tick, clack, thud, bloop, ring, ping, creak, riser, whoosh_slow; loops: liquid_loop, air_loop, bubbles_loop, hum_loop.
- `recording`: a file name if the creator sent a voice recording. Pauses get shortened, words never. Otherwise `voice` am_michael.
- `say`: only for a script in Roman Hindi or Nepali: the same words in Devanagari, one for one, so the AI voice reads them right. The captions keep the spelling of the script.
- `hook_at`: `[x, y, size %]` for each of the first shots, to keep the box off his face.

## film.js in one minute
Metres, y up, floor at -0.95, counter top at 0. He faces the camera at yaw 0; in his own frame x = his left, y = height from the floor (chest 1.25, eyes 1.64), z = forward.
- `place(point, size)` = real scene, sharp shadows around that point. `inside(point, size)` = dark cutaway stage. One of them first in every shot.
- Poses: `idle`, `holds(q, obj, grip, {at, dir, up, gaze, face, hand})`, `shocked`, `presses(q, point)`. Faces: `shock, smile, think, curious`.
- Grips: `fist(...)` for handles, `clicker(...)` thumb on top, `pinch(...)` two fingers, `touch(...)` fingertip.
- Cameras: `shot(q, point, width, {yaw, el, from, to, tip, ang})` whips in and keeps creeping, `travel(q, a, b, width)`, `hit(r, t, second)` for a knock. Width: face .45, bust .8, waist 1.2, body 2.4, hand .30, small part .03.
- `at("phrase", n, end)` and `CLICKS` give times. Everything must follow from q.t, frames are drawn out of order.
- Helpers in `kit.js`: `slab` (flat plate from an outline), `wheel` (cams, ratchets, slotted rings), `gear`, `spring`, `halfPipe`, `tube`, `cyl`, `roundedBox`, `sign`, materials `M`. Bright colours for moving parts: blue, green, yellow, pink; grey and dark blue for the rest.
- Keep the subject in the upper third (cameras do this), captions sit in the middle.

## Measured (Dec 22, cloud, 4 cores)
Test with a click pen, 20.3 s, 17 shots, AI voice: about 8 minutes in all, writing included. Voice 9 s, check pictures 17 s, 540p preview 46 s, final render 3:24, encode 24 s, all checks passed.

## On a Mac
Works with Chrome, Python 3 with numpy and Pillow, and the ffmpeg there: one browser, Metal, h264_videotoolbox. No AI voice there, so it needs `recording`. Not timed on the Mac yet. The Claude project is the normal place.
