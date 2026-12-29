---
name: paper-reel
description: Use when asked to make a new vertical paper-cutout explainer video (research, script, voices, Blender render, captions, quality check).
---

# Paper-cutout reel

Output: one 1080x1920, 30 fps MP4 plus cover, SRT and a quality review. Run everything in the project folder that has `render.sh` and `films.json`.
Never publish or post anything.

## 1. Research
Check every claim against a primary source. Note what each source does not prove; label unconfirmed things on screen.

## 2. Script
Add a new numbered entry to `films.json`: `lines`, `panels`, `cover`, `title`, `keywords`. Open with a question or surprise, pay it off late, end with a question or loop.
Spoken lines only: acting directions never go into the script, captions or voice input.

## 3. Visual brief: ask before drawing
Ask the user about THIS topic, with a recommended option first. Up to two rounds of four:
- What is the one moment the viewer must remember, and which picture shows it?
- What real object or metaphor carries the idea?
- What goes wrong, and what exact command or output must be readable?
- What changes between before and after? What do the hook frame and cover show?
- Cast, every time: how many characters (none, one, two), male or female, who narrates. Drawn so far: Meera (female), Parag (male).
Then show a shot list (one line per turn) and build from it.

## Series
- Part 2 onwards opens with a short recap of the previous part.
- A part with a follow-up hints at it in the first half and ends on a cliffhanger without the answer.
- If the user's own narration lacks these, show the lines you would add and ask first.

## 4. Voices
Use whatever text-to-speech or recording the user has. Save it as `shared/audio/vN.wav`. For non-English or mixed-language speech add `timing_lines` (same word count, native script).

## 5. Scenes
Use `shared/blender/scene.py` (driven by `panels`), or write `shared/blender/vN.py` with props from `kit.py`.
- Animation is 15 fps. Keep characters inside x = -2.45..2.45 and fully visible; never shrink them to fit.
- Leave one clear band for captions; `shared/capy.py` picks the emptiest height per turn.
- Draw original characters and art only. No copyrighted music.

## 6. Render and check
`./render.sh N [cover-frame]`. Then extract frames across the whole film and look for overlaps, cropped characters, hidden text and missing glyphs.
Write `out/N/quality-review.md` and say what was not checked (you cannot hear the audio: ask the user to listen).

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
