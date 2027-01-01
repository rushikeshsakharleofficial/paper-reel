#!/bin/sh
# usage: ./render.sh <film> [cover-frame]   needs shared/audio/v<film>.wav; renders on your NVIDIA GPU
set -e
N=${1:?usage: ./render.sh <film> [cover-frame]}
COVER=${2:-0030}
cd "$(dirname "$0")"
PY=.venv/bin/python B=${BLENDER:-blender} P=build/public$N O=out/$N
SCENE=shared/blender/v$N.py  # a film's own scene file wins over the template
[ -f $SCENE ] || SCENE=shared/blender/scene.py
$PY shared/transcribe.py $N
$PY shared/align.py $N
$PY shared/voices.py $N || echo "listen to these lines before you wait for the render"
$PY shared/sound.py $N
mkdir -p build $O $P/frames $P/audio $P/covers
rm -rf build/v$N/frames
REEL=$N RES=${RES:-100} SAMPLES=${SAMPLES:-8} "$B" -b --factory-startup --python-exit-code 1 -P "$PWD/$SCENE" -- > build/render_v$N.log 2>&1
$PY shared/capy.py $N
$PY shared/gen_data.py
ln -sfn "$PWD/build/v$N/frames" $P/frames/v$N
cp shared/audio/v$N.mix.wav $P/audio/
cp build/v$N/frames/f$COVER.png $P/covers/v$N.png
npx remotion render shared/remotion/index.tsx reel$N build/v$N/raw.mp4 --public-dir=$P --crf=18 --log=error
ffmpeg -y -v error -i build/v$N/raw.mp4 -c:v copy -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 -c:a aac -b:a 192k -movflags +faststart $O/reel.mp4
npx remotion still shared/remotion/index.tsx cover$N $O/cover.jpg --public-dir=$P --image-format=jpeg --jpeg-quality=92 --log=error
npx esbuild shared/srt.ts --bundle --platform=node --outfile=build/srt$N.cjs --loader:.css=empty --log-level=error
node build/srt$N.cjs $N $O/reel.srt
echo "OK: $O/reel.mp4, cover.jpg, reel.srt"
