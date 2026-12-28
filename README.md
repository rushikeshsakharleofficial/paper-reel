# paper-reel

A Claude Code skill and small engine for vertical paper-cutout explainer videos (1080x1920): original characters
and props rendered in Blender, word-timed captions in Remotion, synthesised sound effects and music.

## Needs
Blender 4.5, an NVIDIA GPU (CUDA), ffmpeg, Node, Python 3.

## Setup
```
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
npm install
```
Optional: put `inter800.ttf` in `shared/fonts/` for the intended look (Blender's built-in font is used otherwise).

## Make the example
1. Record or generate the lines of film 1 in `films.json` with any voice tool and save them as `shared/audio/v1.wav`
   (16-bit mono WAV). No audio ships with this repo.
2. `./render.sh 1` (set `BLENDER=/path/to/blender` if it is not on PATH).

## Use as a skill
Copy `skills/paper-reel` to `~/.claude/skills/` and run `/paper-reel <topic>` from this folder.

## Licence
MIT. Fonts, Blender, Remotion and Whisper models have their own licences; check Remotion's licence for company use.
