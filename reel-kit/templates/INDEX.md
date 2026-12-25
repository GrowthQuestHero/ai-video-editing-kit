# Animation templates (all original)

58 animations and 6 style themes, all written from scratch in code. No paid kit files were used.
Every template has a preview clip with sound in `previews/` (named `group__template.mp4`).
See all of them at once in `previews/GALLERY.jpg`, and the themes in `previews/THEMES.jpg`.

## How to use one in a reel

Add it to `jobs/<name>/edl.json`, then run `captions` and `render`:

```json
"overlays": [
  {"template": "day_stamp", "at": 0.0, "params": {"day": 48}},
  {"template": "rep_counter", "at": 6.5, "params": {"reps": 10}, "theme": "gym_iron"}
]
```

`at` is seconds in the finished reel. `dur` (optional) changes the length. `theme` (optional) overrides the reel's style.
Sound effects for each animation are added automatically.

## Themes (`styles/`)

| Theme | Look |
|---|---|
| `gym_iron` | Black and red with volt highlights, heavy captions |
| `travel_postcard` | Cream cards, teal and sunset orange |
| `daily_log` | Off-white and forest green, mono timestamps |
| `ai_business` | Navy, electric blue and gold |
| `nepal_sunrise` | Crimson and saffron with cream cards |
| `clean_minimal` | White, black and one orange accent |

Use one with `--style styles/gym_iron.json`.

## Hooks and titles

| Template | What it does | Change with |
|---|---|---|
| `hook_slam` | Big title slams in with a screen shake and an accent bar. | `line1`, `line2` |
| `hook_typewriter` | Line types itself out with a blinking cursor and soft keys. | `text`, `label` |
| `hook_split` | Two lines slide in from opposite sides and lock together. | `left`, `right` |
| `big_word` | One giant word with a marker block wiping in behind it. | `word`, `sub` |
| `question_pop` | A question card pops with a bouncing question-mark badge. | `q` |
| `focus_box` | Draws a selection box around something with a small label tag. | `x`, `y`, `w`, `h`, `label` |
| `countdown_hook` | 3-2-1 countdown punches in, then the title lands. | `title`, `sub` |
| `stop_scroll` | Flashing 'WAIT.' banner, then the reason to keep watching. | `flash`, `line` |
| `myth_fact` | MYTH gets stamped red, then FACT flips in green. | `myth`, `fact` |
| `highlight_sentence` | A sentence appears word by word; the key word gets a marker block. | `words`, `key` |

## Daily logs

| Template | What it does | Change with |
|---|---|---|
| `day_stamp` | DAY number rolls up fast, then stamps with a ring. | `day`, `of`, `tag` |
| `rec_timestamp` | Camera-style REC dot with date and time in the corner. | `date`, `time`, `place` |
| `progress_1pct` | Year progress bar fills to today and counts the percent. | `label`, `day`, `of` |
| `checklist` | Today's tasks appear and get ticked off one by one. | `title`, `items` |
| `day_timeline` | Morning-to-night timeline; dots light up as the day moves. | `stops`, `active` |
| `energy_meter` | Five-segment energy / mood meter that fills up. | `label`, `level` |
| `alarm_clock` | Clock face; hands spin to the wake-up time, then it rings. | `hour`, `minute`, `label` |
| `streak_flame` | Flame flickers up beside a streak count. | `days`, `label` |
| `journal_note` | Lined notebook card; today's notes write in line by line. | `title`, `lines` |
| `calendar_tile` | Tear-off calendar tile flips to today's date. | `month`, `day`, `weekday` |
| `weather_now` | Sun with spinning rays, temperature counts up, place below. | `temp`, `place`, `note` |

## Gym

| Template | What it does | Change with |
|---|---|---|
| `rep_counter` | Huge rep number ticks up with a pop on every rep. | `reps`, `rep_s`, `label` |
| `set_tracker` | SET x / y with blocks that fill set by set. | `set`, `of`, `exercise` |
| `pr_burst` | NEW PR badge with burst lines shooting out and a heavy hit. | `title`, `value` |
| `weight_plate` | Plate-shaped tag spins in with the weight on it. | `kg`, `unit`, `x`, `y` |
| `rest_timer` | Rest countdown with a shrinking bar; turns red at the end. | `seconds`, `label` |
| `heartbeat` | Heart-rate line draws across the screen with a BPM count. | `bpm`, `label` |
| `exercise_title` | Exercise name bar with sets x reps chip slides in low. | `name`, `scheme`, `muscle` |
| `split_chips` | PUSH / PULL / LEGS chips; today's one lights up. | `days`, `today` |
| `macro_rings` | Protein / carbs / fat rings fill with gram counts. | `macros` |
| `water_glasses` | Eight glasses fill one by one for water intake. | `glasses`, `goal`, `label` |
| `workout_summary` | End-of-session stats: time, calories, volume, all counting up. | `minutes`, `kcal`, `kg` |

## Travel

| Template | What it does | Change with |
|---|---|---|
| `location_pin` | Map pin drops and bounces; place name slides in under it. | `place`, `country`, `coords` |
| `route_line` | Dotted route draws from A to B with a distance count-up. | `a`, `b`, `km`, `mode` |
| `passport_stamp` | Rotated passport stamp slams onto the frame. | `top`, `mid`, `date` |
| `postcard_title` | Postcard-style frame: 'Greetings from' + big place name. | `pre`, `place`, `sub` |
| `travel_stats` | Three trip stats count up side by side. | `stats` |
| `chapter_card` | Full-screen chapter card for a new part of the trip or day. | `num`, `title`, `sub` |
| `flight_path` | Plane flies a dotted arc between two airport codes. | `from`, `to`, `from_city`, `to_city`, `hours` |
| `polaroid` | Polaroid frame drops in with a handwritten caption; centre stays clear. | `caption` |
| `budget_tracker` | Trip spend counts up against a budget bar. | `spent`, `budget`, `currency`, `label` |
| `local_word` | Learn-a-word card: word, how to say it, what it means. | `word`, `say`, `means`, `lang` |
| `altitude_meter` | Vertical altitude gauge climbs with a metre count (treks, hikes). | `metres`, `place` |

## AI x business

| Template | What it does | Change with |
|---|---|---|
| `stat_count` | Big stat counts up with an up-arrow and a label. | `value`, `prefix`, `suffix`, `label` |
| `bar_compare` | Before/after bars grow side by side with values. | `a_label`, `a`, `b_label`, `b`, `unit` |
| `numbered_steps` | Numbered steps slide in one after another. | `title`, `steps` |
| `strike_swap` | Old idea gets struck through; new idea pops in. | `old`, `new` |
| `quote_card` | Big quote marks, a quote in serif, and who said it. | `quote`, `by` |
| `lower_third` | Name bar slides in at the bottom with a role line. | `name`, `role` |
| `notification` | Phone-style notification slides down from the top. | `app`, `title`, `body`, `time` |
| `poll_card` | Two-option poll; bars fill to the percentages. | `q`, `a`, `b` |
| `price_tag` | Swinging price tag with a sale strike and the new price. | `old`, `new`, `label` |
| `tool_stack` | App-style tiles pop in a row with names (your tool stack). | `tools` |

## Outros and transitions

| Template | What it does | Change with |
|---|---|---|
| `follow_pill` | Pulsing 'follow' pill with a plus badge. | `text` |
| `color_wipe` | Full-screen diagonal colour wipe for scene changes. | - |
| `end_card` | End screen: see you tomorrow + next day teaser. | `line`, `next` |
| `part_two` | 'PART 2' card with a pulsing arrow to tease the next video. | `line`, `sub` |
| `watch_again` | Circular replay arrow spins with 'watch it again'. | `line` |

## Add your own

Copy any function in `templates/library.py`, rename it, change the text, shapes and timing, then run
`python3 templates/preview.py <name>` to see it.
