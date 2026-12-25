# studio_objects: dark grey studio Shorts, objects only (Three.js + Remotion)

No people, no hands. First used for "Why your legs hurt" (22 Dec 2026). The voice and sound tools come from the 3D_TEMPLATES folder around it.

| Part | File |
|---|---|
| Studio, lights, reflections, lens blur, camera moves (push-in, orbit) | `studio/studio.js` |
| Red 3D arrow, painted textures, tubes | `studio/tools.js` |
| Barbell + landing dust | `objects/barbell.js` (`barbell({number, unit, plates})`, `dust()`) |
| Whole thigh muscle cut open, fiber bundle that stretches, tears, swells, heals and grows, repair cells | `objects/muscle.js` (`thigh()`, `fibers()`, `crew()`) |
| Glass bottle with any label that drains, steel gauge with needle and window | `objects/vial.js`, `objects/gauge.js` |
| Captions, cover, Remotion | `remotion/` |
| Complete example | `example_legs_hurt/` |

## New Short
1. Copy the whole 3D_TEMPLATES folder to the local disk, run `bash engine/setup_cloud.sh` (voice timing). Then `bash studio_objects/setup_cloud.sh` (makes `app`, prints the SHELL_CHROME line to export).
2. Copy `example_legs_hurt` to a work folder. `story.json`: one entry per shot. `|` = new caption, `*word*` = yellow, `arrow` = the words where the red arrow pops in, `sounds` = [name, start, end, dB]. The same shots with other words need nothing else. New shots: one entry in `film.js`.
3. `python3 timing.py <work>`, `python3 sound.py <work>`, then from `app`: `node <kit>/render.mjs <work> stills 1.5,10,16`, `... cover`, `... final` (makes out.mp4, about 40 minutes for 30 s in the cloud: 1.5 s per picture, 3 to 6 s in the muscle shots; it works in 5-second parts, so if it stops, run the same line again and it continues). Then `python3 check.py <work>/out.mp4`: it finds scrambled, black or jumping pictures.

## "Add my voice"
Put the recording in the work folder, set `"recording": "file.m4a"` in story.json, run timing, sound (mixes to -14 LUFS), final. The words must be the script. Shots, arrows and captions move to the voice. If words were changed, change `say` first.
`recording` finds the script inside the take and leaves out repeats and long pauses. Listen to the cuts or check them before delivery.

## Face cam + a take with many tries
Example: `example_legs_hurt_facecam/` (23 Dec 2026). A long take with retakes confuses the automatic word finder, so:
1. Transcribe each bit of speech on its own, pick the last clean try of every line, and put the times in `cut.py`. It makes `voice48.wav` + `edl.json` (copy the first to `voice.wav`).
2. Set the word times and shots in `timeline.json`, with `"face": {"drop": "full", "vial": "circle"}` and `"punch": [frame]` for a small zoom on a cut inside a full-screen face.
3. `face.py` takes the face pictures with the same cut list, so lips and voice stay together. Check the crops first.
4. sound, stills, final as usual. The circle is bottom left, captions move to its right.

On the Mac it uses h264_videotoolbox and one browser at a time. Not tested there; npm install needs the creator's OK.
Everything here is made in code, no outside models. Font: Inter (OFL). three.js MIT. Remotion is free for one person and small teams.
