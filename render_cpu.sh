#!/bin/sh
# usage: ./render_cpu.sh <film> [cover-frame]   no GPU: slow (about 80 min), one at a time, continues where it stopped
# needs shared/audio/v<film>.mix.wav (run transcribe, align, voices, sound first). FRESH=1 renders every frame again.
set -e
N=${1:?usage: ./render_cpu.sh <film> [cover-frame]}
COVER=${2:-0045}
cd "$(dirname "$0")"
export DEVICE=CPU RES=${RES:-83} SAMPLES=${SAMPLES:-5}
PY=.venv/bin/python B=${BLENDER:-/tmp/bl/blender-4.5.18-linux-x64/blender} P=build/public$N O=out/$N F=build/v$N/frames
CH=$(ls -d /opt/pw-browsers/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell | tail -1)
mkdir -p $O $P/frames $P/audio $P/covers $F
[ -z "$FRESH" ] || rm -f $F/*.png
DONE=$(ls $F | wc -l)
FROM=$((DONE > 0 ? DONE - 1 : 0)) # the last frame may be half written
"$B" -b --factory-startup --python-exit-code 1 -P "$PWD/shared/blender/v$N.py" -- --range $FROM-99999 > build/render_v$N.log 2>&1
$PY shared/capy.py $N
$PY shared/gen_data.py
ln -sfn "$PWD/$F" $P/frames/v$N
cp shared/audio/v$N.mix.wav $P/audio/
cp $F/f$COVER.png $P/covers/v$N.png
npx remotion render --browser-executable="$CH" shared/remotion/index.tsx reel$N build/v$N/raw.mp4 --public-dir=$P --crf=18 --log=error
ffmpeg -y -v error -i build/v$N/raw.mp4 -c:v copy -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 -c:a aac -b:a 192k -movflags +faststart $O/reel.mp4
npx remotion still --browser-executable="$CH" shared/remotion/index.tsx cover$N $O/cover.jpg --public-dir=$P --image-format=jpeg --jpeg-quality=92 --log=error
npx esbuild shared/srt.ts --bundle --platform=node --outfile=build/srt$N.cjs --loader:.css=empty --log-level=error
node build/srt$N.cjs $N $O/reel.srt
echo "OK: $O/reel.mp4, cover.jpg, reel.srt"
