#!/bin/bash
# ./encode.sh [name ...]   website sizes from the masters in build/clips: 1080p and 720p mp4 for ../public/plant-tour, posters from the first loop frame
cd "$(dirname "$0")"; O=${OUT:-../public/plant-tour}; mkdir -p $O/video/1080 $O/video/720 $O/poster; [ $# = 0 ] && set -- $(ls build/clips/*.mp4 | grep -v 'part\|tour-' | xargs -n1 basename -s .mp4)
enc() { ffmpeg -y -loglevel error -i "$1" -an -vf "scale=$3:-2:flags=lanczos" -c:v libx264 -profile:v high -preset slow -crf "$4" -g 360 -keyint_min 30 -pix_fmt yuv420p -movflags +faststart "$2"; }; export -f enc
for n in "$@"; do echo "build/clips/$n.mp4 $O/video/1080/$n.mp4 1920 24"; echo "build/clips/$n.mp4 $O/video/720/$n.mp4 1280 25"; done | xargs -P 2 -L 1 bash -c 'enc "$@"' _
for n in "$@"; do case $n in *-loop) ffmpeg -y -loglevel error -i build/clips/$n.mp4 -frames:v 1 -vf scale=1600:-2:flags=lanczos -c:v libwebp -quality 78 $O/poster/${n%-loop}.webp;; esac; done
