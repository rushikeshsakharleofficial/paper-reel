# paper-reel

A Claude Code skill and small engine for vertical paper-cutout explainer videos (1080x1920): original characters
and props rendered in Blender, word-timed captions in Remotion, synthesised sound effects and music.

## Needs
Blender 4.5, an NVIDIA GPU (CUDA), ffmpeg, Node, Python 3.

## Setup
```
curl -fsSL https://raw.githubusercontent.com/rushikeshsakharleofficial/paper-reel/main/paper-install.sh | bash
```
This clones the repo into `./paper-reel` and sets it up. To read the script first, clone and run it yourself:
```
git clone https://github.com/rushikeshsakharleofficial/paper-reel && cd paper-reel
./paper-install.sh
```
The script checks for the tools above, installs the Python and Node packages in the folder and adds the Claude Code skill.
Optional: put `inter800.ttf` in `shared/fonts/` for the intended look (Blender's built-in font is used otherwise).

## Make the example
1. Record or generate the lines of film 1 in `films.json` with any voice tool and save them as `shared/audio/v1.wav`
   (16-bit mono WAV). No audio ships with this repo.
2. `./render.sh 1` (set `BLENDER=/path/to/blender` if it is not on PATH).

## Use as a skill
`paper-install.sh` adds the skill. Run `/paper-reel <topic>` from this folder.

## Licence
MIT. Fonts, Blender, Remotion and Whisper models have their own licences; check Remotion's licence for company use.
