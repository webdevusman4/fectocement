"""Tileable surface textures from periodic noise. Colour + normal, no outside images."""
import numpy as np, os, sys
from PIL import Image
from multiprocessing import get_context
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'public', 'plant-3d')
st = lambda a, lo, hi: (lambda t: t * t * (3 - 2 * t))(np.clip((a - lo) / (hi - lo), 0, 1))
mix = lambda a, b, t: a * (1 - t[..., None]) + np.array(b) * t[..., None]
class T:
    def __init__(s, n, seed): s.n = n; s.r = np.random.default_rng(seed); s.fy = np.fft.fftfreq(n)[:, None] * n; s.fx = np.fft.fftfreq(n)[None] * n; s.y, s.x = np.mgrid[0:n, 0:n] / n
    def noise(s, beta, lo=1, hi=1e9, ax=1, ay=1):
        f = np.sqrt((s.fx * ax) ** 2 + (s.fy * ay) ** 2); f[0, 0] = 1; a = f ** (-beta); a[(f < lo) | (f > hi)] = 0; a[0, 0] = 0; n = np.fft.ifft2(np.fft.fft2(s.r.standard_normal((s.n, s.n))) * a).real; return (n - n.mean()) / n.std()
    def lines(s, p, n, w): return st(np.abs(((p * n) % 1) - .5), .5 - w, .5)
    def cells(s, k):
        """periodic Voronoi: nearest and second distance, cell id"""
        n = s.n; P = (np.stack(np.meshgrid(np.arange(k), np.arange(k), indexing='xy'), -1) + s.r.uniform(.08, .92, (k, k, 2))) / k; I = s.r.random((k, k)); cx, cy = np.floor(s.x * k).astype(int), np.floor(s.y * k).astype(int); d1 = np.full((n, n), 9.); d2 = d1.copy(); idd = np.zeros((n, n))
        for j in (-1, 0, 1):
            for i in (-1, 0, 1):
                q = P[(cy + j) % k, (cx + i) % k]; dx = (q[..., 0] - s.x + .5) % 1 - .5; dy = (q[..., 1] - s.y + .5) % 1 - .5; d = np.hypot(dx, dy) * k; m = d < d1; d2 = np.where(m, d1, np.minimum(d2, d)); idd = np.where(m, I[(cy + j) % k, (cx + i) % k], idd); d1 = np.where(m, d, d1)
        return d1, d2, idd
    def save(s, name, rgb, h, k, qc=80, qn=74):
        dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k; n = np.dstack([-dx, dy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
        Image.fromarray((np.clip(rgb, 0, 1) * 255).astype('u1')).save(f'{OUT}/{name}_c.webp', quality=qc, method=6); Image.fromarray(((n * .5 + .5) * 255).astype('u1')).save(f'{OUT}/{name}_n.webp', quality=qn, method=6)
def base(t, c, v): return np.ones((t.n, t.n, 3)) * np.array(c) * v[..., None]
def concrete():
    t = T(2048, 7); big, fine, sk = t.noise(1.6, 1, 40), t.noise(.6, 60), t.noise(1.2, 2, 300, 1, 9); por = st(t.noise(.1, 150, 500), 2.4, 3.1); g = np.maximum(t.lines(t.x, 3, .004), t.lines(t.y, 6, .008)); hx, hy = (t.x * 6) % 1 - .5, (t.y * 6) % 1 - .5; hole = 1 - st(np.hypot(hx, hy), .016, .023)
    c = base(t, [.715, .672, .605], 1 + .035 * big + .022 * fine + .022 * sk); c = mix(c, [.50, .455, .395], st(sk, 1.1, 2.9) * .30); c = mix(c, [.42, .385, .34], np.clip(g * .6 + hole * .7 + por * .4, 0, 1)); t.save('concrete', c, .25 * fine + .1 * big - 3 * g - 5 * hole - 1.2 * por, .30)
def shell():
    t = T(2048, 8); a, b, s = t.noise(1.5, 1, 60), t.noise(1, 20, 700), t.noise(1.3, 1, 200, 8, 1); c = base(t, [.660, .490, .405], 1 + .06 * a + .04 * b + .05 * s); c = mix(c, [.72, .56, .47], st(b + a * .6, 1, 2.6) * .55); c = mix(c, [.45, .315, .255], st(-b + s * .7, 1.2, 2.8) * .6); bd = np.exp(-((((t.x * 2) % 1) - .5) / .006) ** 2); c = mix(c, [.42, .27, .21], bd * .5); t.save('shell', c, .35 * b + .25 * a + 3 * bd, .22)
def steel():
    t = T(1024, 9); a, b = t.noise(1.2, 2, 90), t.noise(.7, 40); r = st(t.noise(1.1, 6, 400), 1.8, 3.1); s = t.noise(1.2, 2, 200, 1, 10); c = base(t, [.56, .545, .52], 1 + .05 * a + .03 * b + .035 * s); c = mix(c, [.36, .24, .15], r * .42); t.save('steel', c, .2 * b + .7 * r * b, .22)
def clad():
    t = T(1024, 10); a, sk = t.noise(1.4, 1, 60), t.noise(1.2, 2, 200, 1, 12); p = (t.x * 16) % 1; h = st(p, .08, .22) * (1 - st(p, .62, .78)); lap = t.lines(t.y, 2, .006); c = base(t, [.70, .665, .61], .88 + .13 * h + .02 * a + .02 * sk); c = mix(c, [.38, .30, .23], st(sk, 1.4, 3) * .2 + lap * .35); t.save('clad', c, h * 9 + .12 * a - 2 * lap, .24)
def gravel():
    t = T(1024, 12); h = np.zeros((1024, 1024)); v = np.ones_like(h); 
    for k, w in ((14, 1.), (34, .6), (80, .34)): d1, d2, i = t.cells(k); s = st(d2 - d1, .02, .45); m = np.where(i > (.25 if k < 80 else 0), s, 0); h = np.maximum(h, m * w); v = np.where(m * w >= h - 1e-6, .78 + .42 * i, v)
    n = t.noise(.9, 8); c = base(t, [.66, .615, .55], v * (.55 + .5 * st(h, 0, .5)) * (1 + .05 * n)); t.save('gravel', c, h * 16 + .3 * n, .26, 76, 70)
def yard():
    t = T(2048, 13); a, b = t.noise(1.6, 1, 50), t.noise(.5, 80); z = t.noise(1.4, 2, 120); cr = np.exp(-(z / .02) ** 2) * st(t.noise(1.5, 1, 8), 0, 1); sl = np.maximum(t.lines(t.x, 2, .0022), t.lines(t.y, 2, .0022)); tr = st(t.noise(1.3, 1, 60, 1, 7), .6, 2.4); c = base(t, [.60, .55, .475], 1 + .05 * a + .022 * b); c = mix(c, [.42, .37, .32], np.clip(cr * .4 + st(a, 1.1, 2.4) * .3 + sl * .4 + tr * .16, 0, 1)); t.save('yard', c, .10 * b - 1.2 * cr - 2.4 * sl, .24)
def asphalt():
    t = T(1024, 14); a, b = t.noise(1.6, 1, 30), t.noise(.25, 100); c = base(t, [.545, .515, .47], 1 + .035 * a + .05 * b); t.save('asphalt', c, .5 * b, .14, 76, 66)
def solar():
    t = T(1024, 15); cell = np.maximum(t.lines(t.x, 24, .035), t.lines(t.y, 24, .035)); fr = np.maximum(t.lines(t.x, 4, .012), t.lines(t.y, 2, .006)); bus = t.lines(t.x, 72, .05) * .3; _, _, i = t.cells(24); c = base(t, [.045, .085, .19], .9 + .25 * i); c = mix(c, [.20, .26, .36], np.clip(cell * .55 + bus * .5, 0, 1)); c = mix(c, [.62, .62, .62], fr); t.save('solar', c, 2 * fr, .1)
def glass():
    t = T(256, 16); a = t.noise(1.4, 1, 12); t.save('glass', base(t, [.13, .15, .17], 1 + .12 * a), a * .3, .1)
def rock():
    """terrain detail: broken rock made of tilted facets. grey multiplier in _c, relief in _n"""
    t = T(1024, 17); n = t.n; H = np.zeros((n, n)); g = np.zeros((n, n)); wx, wy = t.noise(1.7, 2, 40) * .006, t.noise(1.7, 2, 40) * .006; X0, Y0 = t.x, t.y
    for k, w in ((7, 1.), (17, .55), (43, .26), (100, .10)):
        t.x, t.y = (X0 + wx) % 1, (Y0 + wy) % 1; P = (np.stack(np.meshgrid(np.arange(k), np.arange(k), indexing='xy'), -1) + t.r.uniform(.05, .95, (k, k, 2))) / k; tl = t.r.normal(0, 1, (k, k, 2)); I = t.r.random((k, k)); cx, cy = np.floor(t.x * k).astype(int), np.floor(t.y * k).astype(int); d1 = np.full((n, n), 9.); d2 = d1.copy(); hh = np.zeros((n, n)); ii = hh.copy()
        for j in (-1, 0, 1):
            for i in (-1, 0, 1):
                a, b = (cy + j) % k, (cx + i) % k; dx = (P[a, b, 0] - t.x + .5) % 1 - .5; dy = (P[a, b, 1] - t.y + .5) % 1 - .5; d = np.hypot(dx, dy) * k; m = d < d1; d2 = np.where(m, d1, np.minimum(d2, d)); hh = np.where(m, (tl[a, b, 0] * dx + tl[a, b, 1] * dy) * k * .5 + I[a, b], hh); ii = np.where(m, I[a, b], ii); d1 = np.where(m, d, d1)
        cr = 1 - st(d2 - d1, .0, .10); H += w * (hh - .26 * cr); g += w * (.22 * (ii - .5) - .07 * cr)
    t.x, t.y = X0, Y0; f = t.noise(.8, 30); t.save('rock', np.repeat((.53 + g * .8 + .02 * f)[..., None], 3, 2), H * 11 + .25 * f, .34, 74, 74)
def leaf():
    """foliage card: many small leaves with alpha"""
    N = 512; S = 2; r = np.random.default_rng(18); from PIL import ImageDraw; im = Image.new('RGBA', (N * S, N * S), (70, 84, 34, 0)); d = ImageDraw.Draw(im); L = []
    for _ in range(3600):
        a = r.uniform(0, 2 * np.pi); q = r.random() ** .55 * .44 * (1 + .13 * np.sin(5 * a + 1) + .07 * np.sin(9 * a)); L.append((.5 + q * np.cos(a), .5 + q * np.sin(a), r.uniform(0, np.pi), r.uniform(.010, .021), r.random()))
    for k, (x, y, a, l, v) in enumerate(L):
        sh = .42 + .58 * k / len(L); hi = 1 - y; col = np.array([84, 90, 42]) * (1 - v) + np.array([126, 118, 58]) * v; col = col * (sh * (.72 + .5 * hi)); u = np.array([np.cos(a), np.sin(a)]) * l; w = np.array([-u[1], u[0]]) * .42; p = np.array([x, y]); d.polygon([tuple((p + z) * N * S) for z in (-u, -u * .3 + w, u * .5 + w * .8, u, u * .5 - w * .8, -u * .3 - w)], fill=(*np.clip(col, 0, 255).astype(int), 255))
    im.resize((N, N), Image.LANCZOS).save(OUT + '/leaf.webp', quality=82)
F = dict(concrete=concrete, shell=shell, steel=steel, clad=clad, gravel=gravel, yard=yard, asphalt=asphalt, solar=solar, glass=glass, rock=rock, leaf=leaf)
def run(k): F[k](); return k
if __name__ == '__main__':
    with get_context('fork').Pool(4) as p: p.map(run, sys.argv[1:] or list(F), chunksize=1)
    print({f: os.path.getsize(f'{OUT}/{f}') // 1024 for f in sorted(os.listdir(OUT))})
