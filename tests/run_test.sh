#!/bin/bash
# Makes sample clips, a logo, an intro, an outro and sounds, then runs all seven jobs. Writes only in tests/out.
set -e -o pipefail
for d in /usr/local/opt/ffmpeg-full/bin /opt/homebrew/opt/ffmpeg-full/bin; do if [ -d "$d" ]; then PATH="$d:$PATH"; fi; done
PY=${PYTHON:-python3}
KIT="$(cd "$(dirname "$0")/.." && pwd)"; cd "$KIT"; T="tests/out/$(date +%Y%m%d_%H%M%S)"; S="$T/clips"; A="$T/audio"; mkdir -p "$S" "$A"
FF(){ ffmpeg -nostdin -v error -y "$@"; }
clip(){ FF -f lavfi -i "testsrc2=size=1920x1080:rate=30:duration=$2" -f lavfi -i "sine=frequency=$3:duration=$2" -vf "hue=h=$4" -c:v libx264 -preset ultrafast -pix_fmt yuv420p -c:a aac -shortest "$1"; }
clip "$S/GYM_1.mp4" 20 220 0; clip "$S/GYM_2.mp4" 15 260 90; clip "$S/GYM_3.mp4" 30 300 200; clip "$T/intro.mp4" 3 500 40; clip "$T/outro.mp4" 4 600 140
FF -f lavfi -i "color=c=orange:size=600x600" -frames:v 1 "$T/logo.jpg"
FF -f lavfi -i "aevalsrc='0.2*sin(2*PI*110*t)+0.15*sin(2*PI*165*t)+0.1*sin(2*PI*220*t)*(0.6+0.4*sin(4*PI*t))':d=70:s=48000" "$A/test_music.wav"
FF -f lavfi -i "aevalsrc='0.6*sin(2*PI*80*t)*exp(-12*t)':d=0.5:s=48000" "$A/test_hit.wav"
export KIT_AUDIO="$KIT/$A" KIT_LOGO="$KIT/$T/logo.jpg" KIT_INTRO="$KIT/$T/intro.mp4" KIT_OUTRO="$KIT/$T/outro.mp4"
W="$T/work"; F="$T/final"; M(){ "$PY" -B engine/mmv.py "$@"; }
M init "$S" --work "$W" --final "$F" --kind gym --day 1 --master GYM_1.mp4 >/dev/null; cp tests/fixtures/gym/*.json "$W/"
for n in 1 2 3 4 5 6 7; do
  if [[ $n == 1 ]]; then M job1 "$W" --no-transcribe | grep Checks; else M "job$n" "$W" | grep -E "Checks|PACING"; fi
  M approve "$W" "$n" --note test >/dev/null
done
M organize "$F" | tail -1; M manifest "$F/READY_TO_UPLOAD"
