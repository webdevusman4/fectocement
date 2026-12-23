"""Overlay the terrain ridges on the photo to tune the hills (dev helper)."""
import numpy as np, importlib, sys; from PIL import Image, ImageDraw; import layout as L
im = Image.open('/home/user/fectocement/public/images/plant/plant-4096.jpg').convert('RGB').resize((1600, 900)); a = np.asarray(im).astype(float) * .55; px = np.arange(0, 1600, 4); d = 330 * 1.018 ** np.arange(0, 155); f = L.F * 1600 / 1800; ang = (px - 800) / f; c, s = np.cos(L.PITCH), np.sin(L.PITCH)
X = ang[None] * d[:, None]; Y = np.repeat(d[:, None], len(px), 1); Z = L.height(X, Y) - 60; zc = Y * c - Z * s; yc = Y * s + Z * c; sy = 450 - f * yc / zc + 0; top = np.minimum.accumulate(sy, 0); vis = sy <= top + 1e-6
im = Image.fromarray(a.astype('u1')); dr = ImageDraw.Draw(im); col = lambda q: tuple(int(v) for v in np.array([[255, 80, 40], [255, 220, 60], [80, 255, 120], [80, 200, 255], [220, 120, 255]])[min(4, int(np.searchsorted([520, 760, 1100, 2000], q)))])
for i, x in enumerate(px):
    for k in range(len(d) - 1):
        if vis[k, i] and not vis[k + 1, i]: dr.rectangle([x, sy[k, i] - 1, x + 4, sy[k, i] + 1], fill=col(d[k]))
    dr.rectangle([x, top[-1, i] - 1, x + 4, top[-1, i] + 1], fill=(255, 255, 255))
im.save('build/sky.jpg', quality=85)
