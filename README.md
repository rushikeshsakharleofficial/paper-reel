# paper-reel

Turn a short script and its narration into a vertical paper-cutout explainer video (1080x1920) with word-timed
captions. It is a small engine plus a [Claude Code skill](skills/paper-reel/SKILL.md) that writes and checks the videos with you.

- Two original characters, Meera and Parag (plus a guard), with elbows, wrists, five jointed fingers, letter-based lip movement and 14 expressions
- Scenes rendered in Blender on your GPU; captions and cover made with Remotion
- Captions move to the emptiest part of the frame
- Sound effects and music are generated in code

You bring the voice: no text-to-speech is included and no audio ships with the repo.

## Quick start

Developed on Linux. Install these first:

- Git, Python 3 (with `venv`), Node.js with npm
- [Blender 4.5](https://www.blender.org/download/) and ffmpeg
- An NVIDIA GPU with a CUDA driver

Then:

```sh
curl -fsSL https://raw.githubusercontent.com/rushikeshsakharleofficial/paper-reel/main/paper-install.sh | bash
cd paper-reel
```

The script clones the repo into `./paper-reel`, installs the Python and Node packages there and adds the skill to
`~/.claude/skills/` if you do not already have one. To read it before running it:

```sh
git clone https://github.com/rushikeshsakharleofficial/paper-reel
cd paper-reel
less paper-install.sh
./paper-install.sh
```

Record or generate the lines of film 1 in [`films.json`](films.json), save them as `shared/audio/v1.wav`
(16-bit mono WAV) and run:

```sh
./render.sh 1
```

The result is `out/1/reel.mp4`, `out/1/cover.jpg` and `out/1/reel.srt`. The first run also downloads a Whisper model
for caption timing.

| Option | Default | Use |
|---|---|---|
| `./render.sh 1 0090` | frame `0030` | Choose the cover frame (frames run at 15 per second) |
| `BLENDER=/path/to/blender` | `blender` | Blender is not on your PATH |
| `RES=50` | `100` | Faster, softer draft (percent of full size) |
| `SAMPLES=24` | `8` | Cleaner render, slower |

## Write your own film

Add a numbered entry to `films.json`, then record `shared/audio/v<number>.wav`.

| Key | Meaning |
|---|---|
| `title` | Small tag on the cover |
| `cover` | Big cover lines; the last one is highlighted |
| `lines` | `[speaker, text]` pairs, in the order spoken. `Meera` and `Parag` appear on screen; other names are voice only |
| `panels` | `[first line index, kind, heading, rows]`. Kind is `error`, `term`, `points` or `ask`. In `term`, rows starting with `$ ` are typed out |
| `keywords` | Words to underline in captions |
| `timing_lines` | Optional, for non-English or mixed speech: the same lines, same word count, in the native script |

Without `timing_lines`, timing uses an English-only model. With it, the language is set to Hindi in
[`shared/transcribe.py`](shared/transcribe.py); change it there for other languages.

For scenes beyond these panels, add `shared/blender/v<number>.py` using the props in
[`shared/blender/kit.py`](shared/blender/kit.py).

## Use the Claude Code skill

In Claude Code, from the `paper-reel` folder:

```
/paper-reel <topic>
```

It checks the facts, writes the script, asks you about the visuals and cast, renders and reviews frames.
It does not publish anything.

## Licence

[MIT](LICENSE). Blender, Remotion, the fonts and the Whisper models have their own licences; check
[Remotion's licence](https://www.remotion.dev/license) before company use. For the intended lettering in Blender,
put `inter800.ttf` in `shared/fonts/` (its built-in font is used otherwise).
