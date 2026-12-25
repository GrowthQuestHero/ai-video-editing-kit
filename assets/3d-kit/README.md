# 3D set for explainer Shorts

A script goes in, a 20 to 30 second 3D Short comes out. An AI assistant writes the shots in `film.js`, the scripts here do the rest. Read this page and the files in `new_short/`; copy shots from `example_gas_pump/film.js` when you need more ideas.

You need Google Chrome, ffmpeg with libass and Python 3 with numpy and Pillow. Made and tested on Linux. On a Mac it should work with your own voice recording, but that is not tested.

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

## The run
1. Copy this folder: `cp -r assets/3d-kit ~/k && cd ~/k`. On Linux run `bash engine/setup_cloud.sh` for the free AI voice (about 350 MB). On a Mac use your own recording.
2. `python3 engine/fast3d.py new <slug> --topic "<topic>"` makes `WORK/<date>_<slug>` in the folder you are in.
3. `story.json`: paste the script word for word. Set `hook`, `yellow`, `shots` (a new shot every 1 to 2 s), `arrows`, `clicks`, `sounds`, `cover`. Then `fast3d.py voice <folder>`: prints the time of every word and stops if a word is missing.
4. Write `object.js` (outside in his hand, inside for the cutaway, one function that moves it) and `film.js` (one line per shot). Check first that the mechanism is true.
5. `fast3d.py look <folder>` draws one picture per shot plus the cover into `sheet.jpg`. Look, fix, repeat only for the shots you changed: `look <folder> hook,wheel`.
6. Fill in `PACKAGE.md` and `CHATGPT_COVER_PROMPT.md`. `fast3d.py preview <folder>`: one 540p preview and a sheet with captions. Fix what is wrong.
7. `fast3d.py final <folder>`: sound, cover, all frames, checks, then the 4 files in `FINISHED_VIDEOS/SHORTS/<date>_<slug>/`. If one shot is broken: `final <folder> --only <shot>`.

## story.json
Every time can be: seconds, a phrase of the script (`"tiny hole"`), the second time it is said (`"click#2"`), the end of a phrase (`"every push>"`), `["phrase", 0.2]` to shift it, or `"shot:name"`. No guessed times: the words are the clock.
- `shots`: `["name", when, shift]`. A shot starts 0.06 s before its word.
- `clicks`: the loud click. Music goes silent around it, the hook box and the caption jump with it.
- `sounds`: `[sound, start, end or null, dB]`. Loops need an end. Whooshes on cuts, pops on arrows and the loud click are added by themselves. `big` = shots with the big whoosh. Names: click_soft, tick, clack, thud, bloop, ring, ping, creak, riser, whoosh_slow; loops: liquid_loop, air_loop, bubbles_loop, hum_loop.
- `recording`: the file name of your own voice recording. Pauses get shortened, words never. Otherwise `voice` am_michael.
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

## Measured
On Linux with 4 processor cores, a 20.3 s Short with 17 shots and the AI voice: voice 9 s, check pictures 17 s, 540p preview 46 s, final render 3:24, encode 24 s.
