# Fecto plant in 3D

Source for the 3D plant test page. The finished page is plain static files in `public/plant-3d/`
(open `/plant-3d/index.html`), so it runs on ordinary PHP or WordPress hosting without Node.js.
The homepage does not use it yet.

The model is illustrative: it follows the AI-made hero aerial, not a survey of the real plant.
Figures in `stages.js` are sample data. Confirm each one with Fecto before launch.

| File | Purpose |
| --- | --- |
| `layout.py`, `terrain.py` | land, quarry, roads, plants |
| `kit.py`, `plant.py` | modelling helpers, and every building and vehicle |
| `textures.py` | surface textures, all generated |
| `bake.py`, `export.py` | light bake in Blender, then the GLB |
| `viewer.js`, `stages.js`, `index.html` | the page: camera, animation, stage copy |
| `shots.js`, `live.js`, `skyline.py` | checks: stage screenshots, page test on desktop and phone sizes, hill outline against the photo |
| `video.js`, `clips.sh`, `loopcheck.js` | website clips rendered frame by frame (per stage: zoom in, 12 s loop, zoom out; plus the full tour), check that they join without a jump |
| `pack.py` | single-file preview |

Rebuild: `npm install`, then `PY=/path/to/python ./rebuild.sh`
(Python needs `bpy`, `numpy`, `scipy` and `pillow`). It takes about four minutes on four CPU cores.
