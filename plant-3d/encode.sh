#!/bin/bash
# ./encode.sh [name ...]   or   ./encode.sh tour   website sizes from the masters in build/clips: 1080p and 720p mp4 for ../public/plant-tour, posters from the first loop frame
cd "$(dirname "$0")"; O=${OUT:-../public/plant-tour}; mkdir -p $O/video/1080 $O/video/720 $O/poster; [ $# = 0 ] && set -- $(ls build/clips/*.mp4 | grep -v 'part\|tour-' | xargs -n1 basename -s .mp4)
[ "$1" = tour ] && set --
enc() { ffmpeg -y -loglevel error -i "$1" -an -vf "scale=$3:-2:flags=lanczos" -c:v libx264 -profile:v high -preset slow -crf "$4" -g 360 -keyint_min 30 -pix_fmt yuv420p -movflags +faststart "$2"; }; export -f enc
for n in "$@"; do q=26; case $n in *-loop) q=24;; esac; echo "build/clips/$n.mp4 $O/video/1080/$n.mp4 1920 $q"; echo "build/clips/$n.mp4 $O/video/720/$n.mp4 1280 $q"; done | xargs -r -P ${JOBS:-3} -L 1 bash -c 'enc "$@"' _
for n in "$@"; do case $n in *-loop) ffmpeg -y -loglevel error -i build/clips/$n.mp4 -frames:v 1 -vf scale=1600:-2:flags=lanczos -c:v libwebp -quality 78 $O/poster/${n%-loop}.webp; ffmpeg -y -loglevel error -i $O/poster/${n%-loop}.webp -vf scale=800:-2:flags=lanczos -c:v libwebp -quality 78 $O/poster/${n%-loop}-800.webp;; esac; done
# the full tour: join the six parts, with a key frame every 2 seconds so the browser can seek
if [ -f build/clips/tour-6.mp4 ] && [ -z "$NOTOUR" ]; then for i in 1 2 3 4 5 6; do echo "file 'clips/tour-$i.mp4'"; done > build/tour.txt
  for v in "1080 1920 27" "720 1280 27"; do set -- $v; ffmpeg -y -loglevel error -f concat -safe 0 -i build/tour.txt -an -vf "scale=$2:-2:flags=lanczos" -c:v libx264 -profile:v high -preset slow -crf $3 -g 60 -pix_fmt yuv420p -movflags +faststart $O/video/$1/tour.mp4 & done; wait; fi
echo ENCODE-OK
