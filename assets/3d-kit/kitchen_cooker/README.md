# kitchen_cooker: Nepali home kitchen, gas stove, pressure cooker

Made for the pressure cooker Short (Dec 24, 2026). Reuse it for the rice cooker Short and other kitchen topics. `preview.jpg` shows what it looks like. No brand names, no lid text.

## Use it in a new Short
1. Copy this folder into the episode folder: `cp -r 3D_TEMPLATES/kitchen_cooker <episode>/`
2. In `film.js`:
```js
import {kitchen,thali} from './kitchen_cooker/kitchen.js'
import * as K from './kitchen_cooker/cooker.js'
kitchen()                       // wall, tiles, window with hills, plates, dabbas, brass pots, gas cylinder, counter. kitchen({wall:'#c96f3b'}) = other colour
```
3. In every shot: `place(...)` (kitchen) or `inside(...)` (dark stage) first, then `K.resetRig({...})`, then what moves, and `K.finish()` last. Without `finish()` the steam of the shot before stays on screen.

Metres, counter top at y = 0, cooker on the right burner. `K.W3(x,y,z)` turns a point of the cooker into a point of the scene (hole at y .172, gap under the weight at y .161).

| What | How |
|---|---|
| stage and state | `resetRig({t, dark, open, pot, left, right})`: dark stage, cutaway 0..1, open pot shown, flames left and right 0..1 |
| cut the cooker open | `setOpen(0..1)`: 0 closed, 1 the front half is gone |
| the weight | `setWeight(t, lift, wobble, show)`: real lift is .002 to .003. The pin stays above the hole |
| whistle steam | `jets(t, t => 0..1, {reach, clear, sp, al})`: sideways from under the weight, clear at the metal, white further out |
| other steam | `rise(t, point, amount, {...})` soft cloud, `fog(t, amount)` steam inside the cooker |
| pressure | `push(t, size)` orange arrows, `dashes(t, 'plug'/'out'/'up', amount)` blue dashes, `glowRing(0..1)` rubber ring |
| food | `potC[i].soft(0..1)` breaks a potato in the cooker open, `potP` = the ones in the open pot |
| plate | `thali(radius)` |

For a rice cooker: keep `kitchen()` and the stove hidden (`K.rig.visible=false`), build the rice cooker with the same lathe idea as `turned(...)` in `cooker.js`, and reuse `Puffs`, `rise` and `boil`.

## example_pressure_cooker
The whole Short: `film.js` (27 shots), `make.py` (voice times to shots and captions), `sound.py` (whistle, clink, hiss, all calculated), `look.py`, `preview.py`, `final.py`, `enc.py`, `cover/` (three layers put together, open mouth and wide eyes painted on the 3D head), `voice_cut/` (last clean takes from the phone recording). Set `KIT` to the folder where 3D_TEMPLATES was copied. `cover/` needs `timeline.json` and `kitchen_cooker/` next to its `film.js`; `voice_cut/build.py` needs `phone.flac`, the sound of the phone video. The cut voice itself is not here, it is in the project files under `WORK/2026-12-24_pressure-cooker/voice/`.

Order: `voice_cut/build.py 1.07`, `make.py`, `look.py all`, `preview.py`, `final.py`, `enc.py`. The flat graphics (pressure bar, red X, temperatures) are at the end of `film.js`.

Measured in the cloud, 4 cores: 540p preview 56 s, 845 final pictures 5 min 12 s, encode 39 s.

## Traps
- Closed, the cooker is one full shape. Cut open, it is made of pieces that follow the clip planes. Keep the switch in `setOpen`, otherwise a seam shows on the metal.
- Captions sit at y 1235 (64%). Frame the weight above or below that.
- The man's 3D face has no mouth that opens. Shock works better with a jump, raised hands and wide eyes.
