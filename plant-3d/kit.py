"""Small modelling kit: every part is written as triangles with normals, UVs in metres and a tint."""
import numpy as np, math
from layout import O, U, V, height
TILE = dict(concrete=6, clad=4, steel=3, shell=6, gravel=3.2, asphalt=9, yard=12, glass=4, solar=4)
MATS = list(TILE)
def srgb(h): a = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; return tuple(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in a)
WHITE = (1, 1, 1); YEL = (1.75, 1.02, .22); DARK = (.30, .30, .32); GREY = (.78, .80, .82); LIGHT = (1.55, 1.52, 1.45); BLUEG = (1.0, 1.08, 1.2); BEIGE = (1.12, 1.02, .86); RUST = (.9, .5, .32); ROOF = (1.05, .98, .88)
RNG = np.random.default_rng(4)
class Frame:
    def __init__(s, o=(0, 0, 0), ang=None, m=None): s.o = np.array(o, float); s.m = m if m is not None else rotz(ang or 0)
    def __call__(s, p): return s.o + s.m @ np.asarray(p, float)
    def n(s, d): return s.m @ np.asarray(d, float)
def rotz(a): c, s_ = math.cos(a), math.sin(a); return np.array([[c, -s_, 0], [s_, c, 0], [0, 0, 1.0]])
def rotax(ax, a):
    x, y, z = np.array(ax, float) / np.linalg.norm(ax); c, s_ = math.cos(a), math.sin(a); C = 1 - c
    return np.array([[c + x * x * C, x * y * C - z * s_, x * z * C + y * s_], [y * x * C + z * s_, c + y * y * C, y * z * C - x * s_], [z * x * C - y * s_, z * y * C + x * s_, c + z * z * C]])
PLANT = Frame((O[0], O[1], 0), m=np.array([[U[0], V[0], 0], [U[1], V[1], 0], [0, 0, 1.0]]))
WORLD = Frame()
def basis(d):
    d = np.asarray(d, float); d = d / np.linalg.norm(d); a = np.array([0, 0, 1.0]) if abs(d[2]) < .95 else np.array([1.0, 0, 0]); x = np.cross(a, d); x /= np.linalg.norm(x); return x, np.cross(d, x), d
class Kit:
    """parts[(zone, group, material)] -> list of triangles. group: 'b' static, 'r' fine railings, or a mover name."""
    def __init__(s): s.parts = {}; s.zone = 'misc'; s.fr = PLANT; s.grp = 'b'; s.tint = WHITE; s.extra = []; s.pid = 0
    def _add(s, mat, P, N, T, C):
        k = (s.zone, s.grp, mat); L = s.parts.setdefault(k, [[], [], [], [], []]); [a.append(b) for a, b in zip(L, (P, N, T, C, s.pid))]
    def poly(s, mat, pts, tint=None, nrm=None, uv=None, off=(0, 0)):
        """convex polygon, points in frame space, normal by winding unless nrm (per point) given"""
        t = TILE[mat]; loc = np.asarray(pts, float); W = np.array([s.fr(p) for p in loc]); n = np.cross(loc[1] - loc[0], loc[2] - loc[0]); l = np.linalg.norm(n)
        if l < 1e-9: n = np.cross(loc[2] - loc[0], loc[-1] - loc[0]); l = np.linalg.norm(n)
        if l < 1e-9: return
        n /= l
        if uv is None:
            a = int(np.argmax(np.abs(n))); uv = loc[:, [1, 2]] if a == 0 else loc[:, [0, 2]] if a == 1 else loc[:, [0, 1]]
        uv = (np.asarray(uv, float) + off) / t; NN = np.repeat(s.fr.n(n)[None], len(loc), 0) if nrm is None else np.array([s.fr.n(q) for q in nrm]); c = np.repeat(np.array(tint or s.tint, float)[None], len(loc), 0)
        s.pid += 1
        for i in range(1, len(loc) - 1): I = [0, i, i + 1]; s._add(mat, W[I], NN[I], uv[I], c[I])
    def box(s, mat, c, d, tint=None, m=None, ch=None, skip='', jit=.05):
        """box with small bevels on large parts so edges catch the light"""
        c = np.asarray(c, float); h = np.asarray(d, float) / 2; tint = np.array(tint or s.tint) * (1 + RNG.uniform(-jit, jit)); tint = tuple(tint)
        if ch is None: ch = .07 if h.min() > .32 and h.max() > .9 else 0
        m = np.eye(3) if m is None else m; off = RNG.uniform(0, 6, 2) if h.max() < 3 else (0, 0); q = lambda a: c + m @ np.asarray(a)
        name = ['-x', '+x', '-y', '+y', '-z', '+z']
        for ax in range(3):
            i, j = (ax + 1) % 3, (ax + 2) % 3
            for sg in (-1, 1):
                if name[ax * 2 + (sg > 0)] in skip.split(): continue
                P = []
                for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): e = np.zeros(3); e[ax] = sg * h[ax]; e[i] = a * (h[i] - ch); e[j] = b * (h[j] - ch); P.append(q(e))
                s.poly(mat, P if sg > 0 else P[::-1], tint, off=off)
        if ch:
            for ax in range(3):
                i, j = (ax + 1) % 3, (ax + 2) % 3
                for a in (-1, 1):
                    for b in (-1, 1):
                        e = []
                        for t, w in ((-1, 0), (1, 0), (1, 1), (-1, 1)): v = np.zeros(3); v[ax] = t * (h[ax] - ch); v[i] = a * (h[i] - (ch if w else 0)); v[j] = b * (h[j] - (0 if w else ch)); e.append(q(v))
                        s.poly(mat, e if a * b > 0 else e[::-1], tint, off=off)
    def rbox(s, mat, u0, u1, v0, v1, z0, z1, tint=None, **k): s.box(mat, ((u0 + u1) / 2, (v0 + v1) / 2, (z0 + z1) / 2), (u1 - u0, v1 - v0, z1 - z0), tint, **k)
    def tube(s, mat, a, b, r0, r1=None, n=None, caps=True, tint=None):
        a, b = np.asarray(a, float), np.asarray(b, float); r1 = r0 if r1 is None else r1; L = np.linalg.norm(b - a); x, y, d = basis(b - a); R = max(r0, r1); n = n or (6 if R < .12 else 10 if R < .4 else 18 if R < 1.2 else 32 if R < 3 else 56)
        tint = tint or s.tint; A = np.linspace(0, 2 * np.pi, n + 1); D = np.outer(np.cos(A), x) + np.outer(np.sin(A), y); sl = (r0 - r1) / L; Nn = (D + d * sl) / math.hypot(1, sl)
        for i in range(n): s.poly(mat, [a + D[i] * r0, a + D[i + 1] * r0, b + D[i + 1] * r1, b + D[i] * r1], tint, [Nn[i], Nn[i + 1], Nn[i + 1], Nn[i]], [(A[i] * R, 0), (A[i + 1] * R, 0), (A[i + 1] * R, L), (A[i] * R, L)])
        if caps:
            if r1 > 0: s.poly(mat, [b + D[i] * r1 for i in range(n)], tint)
            if r0 > 0: s.poly(mat, [a + D[i] * r0 for i in range(n)][::-1], tint)
    def pipe(s, mat, P, r, tint=None, bend=None, flange=5, n=None):
        """pipe through points with rounded corners and flanges"""
        P = [np.asarray(p, float) for p in P]; bend = bend or r * 1.9; pts = [P[0]]; tint = tint or s.tint
        for i in range(1, len(P) - 1):
            a, b, c = P[i - 1], P[i], P[i + 1]; d0 = (a - b) / np.linalg.norm(a - b); d1 = (c - b) / np.linalg.norm(c - b); bd = min(bend, .48 * np.linalg.norm(a - b), .48 * np.linalg.norm(c - b)); p, q = b + d0 * bd, b + d1 * bd
            for t in np.linspace(0, 1, 9): pts.append((1 - t) ** 2 * p + 2 * t * (1 - t) * b + t * t * q)
        pts.append(P[-1]); pts = np.array(pts); n = n or (12 if r < .4 else 20 if r < 1 else 32); T = np.gradient(pts, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; x, _, _ = basis(T[0]); A = np.linspace(0, 2 * np.pi, n + 1); prev = None; run = 0
        for i, p in enumerate(pts):
            x = x - T[i] * (x @ T[i]); x /= np.linalg.norm(x); y = np.cross(T[i], x); D = np.outer(np.cos(A), x) + np.outer(np.sin(A), y); run += np.linalg.norm(p - pts[i - 1]) if i else 0
            if prev is not None:
                q, E, r0 = prev
                for k in range(n): s.poly(mat, [q + E[k] * r, q + E[k + 1] * r, p + D[k + 1] * r, p + D[k] * r], tint, [E[k], E[k + 1], D[k + 1], D[k]], [(A[k] * r, r0), (A[k + 1] * r, r0), (A[k + 1] * r, run), (A[k] * r, run)])
            prev = (p, D, run)
        if flange:
            for a, b in zip(P[:-1], P[1:]):
                L = np.linalg.norm(b - a); d = (b - a) / L
                for t in np.arange(bend + .3, L - bend * .9, flange): s.tube(mat, a + d * (t - .07), a + d * (t + .07), r + .11, n=n, tint=tint)
    def beam(s, a, b, w=.3, tint=None, mat='steel', h=None):
        a, b = np.asarray(a, float), np.asarray(b, float); x, y, d = basis(b - a); m = np.column_stack([x, y, d]); s.box(mat, (a + b) / 2, (w, h or w, np.linalg.norm(b - a)), tint, m, ch=0, jit=.03)
    def rail(s, a, b, H=1.1, tint=YEL):
        a, b = np.asarray(a, float), np.asarray(b, float); g = s.grp; s.grp = 'r'; n = max(1, round(np.linalg.norm(b - a) / 1.8)); up = np.array([0, 0, 1.0])
        for i in range(n + 1): p = a + (b - a) * i / n; s.tube('steel', p, p + up * H, .035, n=4, caps=False, tint=tint)
        for k in (.55, 1.1): s.tube('steel', a + up * k, b + up * k, .035, n=4, caps=False, tint=tint)
        s.grp = g
    def rails(s, u0, u1, v0, v1, z, tint=YEL, sides='abcd'):
        c = [(u0, v0, z), (u1, v0, z), (u1, v1, z), (u0, v1, z)]
        for k, i in zip('abcd', range(4)):
            if k in sides: s.rail(c[i], c[(i + 1) % 4], tint=tint)
    def stair(s, a, b, w=1.1, tint=GREY):
        a, b = np.asarray(a, float), np.asarray(b, float); n = max(3, round(abs(b[2] - a[2]) / .24)); d = b - a; d[2] = 0; L = np.linalg.norm(d); d /= L; q = np.array([-d[1], d[0], 0]); m = np.column_stack([d, q, [0, 0, 1]]); g = s.grp; s.grp = 'r'
        for i in range(n): t = (i + .5) / n; s.box('steel', a + (b - a) * t, (L / n * .95, w, .05), tint, m, ch=0)
        s.grp = g
        for k in (-1, 1): s.beam(a + q * k * w / 2, b + q * k * w / 2, .1, tint, h=.26); s.rail(a + q * k * w / 2, b + q * k * w / 2)
    def window(s, face, u, z, w, h, at, tint=None, frame=GREY):
        """window on a wall. face '+u','-u','+v','-v'; at = wall coordinate"""
        sg = 1 if face[0] == '+' else -1; o = .05 * sg
        if face[1] == 'u': c = (at + o, u, z); d = (.12, w, h); f = (.22, w + .24, h + .24)
        else: c = (u, at + o, z); d = (w, .12, h); f = (w + .24, .22, h + .24)
        s.box('steel', c, f, frame, ch=0); k = 0 if face[1] == 'u' else 1; c2 = list(c); c2[k] += .08 * sg; s.box('glass', c2, d, WHITE, ch=0)
        for j in range(1, max(1, round(w / 1.1))):
            c3 = list(c2); c3[1 - k] += -w / 2 + j * w / max(1, round(w / 1.1)); d3 = [.16, .16, h]; d3[1 - k] = .06; s.box('steel', c3, d3, frame, ch=0)
    def bldg(s, u0, u1, v0, v1, z0, z1, mat='concrete', tint=WHITE, parapet=.5, roof=None, trim=None):
        s.rbox(mat, u0, u1, v0, v1, z0, z1, tint); r = roof or ROOF; e = .12
        if parapet:
            for a in ((u0 - e, u1 + e, v0 - e, v0 + .25), (u0 - e, u1 + e, v1 - .25, v1 + e), (u0 - e, u0 + .25, v0 + .25, v1 - .25), (u1 - .25, u1 + e, v0 + .25, v1 - .25)): s.rbox('concrete', *a, z1 - .1, z1 + parapet, trim or tint, ch=0)
    def frame(s, u0, u1, v0, v1, zs, nu=2, nv=2, col=.8, slab=.35, mat='concrete', tint=WHITE, brace=None, rail=True, bw=.28, over=.5, open_=()):
        us, vs = np.linspace(u0, u1, nu), np.linspace(v0, v1, nv)
        for a in us:
            for b in vs: s.rbox(mat, a - col / 2, a + col / 2, b - col / 2, b + col / 2, zs[0], zs[-1], tint, ch=.05 if col > .6 else 0)
        for k, z in enumerate(zs[1:]):
            for b in vs: s.rbox(mat, u0, u1, b - col * .32, b + col * .32, z - slab - .55, z - slab, tint, ch=0)
            for a in us: s.rbox(mat, a - col * .32, a + col * .32, v0, v1, z - slab - .55, z - slab, tint, ch=0)
            if k not in open_:
                s.rbox(mat, u0 - over, u1 + over, v0 - over, v1 + over, z - slab, z, tint)
                if rail: s.rails(u0 - over + .1, u1 + over - .1, v0 - over + .1, v1 + over - .1, z)
        if brace:
            for z0, z1 in zip(zs[:-1], zs[1:]):
                zt = z1 - slab - .5; zb = z0 + .1; um, vm = (u0 + u1) / 2, (v0 + v1) / 2
                for b in (v0, v1): s.beam((u0, b, zb), (um, b, zt), bw, brace); s.beam((u1, b, zb), (um, b, zt), bw, brace)
                for a in (u0, u1): s.beam((a, v0, zb), (a, vm, zt), bw, brace); s.beam((a, v1, zb), (a, vm, zt), bw, brace)
    def conveyor(s, a, b, w=2.6, tr=1.9, legs=13, roof=True, tint=YEL, belt=None, first=.5):
        """truss gallery with a loaded belt, walkway and trestles down to the ground"""
        a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L = np.linalg.norm(d); d /= L; q = np.cross([0, 0, 1.0], d); q /= np.linalg.norm(q); up = np.cross(d, q); m = np.column_stack([d, q, up]); P = lambda t, y, z: a + d * t + q * y + up * z; n = max(2, round(L / 2.4))
        for y in (-w / 2, w / 2):
            for z in (0, tr): s.beam(P(0, y, z), P(L, y, z), .2, tint)
            for i in range(n + 1): s.beam(P(L * i / n, y, 0), P(L * i / n, y, tr), .11, tint)
            for i in range(n): f = i % 2; s.beam(P(L * i / n, y, 0 if f else tr), P(L * (i + 1) / n, y, tr if f else 0), .1, tint)
        s.box('steel', P(L / 2, 0, .02), (L, w - .1, .08), DARK, m, ch=0); s.rail(P(0, -w / 2 - .9, 0), P(L, -w / 2 - .9, 0)); s.box('steel', P(L / 2, -w / 2 - .45, 0), (L, .9, .06), GREY, m, ch=0)
        if roof: 
            A = np.linspace(-1, 1, 7); R = [(y * (w / 2 + .12), tr + .55 * (1 - y * y)) for y in A]
            for p0, p1 in zip(R[:-1], R[1:]): s.poly('clad', [P(0, *p0), P(L, *p0), P(L, *p1), P(0, *p1)], ROOF); s.poly('clad', [P(0, *p1), P(L, *p1), P(L, *p0), P(0, *p0)], ROOF)
        s.belts.append((s.fr(P(0, 0, .75)), s.fr(P(L, 0, .75)), w * .62))
        for t in np.arange(legs * first, L - 3, legs):
            p = P(t, 0, -.1); W = s.fr(p); g = float(height(W[0], W[1])) if W[2] > 2 else 0; g = max(g, 0) if g < 1 else g
            if p[2] - g < 2: continue
            qh = q * 1.0; ft = 1 + (p[2] - g) * .035
            for y in (-1, 1): s.beam(p + qh * y * w / 2, np.r_[(p + qh * y * w / 2 * ft)[:2], g], .3, GREY); s.box('concrete', np.r_[(p + qh * y * w / 2 * ft)[:2], g + .2], (1.1, 1.1, .7), ch=0)
            k = max(1, round((p[2] - g) / 4.5)); zz = np.linspace(g + .4, p[2] - .3, k + 1)
            for z0, z1 in zip(zz[:-1], zz[1:]):
                f = lambda z, y: np.r_[(p + qh * y * w / 2 * (1 + (p[2] - z) * .035))[:2], z]; s.beam(f(z0, -1), f(z1, 1), .13, GREY); s.beam(f(z0, 1), f(z1, -1), .13, GREY); s.beam(f(z1, -1), f(z1, 1), .16, GREY)
    belts = []
    def silo(s, u, v, r, h, tint=WHITE, head=True, n=48):
        s.tube('concrete', (u, v, 0), (u, v, h), r, n=n, caps=False, tint=tint)
        for z in np.arange(3, h, 3.0): s.tube('concrete', (u, v, z - .05), (u, v, z + .05), r + .035, n=n, caps=False, tint=tuple(np.array(tint) * .86))
        s.tube('concrete', (u, v, h), (u, v, h + .5), r + .3, n=n, tint=tint); s.tube('concrete', (u, v, h + .5), (u, v, h + 1.1), r, r * .55, n=n, tint=tint)
        A = np.linspace(0, 2 * np.pi, 17); s_ = [(u + math.cos(a) * (r + .1), v + math.sin(a) * (r + .1), h + .5) for a in A]
        for p, q in zip(s_[:-1], s_[1:]): s.rail(p, q)
        if head: s.bldg(u - 1.5, u + 1.5, v - 1.3, v + 1.3, h + .6, h + 4.6, tint=BEIGE, parapet=.2); s.window('+u', v, h + 3, 1.2, 1.2, u + 1.5); s.tube('steel', (u + .2, v - 2.4, h + .8), (u + .2, v - 2.4, h + 3), .55, tint=LIGHT)
        lad = u - r * .5; w = v - r * .92; g = s.grp; s.grp = 'r'
        for k in (-.3, .3): s.tube('steel', (lad + k, w, .3), (lad + k, w, h + 1), .05, n=4, caps=False, tint=YEL)
        for z in np.arange(.5, h, .8): s.tube('steel', (lad - .3, w, z), (lad + .3, w, z), .03, n=3, caps=False, tint=YEL)
        s.grp = g
    def lamp(s, u, v, h=8, ang=0):
        s.tube('steel', (u, v, 0), (u, v, h), .12, .07, tint=GREY); s.beam((u, v, h), (u + 1.5 * math.cos(ang), v + 1.5 * math.sin(ang), h + .25), .09, GREY); s.box('steel', (u + 1.7 * math.cos(ang), v + 1.7 * math.sin(ang), h + .22), (.8, .8, .12), LIGHT, ch=0)
