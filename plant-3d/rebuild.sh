#!/bin/sh
# full rebuild: textures, light bake, land, export, page. PY = python with bpy, numpy, scipy, pillow
cd "$(dirname "$0")" && mkdir -p build && export OPENBLAS_NUM_THREADS=1
$PY textures.py && SPP=64 $PY bake.py small ground && SPP=32 $PY bake.py large && N=3072 $PY terrain.py && $PY export.py && npm run -s compress && npm run -s bundle && cp index.html ../public/plant-3d/ && echo REBUILD-OK
