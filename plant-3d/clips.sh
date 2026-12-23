#!/bin/bash
# ./clips.sh a|b   renders half of the tour clips into build/clips. Run both halves together. Finished clips are skipped, so it can be restarted.
cd "$(dirname "$0")"; ids=(overview crusher stacker-reclaimer raw-grinding kiln cement-mill packing power); list=()
for i in $([ "$1" = a ] && echo 0 1 2 3 || echo 4 5 6 7); do n=$(((i + 1) % 8)); list+=("{\"name\":\"loop-${ids[$i]}\",\"loop\":$i}" "{\"name\":\"fly-${ids[$i]}-to-${ids[$n]}\",\"from\":$i,\"to\":$n,\"dur\":5}"); done
exec node video.js build/clips "${list[@]}"
