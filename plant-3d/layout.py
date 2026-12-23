"""Shared layout, measured from the hero aerial. World metres: x = right, y = away from camera, z = up."""
import numpy as np
F = 2173.0; CX, CY, HOR = 900, 506, 215      # photo camera on an 1800 px wide frame
CAM = (0, 0, 60); PITCH = np.arctan((CY - HOR) / F)
O = np.array([0.0, 390.0]); U = np.array([.5, -.8660254]); V = np.array([.8660254, .5])   # plant grid: u along the kiln
def uv(u, v): p = O + u * U + v * V; return float(p[0]), float(p[1])
SUN = np.array([.80, -.34, .49]); SUN = SUN / np.linalg.norm(SUN)     # direction towards the sun

ROAD = [(-260, 470), (-205, 428), (-157, 379), (-118, 334), (-82, 299), (-52, 278), (-24, 267), (12, 258), (52, 230), (84, 203), (130, 172), (200, 140), (300, 118)]
BRANCH = [(2, 262), (10, 276), (17, 292), (17, 310), (8, 330)]
HILLROAD = [(118, 330), (150, 372), (165, 420), (150, 462), (112, 484), (72, 499)]
YARD = np.array([(-172, 400), (-128, 346), (-90, 306), (-54, 285), (-24, 273), (14, 264), (56, 236), (90, 210), (128, 200), (146, 236), (140, 300), (112, 372), (84, 430), (20, 462), (-60, 482), (-120, 486), (-168, 452)], float)
SOLAR = (58, 214, 508, 640)

def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def catmull(P, n=14):
    P = np.array(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for t in np.linspace(0, 1, n, endpoint=False): out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [P[-1]])
def dist_line(x, y, L):
    d = np.full(np.shape(x), 1e9); 
    for a, b in zip(L[:-1], L[1:]):
        ab = b - a; t = np.clip(((x - a[0]) * ab[0] + (y - a[1]) * ab[1]) / (ab @ ab), 0, 1); d = np.minimum(d, np.hypot(x - a[0] - t * ab[0], y - a[1] - t * ab[1]))
    return d
def sd_poly(x, y, P):
    d = dist_line(x, y, np.vstack([P, P[:1]])); inside = np.zeros(np.shape(x), bool); j = len(P) - 1
    for i in range(len(P)):
        c = ((P[i, 1] > y) != (P[j, 1] > y)) & (x < (P[j, 0] - P[i, 0]) * (y - P[i, 1]) / (P[j, 1] - P[i, 1] + 1e-12) + P[i, 0]); inside ^= c; j = i
    return np.where(inside, -d, d)

_rng = np.random.default_rng(11); _perm = _rng.permutation(512); _perm = np.concatenate([_perm, _perm]); _ang = _rng.uniform(0, 2 * np.pi, 512); _gx, _gy = np.cos(_ang), np.sin(_ang)
def gnoise(x, y):
    xi, yi = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64); xf, yf = x - xi, y - yi; xi &= 255; yi &= 255
    f = lambda t: t * t * t * (t * (t * 6 - 15) + 10)
    def g(ix, iy, dx, dy): h = _perm[_perm[ix] + iy]; return _gx[h] * dx + _gy[h] * dy
    x1, y1 = (xi + 1) & 255, (yi + 1) & 255; u, v = f(xf), f(yf)
    a = g(xi, yi, xf, yf); b = g(x1, yi, xf - 1, yf); c = g(xi, y1, xf, yf - 1); d = g(x1, y1, xf - 1, yf - 1)
    return 1.5 * ((a + (b - a) * u) * (1 - v) + (c + (d - c) * u) * v)
def fbm(x, y, scale, octv=5, gain=.5, ridged=False):
    s, a, t = 0, 1, 0
    for o in range(octv):
        n = gnoise(x / scale * 2 ** o + 13.7 * o, y / scale * 2 ** o - 7.1 * o); s = s + a * ((1 - 2 * np.abs(n)) if ridged else n); t += a; a *= gain
    return s / t
G = lambda x, y, cx, cy, sx, sy: np.exp(-((x - cx) / sx) ** 2 - ((y - cy) / sy) ** 2)
RL, BL, HL = catmull(ROAD), catmull(BRANCH), catmull(HILLROAD)
PILES = [(-182, 466, 21, 13), (-160, 428, 17, 1), (-205, 505, 14, 13)]
def height(x, y, detail=True):
    x = np.asarray(x, float); y = np.asarray(y, float)
    z = -9 + 46 * G(x, y, -72, 58, 92, 78) + 16 * G(x, y, -190, 200, 90, 80) + 10 * G(x, y, 190, 90, 90, 60)
    back = smooth(440, 640, y); z = z * (1 - smooth(250, 330, y)) + smooth(250, 330, y) * (2 + 20 * back)
    right = smooth(120, 190, x) * smooth(230, 330, y) * 14; z = z + right
    hills = 118 * G(x, y, -430, 1010, 230, 210) + 66 * G(x, y, -250, 700, 150, 95) + 34 * G(x, y, -110, 760, 120, 80) + 30 * G(x, y, 105, 800, 150, 70) + 14 * G(x, y, 250, 800, 120, 90)
    hills += 100 * G(x, y, -180, 1420, 330, 220) + 74 * G(x, y, 120, 1500, 240, 200) + 60 * G(x, y, 560, 1700, 300, 240)
    hills += 196 * G(x, y, 520, 2750, 400, 420) + 200 * G(x, y, -520, 2900, 420, 420) + 190 * G(x, y, 1180, 3300, 520, 460) + 215 * G(x, y, 20, 3900, 520, 380) + 215 * G(x, y, 900, 4200, 500, 400) + 150 * G(x, y, -1300, 1900, 600, 600) + 120 * G(x, y, 1100, 1300, 300, 380)
    far = smooth(560, 900, y)
    amp = np.clip(hills / 60, 0, 3.2); r = fbm(x, y, 260, 6, .5, True); z = z + hills * (1 + .30 * (r - .25)) + amp * 9 * fbm(x, y, 90, 5)
    z = z + (1 - smooth(250, 300, y)) * 2.6 * fbm(x, y, 38, 5) + 1.3 * fbm(x, y, 22, 4) * (1 + far)
    # quarry: curved benches cut into the left hill
    q = np.hypot((x + 172) / 1.12, (y - 492)) + 15 * fbm(x, y, 52, 3) + 4.5 * fbm(x, y, 15, 3); s = np.clip((q - 46) / 17, 0, 9); k = np.floor(s); f = s - k
    ter = 13 + 12.5 * (k + smooth(.52, .92, f)) + 1.1 * fbm(x, y, 12, 4) * smooth(.4, .7, f); qz = smooth(60, 20, np.abs(x + 185) - 95) * (y > 440)
    z = np.where(qz > 0, z * (1 - qz) + np.minimum(np.maximum(z, np.minimum(ter, 74 + 6 * fbm(x, y, 60, 3) + 7 * fbm(x, y, 17, 3) - .34 * np.clip(x + 215, 0, 200)) * smooth(205, 150, q)), ter) * qz, z)
    # solar plateau
    x0, x1, y0, y1 = SOLAR; d = np.maximum(np.maximum(x0 - x, x - x1), np.maximum(y0 - y, y - y1)); w = smooth(34, 2, d); pl = 27 + (y - y0) * .075; z = z * (1 - w) + pl * w
    # flat yard, then road beds
    d = sd_poly(x, y, YARD); w = smooth(26, 0, d); z = z * (1 - w)
    pad = smooth(56, 34, np.hypot((x + 158) / 1.1, y - 486)); z = z * (1 - pad) + 13 * pad
    for L, wd, zz in ((RL, 9, 0), (HL, 5.5, None)):
        d = dist_line(x, y, L); w = smooth(wd + 13, wd, d)
        if zz is None:
            i = np.argmin([np.hypot(x - p[0], y - p[1]) for p in L[::4]], axis=0); prof = np.linspace(0, 27, len(L[::4])); zz = prof[i]
        z = z * (1 - w) + zz * w
    for cx, cy, h, b in PILES:
        rr = np.hypot(x - cx, (y - cy) * 1.08) * (1 + .05 * fbm(x, y, 14, 3)); z = np.maximum(z, b + h - .62 * np.sqrt(rr * rr + 22))
    # stream
    st = 205 + 18 * np.sin(x / 60) - .24 * x; d = np.abs(y - st); z = z - 3.2 * np.exp(-(d / 6) ** 2) * smooth(-70, -10, x) * (sd_poly(x, y, YARD) > 30)
    return z
def axis(lo, hi, c0, c1, step, g=1.075):
    a = list(np.arange(c0, c1 + 1e-6, step)); s = step
    while a[-1] < hi: s *= g; a.append(a[-1] + s)
    s = step
    while a[0] > lo: s *= g; a.insert(0, a[0] - s)
    return np.array(a)
GX = axis(-3200, 3600, -260, 250, 3.4); GY = axis(-60, 5200, 60, 680, 3.4)
