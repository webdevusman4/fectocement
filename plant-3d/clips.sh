#!/bin/bash
# ./clips.sh   renders every website clip into build/clips: a loop per stage, zoom in and zoom out per stage, and the full tour in six parts.
# Start it two or three times at once: the copies share the list. The first clips are enough for a demo with the kiln and solar stages.
cd "$(dirname "$0")"; ids=(overview crusher stacker-reclaimer raw-grinding kiln cement-mill packing power); list=('{"name":"overview-loop","loop":0}')
for i in 4 7 1 2 3 5 6; do n=${ids[$i]}; list+=("{\"name\":\"$n-in\",\"in\":$i}" "{\"name\":\"$n-loop\",\"loop\":$i}" "{\"name\":\"$n-out\",\"out\":$i}"); done
for p in 0 1 2 3 4 5; do list+=("{\"name\":\"tour-$((p + 1))\",\"tour\":1,\"a\":$((p * 300)),\"b\":$((p * 300 + 300))}"); done
exec node video.js build/clips "${list[@]}"
