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
| `encode.sh` | clips to website sizes (1080p, 720p) and posters in `public/plant-tour/` |
| `tour/` | the video tour: `engine.js` player (shared with the homepage), `tour.js` stand-alone page, `check-site.js` and `check-home.js` click-through tests, `meta.js` label positions, `check.js` click-through test, `pack.py` single-file demo |

Rebuild: `npm install`, then `PY=/path/to/python ./rebuild.sh`
(Python needs `bpy`, `numpy`, `scipy` and `pillow`). It takes about four minutes on four CPU cores.

## Video tour

`public/plant-tour/` is the version for the website: only video clips and 7 KB of plain JavaScript, no live 3D.
Each stage has `<id>-in`, `<id>-loop` and `<id>-out`. Going from one stage to another plays out, then in.
Rebuild after a change to the model, a camera view or a time: `./clips.sh` (about 90 minutes, start it three times at once),
`node tour/meta.js`, `./encode.sh`, `npm run tour`.

The homepage hero is `versions/home-v4-3/source/components/PlantTourHero.tsx` (markup), `PlantTourHero.module.css` (plain CSS) and
`tour/engine.js` (plain JavaScript). It reads its copy from `stages.js` and its videos from `/plant-tour/`.
Test it with `npx next build && npx next start -p 3100`, then `node tour/check-home.js desktop|tour|phone|small|land|tablet|laptop|still`.
