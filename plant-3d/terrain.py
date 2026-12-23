"""Terrain height grid, albedo, normals, sun visibility, plants. Runs without Blender."""
import numpy as np, json, os, time
from PIL import Image
from layout import *
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'public', 'plant-3d'); os.makedirs(OUT, exist_ok=True); t0 = time.time()
def warp(n, A): return np.interp(np.linspace(0, len(A) - 1, n), np.arange(len(A)), A)
from multiprocessing import get_context
def par(fn, *a, k=16):
    rows = [np.array_split(q, k, axis=0) for q in a]; J.fn = fn
    with get_context('fork').Pool(4) as p: return np.concatenate(p.map(J, list(zip(*rows)), chunksize=1), axis=0)
def J(z): return J.fn(*z)
N = int(os.environ.get('N', 3072)); wx, wy = warp(N, GX), warp(N, GY); X, Y = np.meshgrid(wx, wy); H = par(height, X, Y); print('height', round(time.time() - t0, 1))
dx = np.gradient(H, axis=1) / np.gradient(wx)[None]; dy = np.gradient(H, axis=0) / np.gradient(wy)[:, None]; nrm = np.dstack([-dx, -dy, np.ones_like(H)]); nrm /= np.linalg.norm(nrm, axis=2, keepdims=True); slope = np.hypot(dx, dy)
# sun visibility by marching the height field
Hs = H[::4, ::4]; xs, ys = wx[::4], wy[::4]; XS, YS = np.meshgrid(xs, ys); vis = np.ones_like(Hs); hd = SUN[:2] / np.hypot(*SUN[:2]); tan = SUN[2] / np.hypot(*SUN[:2])
def samp(x, y):
    fx = np.clip(np.interp(x, xs, np.arange(len(xs))), 0, len(xs) - 1.001); fy = np.clip(np.interp(y, ys, np.arange(len(ys))), 0, len(ys) - 1.001); i, j = fx.astype(int), fy.astype(int); a, b = fx - i, fy - j
    return (Hs[j, i] * (1 - a) + Hs[j, i + 1] * a) * (1 - b) + (Hs[j + 1, i] * (1 - a) + Hs[j + 1, i + 1] * a) * b
for d in 4 * 1.17 ** np.arange(36): vis = np.minimum(vis, smooth(-.030, .012, (Hs + d * tan - samp(XS + hd[0] * d, YS + hd[1] * d)) / d))
print('vis', round(time.time() - t0, 1))
up = lambda a: np.asarray(Image.fromarray(a.astype('f4')).resize((N, N), Image.BICUBIC)); vis = up(vis)
# colours (linear)
n1, n2, n3 = (np.moveaxis(par(lambda x, y: np.stack([fbm(x, y, 130, 5), fbm(x, y, 18, 5), fbm(x, y, 3.2, 3)], -1), X, Y), -1, 0)); c = np.zeros((N, N, 3))
def put(col, w): global c; w = np.clip(w, 0, 1)[..., None]; c = c * (1 - w) + np.array(col) * w
put([.310, .185, .095], np.ones_like(H)); put([.400, .250, .135], smooth(-.1, .5, n1 + .5 * n2)); put([.205, .135, .075], smooth(.1, .6, -n1 + .7 * n2)); put([.125, .108, .052], smooth(-.05, .38, n2 + .25 * n1) * .70)
put([.31, .24, .18], smooth(.55, .95, slope + .25 * n2) * .8)
qd = np.hypot((X + 172) / 1.12, Y - 492); qr = smooth(150, 128, qd + 9 * n2) * (Y > 430) * smooth(84, 72, H + 5 * n2 + .30 * np.clip(X + 215, 0, 200)) * smooth(.0, .3, 1 - smooth(20, 60, np.abs(X + 185) - 95)); lay = par(lambda x, h, n: fbm(x * .3, h * 9 + 2 * n, 9, 3), X, H, n2)
put([.46, .385, .30], qr); put([.30, .245, .195], qr * smooth(-.1, .45, lay) * smooth(.3, .9, slope)); put([.55, .455, .345], qr * smooth(.1, .5, n2) * .6); put([.34, .285, .23], qr * smooth(.05, .4, -n2 + .5 * n3) * .7)
pile = np.zeros_like(H)
for cx, cy, h, b in PILES: pile = np.maximum(pile, smooth(h / .60 + 3, h / .66, np.hypot(X - cx, (Y - cy) * 1.08)))
put([.36, .315, .265], pile); put([.43, .38, .32], pile * smooth(0, .5, n3 + n2) * .6)
yd = par(lambda x, y: sd_poly(x, y, YARD), X, Y); put([.43, .36, .285], smooth(7, 0, yd + 2 * n2)); rd = par(lambda x, y: dist_line(x, y, RL), X, Y); put([.36, .275, .18], smooth(15, 9, rd + 2 * n2)); hdist = par(lambda x, y: dist_line(x, y, HL), X, Y); put([.37, .285, .20], smooth(6.5, 4, hdist + n2))
x0, x1, y0, y1 = SOLAR; put([.44, .335, .22], smooth(12, 0, np.maximum(np.maximum(x0 - X, X - x1), np.maximum(y0 - Y, Y - y1)) + 5 * n2) * .8)
st = 205 + 18 * np.sin(X / 60) - .24 * X; sd = np.abs(Y - st); bed = smooth(6, 2, sd + 1.5 * n2) * smooth(-70, -10, X) * (yd > 30); put([.27, .235, .19], bed); put([.13, .15, .14], smooth(2.2, .8, sd + .6 * n2) * bed)
c *= (1 + .16 * n3 + .12 * n2)[..., None]
# plants
rng = np.random.default_rng(5); P = []
def ok(x, y): return (sd_poly(x, y, YARD) > 6) & (dist_line(x, y, RL) > 11) & (dist_line(x, y, HL) > 7) & ~((x > x0 - 6) & (x < x1 + 6) & (y > y0 - 6) & (y < y1 + 6))
def scatter(n, bx, dens, smin, smax, kind):
    x = rng.uniform(bx[0], bx[1], n); y = rng.uniform(bx[2], bx[3], n); d = fbm(x, y, 42, 3); keep = ok(x, y) & (rng.random(n) < dens * (smooth(-.35, .45, d) + .12)); q = (np.hypot((x + 172) / 1.12, y - 492) < 142) & (y > 430); keep &= ~q
    for cx, cy, h, b in PILES: keep &= np.hypot(x - cx, y - cy) > h / .6 + 4
    x, y = x[keep], y[keep]; s = rng.uniform(smin, smax, len(x)) ** 1; P.extend(zip(x, y, s, [kind] * len(x)))
scatter(6200, (-190, 210, 66, 262), .72, .6, 1.9, 0); scatter(2600, (-170, 210, 60, 230), .9, .35, .8, 3); scatter(900, (-170, 210, 95, 262), .42, 2.4, 5.4, 1); scatter(2200, (60, 260, 250, 500), .7, 1.0, 2.8, 0); scatter(260, (90, 260, 240, 500), .4, 2.8, 4.6, 1)
scatter(13000, (-330, 330, 500, 900), .66, 1.3, 3.4, 0); scatter(1300, (-330, 330, 520, 900), .4, 2.8, 5.2, 1)
P = np.array(P); print('plants', len(P))
RL2 = catmull(ROAD, 60); seg = np.r_[0, np.cumsum(np.hypot(*np.diff(RL2, axis=0).T))]  # clipped hedge trees along the road
for off, st_, a, b in ((-11.5, 6.5, 150, 420), (11, 13, 250, 520)):
    for s in np.arange(a, b, st_):
        i = min(np.searchsorted(seg, s), len(RL2) - 2); t = RL2[i + 1] - RL2[i]; t /= np.hypot(*t); p = RL2[i] + np.array([t[1], -t[0]]) * off; P = np.vstack([P, [p[0], p[1], rng.uniform(1.5, 2.2), 2]])
# soft ground shadows below the plants + painted bushes on the far hills
fxi = lambda x: np.interp(x, wx, np.arange(N)); fyi = lambda y: np.interp(y, wy, np.arange(N)); sh = np.ones((N, N)); off = -hd / tan
def dab(arr, x, y, r, k, ax=1.0):
    a, b = int(fxi(x - r * 1.6)), int(fxi(x + r * 1.6)) + 2; e, f = int(fyi(y - r * 1.6)), int(fyi(y + r * 1.6)) + 2
    if b - a > 200 or a >= N or e >= N: return
    dxx, dyy = X[e:f, a:b] - x, Y[e:f, a:b] - y; u, v = dxx * hd[0] + dyy * hd[1], -dxx * hd[1] + dyy * hd[0]; arr[e:f, a:b] *= 1 - k * np.exp(-((u / (r * ax)) ** 2 + (v / r) ** 2) * 1.6)
for x, y, s, kd in P: hh = s * (.55 if kd else .4); dab(sh, x + off[0] * hh, y + off[1] * hh, s * .62, .72, 1.5); dab(sh, x, y, s * .5, .5)
n = 60000; fx_, fy_ = rng.uniform(-1500, 1500, n), 700 + 2300 * rng.random(n) ** 1.7; dn = fbm(fx_, fy_, 120, 3); k = ok(fx_, fy_) & (rng.random(n) < smooth(-.4, .5, dn)) & (fy_ > 760); bush = np.ones((N, N))
for x, y in zip(fx_[k], fy_[k]): dab(bush, x, y, rng.uniform(1.6, 4.2) * (1 + y / 2500), .8, 1.2)
m = 34000; ax_, ay_ = rng.uniform(-330, 330, m), rng.uniform(66, 900, m); ad = fbm(ax_, ay_, 36, 3); kk = ok(ax_, ay_) & (rng.random(m) < smooth(-.35, .4, ad)) & ~((np.hypot((ax_ + 172) / 1.12, ay_ - 492) < 150) & (ay_ > 430))
for x, y in zip(ax_[kk], ay_[kk]): dab(bush, x, y, rng.uniform(.5, 1.7), .72, 1.25)
c = c * bush[..., None] + np.array([.062, .060, .028]) * (1 - bush[..., None]); c *= sh[..., None]
# ambient: cavities darker
lo = np.asarray(Image.fromarray(H.astype('f4')).resize((N // 24, N // 24), Image.BOX).resize((N, N), Image.BICUBIC)); ao = 1 - .45 * smooth(0, 14, lo - H) * (Y < 1200); 
srgb = lambda a: np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-6) ** (1 / 2.4) - .055)
img = Image.fromarray((np.clip(srgb(np.clip(c, 0, 1)), 0, 1) * 255 + .5).astype('u1')); img.save(OUT + '/terrain_c.webp', quality=82)
nm = np.dstack([nrm[..., 0], nrm[..., 2], -nrm[..., 1]]); Image.fromarray(((nm * .5 + .5) * 255).astype('u1')).resize((2048, 2048), Image.LANCZOS).save(OUT + '/terrain_n.webp', quality=86)
Image.fromarray((np.dstack([vis, ao, smooth(1.5, -1.5, yd) * (1 - pile)]) * 255).astype('u1')).resize((1024, 1024), Image.LANCZOS).save(OUT + '/terrain_l.webp', quality=88)
gx, gy = np.meshgrid(GX, GY); gz = height(gx, gy); (np.round(gz * 50).astype('<i2')).tofile(OUT + '/terrain.bin'); np.save('build/gz.npy', gz)
pz = height(P[:, 0], P[:, 1]); (np.column_stack([P[:, 0], pz - .15, -P[:, 1], P[:, 2], P[:, 3]]).astype('<f4')).tofile(OUT + '/plants.bin')
json.dump(dict(gx=[round(float(a), 2) for a in GX], gy=[round(float(a), 2) for a in GY], sun=[round(float(a), 5) for a in SUN], road=[[round(float(a), 2) for a in p] for p in catmull(ROAD, 8)]), open(OUT + '/layout.json', 'w'))
print('grid', len(GX), len(GY), 'tris', 2 * len(GX) * len(GY), 'plants', len(P), 'total s', round(time.time() - t0, 1))
