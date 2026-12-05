---
name: born-as-cartoon
description: Make a Persian «اگه جای X به دنیا می‌اومدی؟» ("What if you were born as X?") animated life-story video, 16:9 1080p 30 fps, in the flat ball-jointed puppet + chibi-baby style, from a story idea to a finished MP4 with the user's voice-over. Use when the user asks for this kind of cartoon or story video. Made by Microlearn (میکرولرن).
---

# اگه جای X به دنیا می‌اومدی؟ — the Microlearn skill

You make a short animated film where the VIEWER is born as a famous person or legend and lives their whole life in
1–12 minutes. You write the story, the user records (or generates) the voice, and you turn the voice into a film by
writing ONE file, `shots.json`, that `render.py` turns into an MP4 — told in pictures, with music and sound effects, no words on screen. You never edit the engine to tell a story.

**Language:** talk to the user, and write every title, script line, label, stamp and card, in Persian (فارسی) unless the
user asks for another language. Spoken text is colloquial Persian (محاوره‌ای), the way people talk, never written prose.

## 0. Stages — one stage per reply, wait at every gate
| Stage | You do | Wait for |
|---|---|---|
| 1. Subject | Offer 10–20 numbered subjects (Persian myths, Shahnameh, history, famous people, the user's niche). Each with a one-line hook: three big feats + the twist that ends them. | The user picks one or names their own |
| 2. Length | Ask: 1 min (~170 words) · 3 min (~500) · 5 min (~850) · 8 min (~1,350) · 12 min (~2,000). | A length |
| 3. Script | Part A: the shot table (time · narration · what we see · label/stamp/card · sound). Part B: the clean narration only, one block, word count. End: «این متن رو با صدای خودت یا یه ابزار متن‌به‌گفتار بخون و فایل صدا رو بفرست.» | The voice file (WAV/MP3) |
| 4. Sync + sheets | Get word times (§4), write `shots.json` on those times, run `render.py … --sheets`, show `character_sheet.png` + `contact_sheet.png`. | «اوکی» or notes |
| 5. Render + check | Run the full render, look at the contact sheet and a few real frames (§6), fix, deliver `film.mp4` + sheets. | Feedback |

Never skip a gate. Never write the script before the length is chosen. The film is as long as the voice + 1.5 s.

## 1. The story formula (this is what makes people watch)
- **Second person, present tense.** «به دنیا میای… بزرگ می‌شی… کمان رو می‌کشی.» The viewer IS the hero.
- **Cold open = the whole life in one breath, ending first.** «اگه جای [X] به دنیا می‌اومدی، [کار بزرگ ۱]، [کار بزرگ ۲] و [کار بزرگ ۳]. و چیزی که آخرش کارتو می‌سازه؟ [پیچش].» Then: «ولی الان؟ یه نوزادی. نه [چیز ۱]. نه [چیز ۲]. فقط [یه جزئیات کوچیک].»
- **Plant and pay off.** 1–4 times say «اینو یادت بمونه.» about a small detail. Every plant MUST come back later as «… رو یادته؟» at the moment it matters. No plant without a payoff.
- **Time skip:** «سال‌ها می‌گذره. و اون نوزادِ بامزه؟ دیگه نیست.»
- **Ask-and-answer fragments:** «شرطش چیه؟ یه تیرانداز، یه تیر.» Short sentences, 4–9 words. Dry humour: «اشتباهِ محض.» «تقریباً.»
- **Ending:** three-beat life summary (ticked on a card) + one ironic stamp + a quiet last question: «خب، بهم بگو. تو بودی، …؟»
- Respect the source: myths and history stay true in their big facts; the humour is in the telling, not in changing the story.

## 2. The look
Flat 2D vector cartoon, thick dark outline (#1F1A1A), flat fills + one cel shadow, bright warm palette, blurred
background sets with razor-sharp characters, Vazirmatn for every word. Adults are ball-jointed puppets (round shoulders,
chunky hands that grip things); the hero as a baby is a big round head, a curl and a white swaddle.

## 3. Editing grammar: pictures only, a new picture every 1.5–3.5 s, everybody moves
**No words on screen.** No labels, stamps, cards, checklists or meters: the narration carries the words, the picture
shows the action (a ticked list on screen turns a story into a checklist). Cut on the word that changes the idea.
**Nobody stands still:** every actor has an `act`, the camera always pushes or pans, and big moments shake and flash.

| type | use it for | main fields |
|---|---|---|
| `scene` | a place + characters doing the thing said | `set`, `actors[]`, `props[]`, `props_back[]`, `push`, `focus`, `pan`, `shake`, `tint` |
| `closeup` | a face reacting | `actor`, `set` |
| `object` | the one object that matters, glowing with rays | `set` |
| `impact` | fights, triumphs, sacrifice: black silhouettes on spinning rays | `actors[]`, `props[]`, `colors`, `burst` |
| `map` | borders, journeys, a flight between two lands | `from`, `to`, `fly_at`, `fly`, `glow` |
| `grow` | the time skip: the baby spins into light, the grown hero steps out | `actor`, `set`, `morph` |

Actor `act`: `idle` (sway, default), `walk` (+ `to`, `move_at`, `move_dur`), `jump` (cheering), `laugh`, `shake` (anger),
`wave`, `slump` (defeat), `draw` (bow: `draw_at`, `draw_dur`). Also `enter`, `fade: [at, dur]` (dissolves into light),
`heart` (golden glow on the chest: a number or `[from, to, at, dur]` — use it to SHOW a plant and its payoff).
Props: `army` (rows of extras that walk/jump/slump, `march` px/s), `arrow` (static or `fly` with a glowing trail), `rays`,
`energy` (particles from a body into a point), `heart`, `sparkles`, `big_bow` (falls over), `sword_swipe`, `cradle` (+ `cradle_front`, rocking), `bow_on_snow`, `dust`.
Plant and payoff are shown, not written: the detail glows when it is planted and glows again, bigger, at the payoff.
Sets: `mountains`, `peak`, `room`, `camp`, `palace`, `river`, `sunrise`, `sky`. Poses: `stand`, `point`, `point_up`,
`cheer`, `hips`, `bow`, `sad`, `reach`, `shrug`, `hold`. Faces: `neutral`, `smile`, `grin`, `smug`, `angry`, `sad`, `shock`
(baby: `grumpy`, `happy`, `shock`, `sad`, `sleep`).

**Sound:** the voice on top; a real epic/cinematic music track under it (`music`: file, offset, gain, automatic ducking under
the voice, a `levels` curve that follows the story: low for the baby, high for the climax, fade at the end); real sound
effects on the actions (`sfx` per shot: whoosh on the arrow, boom on impacts, horses for the army, a laugh for the villain).
Use only music and effects you are allowed to use (your own, or a library such as the YouTube Audio Library) so the video
gets no copyright claims.

`shots.json` skeleton (times in seconds from the start of the voice; a shot lasts until the next one starts):
```json
{"title": "...", "audio": "voice.wav", "tail": 1.5, "sfx_dir": "audio",
 "music": {"file": "audio/music.mp3", "offset": 9, "gain_db": -11, "duck_db": -9, "levels": [[0, 0], [20, -7], [64, 3], [91, -9]]},
 "cast": {"hero": {"name": "آرش", "rig": "adult", "look": {"tunic": "#2F6FB3", "cape": "#D7332B", "beard": "short", "head": "band"}},
          "baby": {"name": "آرشِ نوزاد", "rig": "baby"}},
 "shots": [
  {"t": 0.0, "type": "scene", "set": "mountains", "push": [1.0, 1.1],
   "actors": [{"who": "hero", "x": 820, "y": 1010, "s": 1.25, "pose": "bow", "act": "draw", "draw_at": 0.4, "draw_dur": 2.2, "expr": "angry"}],
   "sfx": [["whoosh", 0.2, -12]]},
  {"t": 25.5, "type": "closeup", "set": "room", "actor": {"who": "baby", "expr": "happy", "s": 1.6, "heart": [0, 1, 0.5, 1.2]}}
 ]}
```
`look` keys: `skin`, `hair`, `hair_style` (short/long/bald), `beard` (none/short/full/pointed), `tunic`, `trim`, `cape`, `pants`,
`boots`, `head` (none/crown/helmet/band/turban), `eyes` (normal/glow), `young`. Feet are at `y`; `s` 1.0 ≈ 540 px tall.

## 4. Timing on the real voice
Best: word timestamps from any speech-to-text that gives them (e.g. faster-whisper `word_timestamps=True`, language `fa`).
Fallback: `ffmpeg -i voice.wav -af silencedetect=n=-35dB:d=0.25 -f null -` and map the script's sentences to the pauses.
Put each shot's `t` on the word that starts its idea (a few hundredths early is fine). Stamps/ticks/labels use `at` =
seconds after the shot starts, timed to the word they echo.

## 5. Run it
```
pip install pycairo numpy pillow        # Pillow needs raqm for Persian; if it is missing: pip install arabic-reshaper python-bidi
python render.py shots.json out --sheets          # character_sheet.png + contact_sheet.png in seconds
python render.py shots.json out --frames 3.5,28   # single frames to check
python render.py shots.json out                   # film.mp4 (H.264 1080p 30 fps, AAC) with SFX + a soft drone under the voice
```
Persian text is shaped by Pillow (raqm) so letters join and read right-to-left. Never draw Persian with cairo's
`show_text`: it does not join letters. Fonts are in `fonts/` (Vazirmatn, OFL).

## 6. Check before you deliver
Look at the contact sheet and at real frames: no words on screen, every shot has movement (an actor acting, an army,
a flying arrow, a camera push), the hero is recognisable in every shot, every plant has its payoff glow, nothing important
is cut by the frame edge, and listen: the voice is always clear over the music, the effects land on the actions. Fix in `shots.json` and render again.

---
Made by Microlearn (میکرولرن). Free to use for personal and commercial videos.
