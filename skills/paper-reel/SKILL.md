---
name: paper-reel
description: Use when asked to make a new vertical paper-cutout explainer video (research, script, voices, Blender render, captions, quality check).
---

# Paper-cutout reel

Output: one 1080x1920, 30 fps MP4 plus cover, SRT and a quality review. Run everything in the project folder that has `render.sh` and `films.json`.
Never publish or post anything unless the user clearly approves that exact reel.

## 0. Pick the topic from the account's own data
- Pull the last ~100 reels (Instagram shows a login wall to browsers: use Apify or the Graph API). Compare each reel with the account's median, not with raw plays.
- Look at the winners' first line, topic, length and hour, and read their comments: a question asked there is the next reel.
- Best shapes so far: "locked out / broken server, full rescue" (74k), "N commands worth saving" (26k), "real upgrade, start to finish" (14k), "I patched 978 servers" (5k). Account median: 464.
- Never repeat a topic: check `covered.md` first and add each new pick to it. The daily batch of 3 follows `daily-run.md`.
- Say what is measured and what is a guess. Watch time and saves were not readable.
- Planning several days: one reel a day, each answering the question the last one raised. Table the date, hook, caption, pinned comment and story poll.

## 1. Research
Check every claim against a primary source. Note what each source does not prove; label unconfirmed things on screen.

## 2. Script
Add a new numbered entry to `films.json`: `lines`, `panels` (template scene only), `cover`, `title`, `keywords`.
What worked on this account (100 reels, Dec 2026; reasons are inferred, retention was not visible):
- First line = who is stuck + what is at stake + a scared question ("Root password bhool gayi. Reinstall karna padega?"). The error is on screen in frame 1.
- One complete fix worth saving, not one tip. Aim for 38-56 s.
- One "ruko!" twist in the middle: the mistake everyone makes, stopped just in time.
- End on a question people argue about, with a short answer (YES / NO).
- Skip daily tool series and routine CVE news: 2 of 34 passed 1,000 plays, against 32 of 66 for everything else.
- Make it a scene, not two people talking: someone is doing a job, it breaks, a coworker walks over, they fix it on screen.
- Language: Hinglish by default. `lines` in Roman script (these are the captions on screen), `timing_lines` in Devanagari with the same word count. Commands stay in English.
Spoken lines only: acting directions never go into the script, captions or voice input.

## 3. Visual brief: ask before drawing
Ask the user about THIS topic, with a recommended option first. Up to two rounds of four:
- What is the one moment the viewer must remember, and which picture shows it?
- What real object or metaphor carries the idea?
- What goes wrong, and what exact command or output must be readable?
- What changes between before and after? What do the hook frame and cover show?
- Cast, every time: how many characters (none, one, two), male or female, who narrates. Drawn so far: Meera (female), Parag (male), Guard (male, silent extra).
Then show a shot list (one line per turn) and build from it. If the user already said to go ahead, choose yourself and skip the questions.

## Series
- Part 2 onwards opens with a short recap of the previous part.
- A part with a follow-up hints at it in the first half and ends on a cliffhanger without the answer.
- If the user's own narration lacks these, show the lines you would add and ask first.

## 4. Voices
Use whatever text-to-speech or recording the user has. Save it as `shared/audio/vN.wav`. Put the emotion of each line in the voice direction (panicking, teasing, urgent), never in the text. For non-English or mixed-language speech add `timing_lines` (same word count, native script).
Two-speaker text-to-speech can give a line to the wrong voice, mostly when one speaker has several lines in a row. Run `shared/voices.py N` after `align.py` (`render.sh` does it and warns; an excited line can be a false alarm, so listen to it). Re-record a wrong line with a single-voice call, put it in the same time slot, then re-render only those frames.

## 5. Scenes
Default: write `shared/blender/vN.py` on the people rig (`people.py` + `stage.py`). Copy `v10.py` (day office plus a second set) or `v9.py` (server room, walk-in, held prop). Only simple panel films use `scene.py`.

People (`Person`): elbows, wrists, five two-joint fingers with nails, knees, and a face that morphs (lids, brows, lips, teeth, tongue, blush, sweat). Mouth shapes follow the letters of each spoken word. You only write key lists of `(second, name)`:
- `face_keys`: names in `FACES` (calm, happy, laugh, relief, worried, panic, shock, angry, annoyed, think, doubt, smug, stern, sad).
- `arm_keys = (screen-left arm, screen-right arm)`: names in `ARMS` (type, chin, cheek, head, facepalm, stop, one, out, shrug, fist, hip, thumb, hold, sip, ...). New pose = one line: elbow, wrist, hand angle, finger shape, palm.
- `look_keys` (pupils, x and z from -1 to 1) and `turn_keys` (head, -1 to 1).
- See every face and pose: `blender -b --factory-startup -P shared/blender/people.py -- sheet`, then open `build/people_sheet.png`. The same command also checks that arms reach every pose.

Acting rules:
- Change face or pose at least every 2-3 s, and on the word that causes it (`story.at("word", turn)`), not on a fixed clock.
- The listener reacts too: eyes on the speaker or the screen, brows, one hand. Nobody stands frozen.
- Eyes move first, then the head, then the hands. Use different poses left and right, except for panic, stop and joy.
- Cut or push in (zoom 1.3-1.45) on the strongest emotion, then return to the wide shot (zoom 1.0) for commands.
- One cutaway metaphor per film when it makes the idea physical (SELinux label = ID card at the guard's gate).
- Move like people: walk in and stop, lean in, blink, breathe, shift weight. No sliding, no pops between poses.
- Held props: parent to `person.arms[i]["wr"]`; cups must be counter-rotated to stay level.

House colours (keep them in every film): `wall()` and `desk()` defaults from `stage.py`, navy screens, mint for Meera, amber for Parag, red only for errors and "ruko".
Layout at zoom 1: screen z 2..6.8, faces near z 0, desk edge z -3.7, captions below (`"caption_y": 1440`). People at x = -2.05 and 2.15, scale 1.28. Terminal lines: 28 characters at most.
- Meera: long ginger waves, freckles, blue eyes, round glasses, pink flower, mint cardigan. Same look in every film; it lives in `LOOKS` in `people.py`.
- Cute = big eyes with two highlights, round cheeks, blush, small nose and mouth, slim shoulders, soft loose hair.
- If the user names a real person as the look, take only general traits (hair colour, freckles, mood), say so, and keep the character original: no real person's face or name.
- Animation is 15 fps. Keep faces and hands inside the frame; never shrink people to fit.
- Without `caption_y`, `shared/capy.py` picks the emptiest height per turn.
- Text: Blender's own font for stickers, DejaVu Sans Mono for terminals. Do not use curve offset or Inter for bold text: holes in R, B and K break.
- Draw original characters and art only. No copyrighted music.

## 6. Render and check
First look at stills: `RES=40 SAMPLES=3 blender -b --factory-startup -P shared/blender/vN.py -- --at 0.3,5,12`. At least one still per shot, always including frame 1.
Show the user a still of the characters, and a silent 3 s sample if the motion is new, before the full render: a look change later restarts an hour of work.
Then `./render.sh N [cover-frame]`. Re-render part of a film with `-- --range 300-420`.
No GPU: `./render_cpu.sh N [cover-frame]` (`DEVICE=CPU RES=83 SAMPLES=5`, continues where it stopped), one process only (two at once are slower): about 5 s a frame on 4 cores, so an hour for a 50 s reel. Start one job per film: background jobs are stopped after 2 hours. Finished frames stay, so resume with `--range`.
Then extract frames across the whole film and look for overlaps, cropped characters, hidden text and missing glyphs.
Write `out/N/quality-review.md` and say what was not checked (you cannot hear the audio: ask the user to listen).

## 7. Caption and handover
- Caption in Hinglish: line 1 = the problem in searchable words, under 125 characters, not a copy of the spoken hook. Then the numbered fix with exact commands, one warning, one question (YES / NO), at most 5 hashtags. No links.
- Every command in the caption must match the screen and the source. State version limits.
- Send reel, cover, caption, pinned comment and story idea together. Suggest about 10 AM IST: 14 of 24 reels posted 8 AM-12 noon passed 1,000 plays.
- After 48 hours compare plays, shares, saves and watch time with the median, and update the numbers in this file.

## Feed images and stories (still)
`shared/feed/` makes a 1080x1350 carousel and 1080x1920 stories as PNG with the same characters and colours. See `daily-run.md`, step 6, also for the hook rules (step 3).

## Carousel (animated multi-page feed post)
Use when asked for a feed post, slides or pages instead of a reel.
- Work in `<day>/carousels/<topic>/` (see Folders), never inside a film's `out/`. Import `kit.py` from the project's `shared/blender/`.
- At most 10 slides (cover included), all 1080x1350: Instagram crops every slide to the first one's shape. One MP4 per slide, 5-8 s, 15 fps animation encoded at 30.
- Ask first: lineup, voice or music only, cast, and whether to show before publishing.
- The first frame of each slide is its thumbnail: text and art must already be visible there.
- Audio is inside each MP4 (original bed and effects, optional narration in one TTS call, cut at the quietest gap between slides). Instagram's music library cannot be added through the API.
- Logos: official SVGs (for example `https://cdn.simpleicons.org/<name>`), only to identify the product. Never redraw them.
- Blender SVG import: after `data.transform(scale)`, set every point's `radius = 1` before `extrude`, or the logo stretches into cones toward the camera.
- Render one still per slide and look at them before rendering all frames. Keep sources and `caption.txt` with the post.

## Folders: one per day, then by category
New work goes in `<YYYY-MM-DD>/<category>/<name>/` beside the project folder (categories: `reels`, `carousels`; add others as needed). Reels still render in the project's `out/N/`; copy the finished files to `<day>/reels/<N-topic>/`. Do not move older folders: publishing and schedule records point at them.
