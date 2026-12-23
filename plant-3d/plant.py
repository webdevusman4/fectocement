"""The plant itself, built from the hero aerial. u runs along the kiln, v across it."""
from kit import *
K = Kit(); K.belts = []
def zone(n, fr=PLANT): K.zone = n; K.fr = fr; K.grp = 'b'; K.tint = WHITE
# ───────── preheater tower
zone('tower'); u0, u1, v0, v1 = -7, 6, -5.5, 5.5; LV = [0, 9.6, 18.4, 27.3, 35.9, 43, 50.3, 56.6, 64.7]
K.frame(u0, u1, v0, v1, LV, 2, 2, 1.25, .45, brace=GREY, bw=.42, over=.9, open_=(7,))
for z in LV[1:-1]: K.rbox('concrete', u0, u1, -.3, .3, z - .95, z - .45); K.rbox('steel', u0 + 1, u0 + 4.5, v0 + .8, v0 + 2.6, z, z + 1.7, YEL if z in (18.4, 43) else GREY)
K.rbox('steel', u0 - .7, u1 + .7, v0 - .7, v1 + .7, 64.3, 64.75, GREY); K.rails(u0 - .6, u1 + .6, v0 - .6, v1 + .6, 64.75)
for i, (a, b, z, r) in enumerate(((-3.2, -2.2, 21.5, 2.0), (2.6, 2.3, 22.5, 2.0), (-3, 2.5, 30, 2.0), (2.6, -2.4, 31, 2.0), (-3, -2.2, 38.4, 1.95), (2.5, 2.4, 39, 1.95), (0, -2, 46, 1.9), (0, 2.6, 53, 1.8))):
    K.tube('steel', (a, b, z), (a, b, z + 4), r, tint=GREY); K.tube('steel', (a, b, z - 4.6), (a, b, z), .5, r, caps=False, tint=GREY); K.tube('steel', (a, b, z + 4), (a, b, z + 5.2), .95, tint=GREY); K.pipe('steel', [(a, b, z - 4.6), (a, b, z - 6.5), (a * .3, b * .3, z - 8.2)], .42, GREY, flange=0)
    for k in (0, 2, 4): K.tube('steel', (a, b, z + k - .08), (a, b, z + k + .08), r + .13, tint=GREY)
K.pipe('steel', [(1, 0, 9), (1, 0, 26), (1, 0, 56)], 1.25, LIGHT, flange=4.2)
K.pipe('steel', [(-5, -4, 49), (-9.8, -8.2, 49), (-9.8, -8.2, 17), (-14, -9.5, 14.5), (-20, -9.5, 14.5)], 1.7, LIGHT, bend=4.6)
K.tube('steel', (-22, -9.5, 14.5), (-19, -9.5, 14.5), 3.1, tint=GREY); K.tube('steel', (-23.2, -9.5, 14.5), (-22, -9.5, 14.5), 1.5, tint=DARK); K.frame(-25, -17, -13, -6, [0, 5, 10.6], 2, 2, .8, brace=GREY)
K.pipe('steel', [(3, 6.6, 47), (3, 8.6, 47), (3, 8.6, 20), (3, 8.6, 3)], 1.0, LIGHT, bend=1.6); K.pipe('steel', [(6, 6, 39), (6.5, 14.5, 41), (6.5, 14.5, 26), (6.5, 14.5, 4)], 1.55, LIGHT, bend=4.6); K.pipe('steel', [(3, 8.6, 24), (6.5, 14.5, 24)], .95, LIGHT, flange=0); K.tube('steel', (6.5, 14.5, 0), (6.5, 14.5, 4), 2.2, 1.55, tint=GREY)
K.tube('steel', (-1.5, 1.5, 64.7), (-1.5, 1.5, 73.5), 1.75, 1.6, tint=(2.0, 1.95, 1.85)); [K.tube('steel', (-1.5, 1.5, z), (-1.5, 1.5, z + .16), 1.86, tint=GREY) for z in (66.5, 70, 73.3)]
K.tube('steel', (5.2, 6.7, 50), (5.2, 6.7, 71), .72, tint=BEIGE); K.tube('steel', (5.2, 6.7, 70.4), (5.2, 6.7, 71.2), .82, tint=RUST)
for i, (z0, z1) in enumerate(zip(LV[:-2], LV[1:-1])):  # stair tower on the shaded side
    f = i % 2; K.stair((-6 if f else 4, -7.6, z0 + .1), (4 if f else -6, -7.6, z1)); K.rbox('steel', (3.8 if f else -7), (5.2 if f else -5.8), -8.3, -6.2, z1 - .1, z1, GREY)
for a in (-7, 5.4): K.beam((a, -8.3, 0), (a, -8.3, 57), .24, GREY)
for z in LV[1:7]: K.beam((-7, -8.3, z - .2), (5.4, -8.3, z - .2), .2, GREY)
# ───────── kiln line
zone('kiln'); KR = 3.0; KA, KB = 5.5, 79.5; kz = lambda u: 16.6 - (u - KA) * .024; ty = (13, 38, 63); DK = 10.4
for a in np.arange(9, 92, 9.2):
    for b in (-7, 0, 6.4): K.rbox('concrete', a - .55, a + .55, b - .55, b + .55, 0, DK - .5)
    K.rbox('concrete', a - .45, a + .45, -7.4, 6.9, DK - 1.5, DK - .5, ch=0)
K.rbox('concrete', 7, 91, -8, 7.4, DK - .5, DK); K.rails(7.2, 90.8, -7.9, 7.3, DK)
for t in ty:
    z = kz(t); K.rbox('concrete', t - 2.9, t + 2.9, -5.2, 5.2, 0, DK + .02); K.rbox('concrete', t - 2.7, t + 2.7, -5, 5, DK, DK + 1.15)
    for b in (-1, 1):
        an = math.radians(32); R = KR + .55 + .95; y = math.sin(an) * R * b; zr = z - math.cos(an) * R; K.tube('steel', (t - .6, y, zr), (t + .6, y, zr), .95, n=36, tint=LIGHT); K.tube('steel', (t - 1.6, y, zr), (t + 1.6, y, zr), .28, tint=GREY)
        for a in (-1, 1): K.box('steel', (t + a * 1.35, y, zr - .3), (.6, 1.1, 1.3), GREY)
    K.bldg(t - 6.6, t - 3.6, -7.6, -5.0, DK, DK + 2.7, tint=BEIGE, parapet=.15); K.window('-v', t - 5.1, DK + 1.6, 1.9, 1, -7.6); K.window('+u', -6.3, DK + 1.6, 1.4, 1, t - 3.6)
gu = 46.5; K.rbox('concrete', gu - 2.2, gu + 5.5, -7, -3.4, DK, DK + .8); K.box('steel', (gu + 1.6, -5.4, DK + 1.9), (2.2, 2.2, 2.2), YEL); K.tube('steel', (gu + 2.6, -5.4, DK + 1.9), (gu + 5.2, -5.4, DK + 1.9), .85, tint=BLUEG); K.tube('steel', (gu - .45, -3.55, DK + 2.35), (gu + .45, -3.55, DK + 2.35), .85, n=30, tint=GREY)
K.rbox('concrete', 2.6, 7.2, -4.2, 4.2, 9.6, 20.6); K.tube('steel', (7.0, 0, kz(7)), (7.9, 0, kz(7.9)), KR + .55, n=56, tint=GREY)
# cooler and burner hood
K.rbox('concrete', 80.5, 87, -5, 5, DK, 22.5); K.tube('steel', (79.6, 0, kz(80)), (80.8, 0, kz(80)), KR + .6, n=56, tint=GREY); K.bldg(80, 93, -6.5, 8.5, 0, 8.2); K.rbox('steel', 87, 92.5, -4, 4, DK, 15, BLUEG); K.pipe('steel', [(84, 2, 22), (84, 2, 30), (84, 14, 30), (84, 14, 4)], 1.25, LIGHT, bend=3); K.tube('steel', (92, 0, 14.5), (97, 0, 14.5), .5, tint=YEL)
K.frame(80, 89, 11, 18, [0, 6, 12, 18], 2, 2, .6, brace=GREY); [K.tube('steel', (82.3 + i * 4, 14.4, 12.2), (82.3 + i * 4, 14.4, 17), 1.5, tint=GREY) for i in (0, 1)]
for i, (a, b, r, h) in enumerate(((20, 1, 1.6, 6), (28, -2, 1.3, 5), (54, 2, 1.7, 6.4), (71, -1, 1.4, 5.5))): K.tube('steel', (a, b, 0), (a, b, h), r, tint=[GREY, YEL, LIGHT, BLUEG][i]); K.tube('steel', (a, b, h), (a, b, h + .7), r, .3, tint=GREY)
for b, z in ((-6.2, 8.6), (-5.4, 7.9), (5, 8.8)): K.tube('steel', (8, b, z), (90, b, z), .26, tint=[YEL, GREY, LIGHT][int(b) % 3])
# turning shell (own origin on the axis)
K.grp = 'shell'; L = KB - KA; s0 = Frame(); K.fr = s0; seg = 12
for i in range(seg): K.tube('shell', (-L / 2 + L * i / seg, 0, 0), (-L / 2 + L * (i + 1) / seg, 0, 0), KR, n=84, caps=i in (0, seg - 1), tint=tuple(np.array(WHITE) * (1 + .05 * ((i * 7) % 5 - 2) / 2)))
for i in range(1, seg): x = -L / 2 + L * i / seg; K.tube('shell', (x - .05, 0, 0), (x + .05, 0, 0), KR + .03, n=84, caps=False, tint=(.62, .6, .6))
for t in ty:
    x = t - (KA + KB) / 2; K.tube('steel', (x - .55, 0, 0), (x + .55, 0, 0), KR + .55, n=84, tint=LIGHT); 
    for dx in (-.95, .95): K.tube('shell', (x + dx - .07, 0, 0), (x + dx + .07, 0, 0), KR + .16, n=84, tint=(.8, .8, .8))
    for a in range(28): M = rotax((1, 0, 0), a * np.pi / 14); [K.box('steel', M @ np.array([x + d, 0, KR + .1]), (.42, .26, .18), GREY, M, ch=0) for d in (-.76, .76)]
x = gu - (KA + KB) / 2; K.tube('steel', (x - .4, 0, 0), (x + .4, 0, 0), KR + .62, n=96, tint=GREY)
for a in range(96): M = rotax((1, 0, 0), a * np.pi / 48); K.box('steel', M @ np.array([x, 0, KR + .72]), (.8, .13, .26), LIGHT, M, ch=0)
KILN = dict(origin=[float(q) for q in PLANT(((KA + KB) / 2, 0, kz((KA + KB) / 2)))], slope=math.atan(.024))
# ───────── raw mill and its low buildings
zone('rawmill')
K.bldg(-75, -54.5, -17, -5, 0, 30.5, trim=YEL); K.bldg(-91, -75, -15, -4, 0, 23.5); K.bldg(-54.5, -39, -9, 3, 0, 22.5, trim=YEL); K.rails(-74.8, -54.7, -16.8, -5.2, 31); K.rails(-54.3, -39.2, -8.8, 2.8, 23)
for z in (22.5, 28): [K.window('+u', b, z, 1.9, 1.3, -54.5) for b in (-15, -12.4, -9, -6.6)]
for z in (6, 12.5, 18.5): [K.window('+u', b, z, 1.5, 2.1, -39) for b in (-6.8, -3, .8)]
[K.window('-v', a, 3.2, 1.6, 1.3, -17) for a in (-72, -66, -60)]
K.tube('concrete', (-61, -11, 30.5), (-61, -11, 44), 2.1, 1.9, tint=BEIGE); [K.tube('steel', (-61, -11, z), (-61, -11, z + .2), 2.2, tint=GREY) for z in (34, 38.5, 43.6)]; K.rbox('steel', -72, -67, -14, -9, 31, 34, GREY); K.pipe('steel', [(-59, -8, 31), (-59, -8, 37), (-51, -6, 33), (-51, -6, 23)], 1.0, LIGHT, bend=2.6, flange=3); K.tube('steel', (-70, -7.2, 31), (-70, -7.2, 35), 1.4, tint=GREY); [K.rbox('steel', a, a + 2.4, -4, -1.6, 22.6, 24.4, GREY) for a in (-52, -47, -43)]
K.pipe('steel', [(-39, -5, 14), (-30, -9.5, 14), (-23, -9.5, 14.5)], 1.7, LIGHT, bend=4)
K.bldg(-46, -23, -37, -24, 0, 9.5, tint=BEIGE); K.bldg(-20, -7, -39, -29, 0, 7.4, tint=BEIGE); K.rbox('concrete', -40, -30, -34, -28, 9.6, 12.4); K.rails(-45.8, -23.2, -36.8, -24.2, 10)
[K.window('-v', a, 6.4, 1.8, 1.3, -37) for a in (-43, -38, -33, -28)]; [K.window('+u', b, 5, 1.5, 1.8, -23) for b in (-34, -30, -27)]; [K.window('+u', b, 4.6, 1.3, 1.6, -7) for b in (-36.5, -33, -30.4)]; [K.window('-v', a, 4.6, 1.3, 1.6, -39) for a in (-18, -14, -10)]; K.rbox('steel', -15.5, -12.5, -39.12, -38.9, 0, 3.2, DARK)
K.frame(-22, -8, -26, -14, [0, 5, 10.2], 3, 2, .7, brace=GREY); [K.tube('steel', (a, -20, 5), (a, -20, 9.4), 1.7, tint=LIGHT) for a in (-19, -12.5)]; K.frame(-38, -24, -20, -11, [0, 6, 12], 3, 2, .7, brace=GREY); K.tube('steel', (-31, -15.5, 12), (-31, -15.5, 17), 2.3, tint=GREY); K.tube('steel', (-31, -15.5, 7.5), (-31, -15.5, 12), .5, 2.3, caps=False, tint=GREY)
# elevator tower between the conveyors
K.rbox('concrete', 9, 13, -41.5, -37.5, 0, 23, BEIGE); K.window('+u', -39.5, 19, 1.2, 1.4, 13); K.frame(14, 19, -42, -37, [0, 5.5, 11, 16.5, 21.5], 2, 2, .5, .2, 'steel', GREY, brace=YEL, bw=.16)
# ───────── storage shed (own direction)
SH = Frame((-47, 288, 0), ang=math.atan2(98, -89)); zone('shed', SH); SL, SW = 132, 27; EV = 12.6; ns = 12  # x along, y towards road is +
def ridge(a): e = np.clip(min(a, SL - a) / 24, 0, 1); return .45 + .55 * (e * (2 - e))
for i in range(ns + 1):
    a = SL * i / ns
    for b in (1.2, -SW + 1.2):
        K.rbox('steel', a - .35, a + .35, b - .35, b + .35, 2, EV, GREY); K.rbox('concrete', a - 1.2, a + 1.2, b - 1.2, b + 1.2, 0, 3.0, ch=.1)
    ys = np.linspace(2.6, -SW - .2, 15); rz = lambda y: EV + .5 + 5.4 * (1 - ((y - (2.6 - SW - .2) / 2) / ((SW + 2.8) / 2)) ** 2) ** .8 if abs((y - (2.6 - SW - .2) / 2) / ((SW + 2.8) / 2)) < 1 else EV + .5
    if i % 1 == 0:
        rg = lambda y: EV + .5 + (rz(y) - EV - .5) * ridge(a); [K.beam((a, p, rg(p) - .3), (a, q, rg(q) - .3), .2, GREY) for p, q in zip(ys[:-1], ys[1:])]
        K.beam((a, 1.2, EV), (a, -SW + 1.2, EV), .26, GREY)
        for y in ys[2:-2:2]: K.beam((a, y, EV), (a, y, rg(y) - .35), .12, GREY)
yy = np.linspace(2.6, -SW - .2, 25)
zf = lambda a, y: EV + .5 + (rz(float(np.clip(y, -SW - .19, 2.59))) - EV - .5) * ridge(np.clip(a, 0, SL))
def rn(a, y): n = np.array([-(zf(a + .5, y) - zf(a - .5, y)), -(zf(a, y + .5) - zf(a, y - .5)), 1.0]); return n / np.linalg.norm(n)
for i in range(44):
    a0, a1 = -2.5 + (SL + 5) * i / 44, -2.5 + (SL + 5) * (i + 1) / 44; f = lambda a, y: (a, y, EV + .5 + (rz(y) - EV - .5) * ridge(np.clip(a, 0, SL)))
    for p, q in zip(yy[:-1], yy[1:]): P = [f(a0, p), f(a0, q), f(a1, q), f(a1, p)]; K.poly('clad', P, ROOF, [rn(*c) for c in ((a0, p), (a0, q), (a1, q), (a1, p))], uv=[(P[k][0], P[k][1]) for k in range(4)]); K.poly('clad', P[::-1], GREY, uv=[(P[k][0], P[k][1]) for k in (3, 2, 1, 0)])
for y in (2.6, -SW - .2): K.rbox('steel', -2.5, SL + 2.5, y - .12, y + .12, EV + .1, EV + .75, YEL)
for a in (-2.5, SL + 2.5): K.rbox('steel', a - .12, a + .12, -SW - .2, 2.6, EV + .1, EV + .75, YEL)
for y in (1.2, -SW + 1.2):  # long side truss
    for z in (EV - 2.2, EV): K.beam((0, y, z), (SL, y, z), .22, YEL if z < EV else GREY)
    n = 66
    for i in range(n): f = i % 2; K.beam((SL * i / n, y, EV - 2.2 if f else EV), (SL * (i + 1) / n, y, EV if f else EV - 2.2), .13, GREY)
K.rbox('steel', 2, SL - 2, -13.8, -11.4, EV - 1.6, EV - 1.3, DARK); K.rails(2, SL - 2, -13.8, -11.4, EV - 1.3); K.box('steel', (58, -12.6, EV - .3), (6, 3.4, 1.8), YEL); K.box('steel', (24, -12.6, EV - .3), (5, 3.2, 1.8), YEL)
K.rbox('concrete', 0, SL, -SW + .8, -SW + 1.6, 0, 4.6)
def cone(c, r, h, sq=1.0, n=40, rings=9, seed=0, mat='gravel', tint=WHITE):
    g = np.random.default_rng(seed); ph = g.uniform(0, 7, 6); A = np.linspace(0, 2 * np.pi, n + 1); prev = None
    for j in range(rings + 1):
        t = j / rings; rr = r * t * (1 + .045 * np.sin(5 * A + ph[0]) * t + .03 * np.sin(11 * A + ph[1])); zz = c[2] + h * (1 - np.sqrt(t * t + .004) * .985) + .10 * np.sin(9 * A + ph[2] + 6 * t) * t * (1 - t) * 4
        ring = np.column_stack([c[0] + rr * np.cos(A), c[1] + rr * np.sin(A) * sq, zz]); ring[-1] = ring[0]
        if prev is not None:
            sl = h / r; Nn = np.column_stack([np.cos(A) * sl, np.sin(A) * sl / sq, np.ones_like(A)]); Nn /= np.linalg.norm(Nn, axis=1)[:, None]
            for k in range(n): K.poly(mat, [prev[k], ring[k], ring[k + 1], prev[k + 1]], tint, [Nn[k], Nn[k], Nn[k + 1], Nn[k + 1]], [(prev[k][0], prev[k][1]), (ring[k][0], ring[k][1]), (ring[k + 1][0], ring[k + 1][1]), (prev[k + 1][0], prev[k + 1][1])])
        prev = ring
for i, a in enumerate((11, 28, 46, 64, 82, 99, 116)): cone((a, -12.6 + .5 * math.sin(i * 2), 0), 12.5 + .8 * math.sin(i * 3), 9.6 + .7 * math.sin(i * 1.7), .98, seed=i, tint=[WHITE, (1.05, 1.03, 1), (.93, .92, .92)][i % 3])
# retaining wall and fence along the road
for a in range(0, 150, 3): K.rbox('concrete', a - 6, a - 3.05, 9.5, 10.3, -1, 1.7, (.8, .78, .75))
K.rail((-6, 9.9, 1.7), (143, 9.9, 1.7), tint=GREY)
# ───────── crusher on its pad
zone('crusher'); cu, cv, z0 = -153, -86, 13
K.frame(cu - 9, cu + 9, cv - 7, cv + 7, [z0, z0 + 5.4, z0 + 10.6, z0 + 15.4], 4, 3, .95, brace=GREY, bw=.24); K.bldg(cu - 6, cu + 6, cv - 5, cv + 7, z0 + 15.4, z0 + 24.5, trim=YEL); K.bldg(cu - 12, cu - 6, cv - 4, cv + 4, z0 + 15.4, z0 + 26.5); [K.window('+u', cv + b, z0 + 21.5, 1.5, 1.6, cu + 6) for b in (-2.4, .6, 3.6)]; [K.window('-v', cu + a, z0 + 21.5, 1.5, 1.6, cv - 5) for a in (-3.4, 0, 3.4)]
K.beam((cu - 5, cv - 4, z0 + 24.5), (cu - 5, cv - 4, z0 + 30), .4, YEL); K.beam((cu + 4, cv - 4, z0 + 24.5), (cu + 4, cv - 4, z0 + 30), .4, YEL); K.beam((cu - 6, cv - 4, z0 + 30), (cu + 5, cv - 4, z0 + 30), .5, YEL); K.rails(cu - 5.8, cu + 5.8, cv - 4.8, cv + 6.8, z0 + 25)
for a, r in ((-4.5, 2.2), (3.5, 2.2)): K.tube('steel', (cu + a, cv, z0 + 8.4), (cu + a, cv, z0 + 14.6), .7, r, caps=False, tint=GREY)
K.box('steel', (cu + 1, cv + .5, z0 + 6.8), (6, 5, 2.6), YEL); K.bldg(cu + 12, cu + 18, cv + 2, cv + 8, z0, z0 + 5, tint=BEIGE); K.window('+u', cv + 5, z0 + 3, 1.6, 1.4, cu + 18); K.window('-v', cu + 15, z0 + 3, 1.6, 1.4, cv + 2)
K.conveyor((cu - 44, cv - 4, z0 + 17.5), (cu - 9, cv, z0 + 11.4), legs=14, roof=False)
K.conveyor((cu + 8, cv + 2, z0 + 17.5), (-73, -44, 10.8), w=3.0, legs=15)
# junction tower
K.frame(-76, -67, -47.5, -39, [0, 6, 11, 16.2], 2, 2, .8, brace=GREY); K.bldg(-76.5, -67, -48, -39, 16.2, 21.5, trim=YEL); [K.window('-v', a, 19, 1.4, 1.3, -48) for a in (-74, -70)]; K.window('+u', -43.5, 19, 2, 1.3, -67)
K.conveyor((-67, -43, 15), (9.5, -39.6, 16.4), legs=16, first=.7); K.conveyor((13, -39.5, 20.4), (6, -9, 12.8), legs=12); K.conveyor((-50, -86, 3), (-72, -47, 11.5), legs=11, roof=False)
# ───────── cement mill building
zone('mill'); mu0, mu1, mv0, mv1 = 96, 113, -21, -9
for a in np.linspace(mu0 + .6, mu1 - .6, 4):
    for b in np.linspace(mv0 + .6, mv1 - .6, 3): K.rbox('concrete', a - .6, a + .6, b - .6, b + .6, 0, 7.4)
K.rbox('concrete', mu0, mu1, mv0, mv1, 3.7, 4.2); K.bldg(mu0, mu1, mv0, mv1, 7.4, 23.4, trim=YEL); K.rails(mu0 + .2, mu1 - .2, mv0 + .2, mv1 - .2, 23.9); K.rbox('steel', 99, 109, -18, -12, 4.2, 6.6, GREY); K.tube('steel', (99, -15, 2), (110, -15, 2), 1.6, tint=BLUEG)
for a in np.arange(mu0 + 3.4, mu1, 3.4): K.rbox('concrete', a - .08, a + .08, mv0 - .06, mv0, 7.6, 23.2, (.84, .82, .8), ch=0)
for b in np.arange(mv0 + 3, mv1, 3): K.rbox('concrete', mu1, mu1 + .06, b - .08, b + .08, 7.6, 23.2, (.84, .82, .8), ch=0)
for z in (12.8, 18.1): K.rbox('concrete', mu0 - .05, mu1 + .05, mv0 - .06, mv0, z - .07, z + .07, (.84, .82, .8), ch=0); K.rbox('concrete', mu1, mu1 + .06, mv0, mv1, z - .07, z + .07, (.84, .82, .8), ch=0)
K.frame(97.5, 102, -19.5, -15.5, [23.5, 28, 32.4], 2, 2, .55, tint=BEIGE); K.tube('steel', (99.7, -17.5, 24), (99.7, -17.5, 27.4), 1.2, tint=YEL); K.frame(103, 109, -15.5, -10, [23.5, 30], 2, 2, .8, rail=False); K.bldg(101.5, 109.5, -16, -9.5, 30, 37, tint=BEIGE); [K.window('-v', a, 34.6, 1.5, 1.1, -16) for a in (103.5, 106)]; K.window('+u', -12.6, 34.6, 1.8, 1.1, 109.5); K.tube('steel', (106, -13, 24.4), (106, -13, 30), .6, 2.2, caps=False, tint=LIGHT); K.bldg(102, 105, -14.5, -11.5, 37.2, 41, tint=BEIGE); K.pipe('steel', [(110.5, -12, 23.4), (110.5, -12, 33.5), (108, -12, 33.5)], .8, LIGHT, flange=3)
K.frame(105, 113, -7.6, -1, [0, 4.6, 9.2, 13], 2, 2, .7, brace=YEL, bw=.2); K.bldg(104.4, 113.4, -8.2, -.6, 13, 17.4, trim=YEL); [K.window('+u', b, 15.4, 1.3, 1.5, 113.4) for b in (-6.4, -3)]; [K.stair((106 if i % 2 else 112, -.2, z), (112 if i % 2 else 106, -.2, z + 4.5)) for i, z in enumerate((0, 4.6, 9.2))]
K.conveyor((112, -4, 14.2), (131, 13, 7.0), w=2.8, legs=8, first=.6)
K.bldg(87, 97, -33.5, -25, 0, 6.2, tint=BEIGE); K.window('+u', -31, 3.6, 1.2, 1.2, 97); K.rbox('steel', 97, 97.12, -28.6, -27, 0, 2.6, BLUEG); K.window('-v', 94, 3.6, 1.2, 1.2, -33.5); K.rbox('steel', 89, 91.4, -33.62, -33.5, 0, 2.8, BLUEG)
K.bldg(121.5, 129.5, -24, -18.5, 0, 3.6, tint=BEIGE); [K.window('+u', b, 2.1, 1.2, 1, 129.5) for b in (-22.6, -20)]; [K.window('-v', a, 2.1, 1.3, 1, -24) for a in (123.5, 127.4)]
# office
zone('office'); K.bldg(45, 62.5, -30, -13, 0, 7.6, tint=BEIGE); K.rbox('concrete', 44.6, 62.9, -31.4, -30, 3.7, 4.1, BEIGE); K.rail((44.7, -31.3, 4.1), (62.8, -31.3, 4.1))
for a in np.linspace(45.2, 62.2, 6): K.rbox('concrete', a - .22, a + .22, -31.3, -30.9, 0, 3.7, BEIGE, ch=0)
for z in (2, 5.8): [K.window('-v', a, z, 1.6, 1.7, -30) for a in (47.5, 51, 57.4, 60.6)]; [K.window('+u', b, z, 1.8, 1.3, 62.5) for b in (-27.6, -23, -18.6, -15.4)]
K.rbox('steel', 53.2, 55.4, -30.12, -30, 0, 2.7, DARK); K.rbox('steel', 53.2, 55.4, -30.12, -30, 4.1, 6.5, DARK); [K.rbox('steel', a, a + 1.6, b, b + 1.2, 7.7, 8.7, LIGHT) for a, b in ((48, -26), (52, -20), (58, -25), (57, -17))]; K.rbox('steel', 50, 54, -24, -21.4, 7.65, 7.95, DARK)
K.frame(71, 87, -70, -58, [0, 5], 4, 2, .5, .25, tint=BEIGE, rail=False); K.rbox('concrete', 71, 87, -58.4, -58, 0, 4.4, BEIGE); K.rbox('concrete', 70.8, 71.2, -70, -58, 0, 4.4, BEIGE)
# ───────── silos
zone('silos')
for a in (38, 50.5, 63, 75.5, 88, 100.5): K.silo(a, 40, 4.5, 30)
for a in (24, 37, 50, 63): K.silo(a, 54, 4.5, 34, (.93, .94, .96))
K.rbox('steel', 36, 103, 42.2, 44, 31.6, 31.8, GREY); K.rails(36, 103, 42.2, 44, 31.8); K.tube('steel', (36, 40, 33.2), (102, 40, 33.2), .5, tint=GREY); K.tube('steel', (24, 54, 37.4), (64, 54, 37.4), .5, tint=GREY)
for a in np.arange(44, 100, 12.5): K.rbox('steel', a - .5, a + .8, 38, 42, 0, 30, GREY) if False else K.beam((a + .2, 41, 0), (a + .2, 41, 31), .35, YEL); 
K.frame(106, 113, 36, 44, [0, 6, 11.5], 2, 2, .8, brace=GREY); K.bldg(105.5, 113.5, 35.5, 44.5, 11.5, 17, tint=BEIGE); K.rbox('concrete', 107, 110.4, 41, 44, 17, 31); K.window('+u', 42.5, 28, 1.2, 1.4, 110.4); K.conveyor((110, 40, 13.4), (136, 32, 11), legs=9, w=2.4); K.conveyor((85, 17, 9), (56, 47, 34.4), legs=12, w=2.4, first=.4)
for a in (47, 72, 97): K.rbox('concrete', a - 3, a + 3, 33.4, 35.4, 0, 3.4, BEIGE); K.window('-v', a, 2.1, 1.6, 1.2, 33.4)
# ───────── packing and dispatch
zone('packing'); K.rbox('concrete', 130, 154.5, 18.5, 32, 6.8, 15, BEIGE); K.bldg(130, 154.5, 18.5, 32, 14.6, 15.2, 'clad', ROOF, parapet=0); K.rbox('steel', 129.7, 154.8, 18.2, 32.3, 15.1, 15.5, YEL, skip='-z')
for a in np.linspace(130.5, 154, 6):
    for b in (19, 25.2, 31.5): K.rbox('concrete', a - .45, a + .45, b - .45, b + .45, 0, 7)
[K.window('-v', a, 8.4, 3.2, .9, 18.5, frame=DARK) for a in (133, 138, 143.4, 149)]; 
for z in (6.8, 10.8): K.rbox('concrete', 154.5, 156.6, 18.5, 32, z - .4, z); K.rails(154.7, 156.5, 18.6, 31.9, z)
for b in np.linspace(19, 31.6, 4): K.rbox('concrete', 156, 156.6, b - .3, b + .3, 0, 15)
[K.window('+u', b, z, 2.4, 2, 154.5) for b in (21.4, 25.2, 29) for z in (8.6, 12.6)]
K.bldg(136, 149, 24, 33, 15.2, 25.5, 'clad', BLUEG, parapet=.3, trim=LIGHT); [K.window('-v', a, z, 1.2, 1.9, 24) for a in (140, 143) for z in (18, 22)]; [K.window('+u', b, 22, 1.2, 1.6, 149) for b in (26, 30)]; K.rails(136.2, 148.8, 24.2, 32.8, 25.8, tint=GREY)
K.rbox('concrete', 121, 130, 16, 29, 0, 8.6, (1.02, 1.02, 1.05)); K.rbox('clad', 120.6, 130.4, 15.6, 29.4, 8.6, 9.0, BLUEG); [K.window('-v', a, 5.8, 1.2, 1.5, 16) for a in (122.6, 125.4, 128.2)]; K.rbox('steel', 124, 126.4, 15.88, 16, 0, 3, DARK)
K.rbox('clad', 121, 155, 4.5, 19, 6.2, 6.7, ROOF); K.rbox('steel', 120.8, 155.2, 4.3, 4.6, 6.0, 6.8, YEL); K.rbox('steel', 155, 155.25, 4.4, 19, 6.0, 6.8, YEL)
for a in np.linspace(122, 154, 5): [K.rbox('concrete', a - .4, a + .4, b - .4, b + .4, 0, 6.2) for b in (5.4, 12)]; K.beam((a, 4.8, 5.9), (a, 18.6, 5.9), .35, GREY)
K.rbox('concrete', 128, 154, 13.6, 18.4, 0, 1.25); [K.rbox('steel', a, a + 3.6, 11, 15, 2.6, 3.1, YEL) for a in (131, 138, 145)]; [K.beam((a + 1.8, 12.5, 3.1), (a + 1.8, 17, 6.4), .5, GREY) for a in (131, 138, 145)]
for i in range(26): a, b = 129.5 + (i % 13) * 1.9, 15.4 + (i // 13) * 1.8; [K.box('concrete', (a, b, 1.42 + .28 * k), (1.4, 1.1, .26), (1.5, 1.42, 1.25), ch=0) for k in range(2 + (i * 7) % 4)]
K.frame(157.5, 162, 20, 31, [0, 5, 10, 15], 2, 3, .45, .2, 'steel', YEL, brace=YEL, bw=.16); [K.tube('steel', (159.7, b, 5), (159.7, b, 9.6), 1.5, tint=GREY) for b in (23, 28)]
# ───────── solar field, on its plateau
zone('solar', WORLD); from layout import SOLAR; x0, x1, y0, y1 = SOLAR; ta = math.radians(24); M = rotax((1, 0, 0), ta)
for r, y in enumerate(np.arange(y0 + 5, y1 - 2, 11)):
    for x in np.arange(x0 + 7, x1 - 5, 12.6):
        if abs(x - 136) < 5: continue
        z = float(height(x, y)) + 2.0; K.box('solar', (x, y, z), (12.1, 5.0, .12), WHITE, M, ch=0, jit=.08); K.box('steel', (x, y, z - .12), (12.1, .16, .16), GREY, M, ch=0)
        for a in (-4, 4): K.beam((x + a, y, z - 2.6), (x + a, y, z), .16, GREY)
for x, y, w, dd, h in ((196, 497, 17, 11, 8.5), (224, 492, 22, 12, 7)):
    z = float(height(x, y)); K.bldg(x - w / 2, x + w / 2, y - dd / 2, y + dd / 2, z - 3, z + h, tint=BEIGE); [K.window('-v', x - w / 2 + 2.6 + i * 4, z + h - 2, 2, 1.1, y - dd / 2) for i in range(int(w // 4))]; [K.rbox('steel', x + a - 1.3, x + a + 1.3, y - dd / 2 - .1, y - dd / 2, z, z + 3.2, DARK) for a in (-w / 4, w / 4)]
# ───────── lamps, planters, bollards
zone('yard')
for a, b, g in ((20, -48, 1), (45, -46, 1), (70, -46, 1), (94, -44, 1), (118, -34, 1), (134, -12, 1), (118, 8, 2), (96, 24, 2), (68, 26, 2), (40, 26, 2), (-10, -52, 1), (-45, -52, 1), (152, 0, 1)): K.lamp(a, b, 9, g * 1.57)
ISL = ((40, 62, -44, -36), (66, 84, -46, -37), (100, 118, -42, -35), (18, 34, -30, -22), (112, 128, 47, 55))
for a, b, c, d in ISL:
    K.rbox('concrete', a, b, c, d, -.2, .28, LIGHT, ch=.06); K.rbox('gravel', a + .35, b - .35, c + .35, d - .35, 0, .36, (.42, .52, .24), ch=0)
    for i in range(int((b - a) * (d - c) / 9)): K.extra.append((*PLANT((RNG.uniform(a + 1, b - 1), RNG.uniform(c + 1, d - 1), .3)), RNG.uniform(.9, 2.6), 2))
# ───────── vehicles (each at its own origin, front = +x)
def wheels(xs, w, r=.52):
    for x in xs:
        for y in (-1, 1): K.tube('steel', (x, y * w - .17, r), (x, y * w + .17, r), r, n=18, tint=(.10, .10, .11)); K.tube('steel', (x, y * w - .19, r), (x, y * w + .19, r), r * .5, n=12, tint=LIGHT)
def cab(x, col, h=3.1): K.box('steel', (x, 0, 1.0 + h / 2 - .4), (2.0, 2.4, h - .5), col, ch=.14); K.box('glass', (x + .98, 0, 2.55), (.12, 2.1, .95), ch=0); [K.box('glass', (x + .15, y, 2.5), (1.1, .08, .8), ch=0) for y in (-1.19, 1.19)]; K.box('steel', (x + 1.0, 0, 1.15), (.16, 2.3, .5), DARK, ch=0)
RED = (1.5, .10, .07); 
zone('veh', Frame()); K.grp = 'cargo'; cab(4.6, RED); K.box('steel', (0, 0, .95), (10.6, .9, .28), DARK, ch=0); K.box('clad', (-1.2, 0, 2.55), (8.6, 2.5, 2.7), LIGHT, ch=.05); wheels((4.3, 1.4, -3, -4.2), 1.05)
K.grp = 'tanker'; cab(4.6, (2.0, 1.95, 1.9)); K.box('steel', (0, 0, .95), (10.6, .9, .28), DARK, ch=0); K.tube('steel', (-5.2, 0, 2.35), (3, 0, 2.35), 1.28, n=28, tint=(1.7, 1.66, 1.58)); K.tube('steel', (3, 0, 2.35), (3.3, 0, 2.35), 1.28, .8, n=28, tint=LIGHT); K.tube('steel', (-5.6, 0, 2.35), (-5.2, 0, 2.35), .8, 1.28, n=28, tint=LIGHT); [K.tube('steel', (x, 0, 3.6), (x, 0, 3.85), .35, tint=GREY) for x in (-3.5, -1, 1.5)]; wheels((4.3, 1.2, -3, -4.2), 1.05)
K.grp = 'dump'; cab(3.3, YEL); K.box('steel', (-.4, 0, 1.05), (8.4, 1, .3), DARK, ch=0); K.box('steel', (-1.2, 0, 1.6), (5.6, 2.5, .2), YEL, ch=0); [K.box('steel', (-1.2, y, 2.3), (5.6, .12, 1.4), YEL, ch=0) for y in (-1.2, 1.2)]; [K.box('steel', (x, 0, 2.3), (.12, 2.5, 1.4), YEL, ch=0) for x in (-4, 1.6)]; cone((-1.2, 0, 2.3), 2.4, 1.1, .5, 20, 4, 3); wheels((3, -1.6, -2.9), 1.05, .58)
K.grp = 'digger'; BLK = (.13, .13, .14)
for y in (-1.3, 1.3):
    for x in (-1.75, 1.75): K.tube('steel', (x, y - .32, .52), (x, y + .32, .52), .52, n=16, tint=BLK)
    K.rbox('steel', -1.75, 1.75, y - .32, y + .32, .94, 1.04, BLK, ch=0); K.rbox('steel', -1.75, 1.75, y - .32, y + .32, .0, .1, BLK, ch=0); K.rbox('steel', -1.6, 1.6, y - .2, y + .2, .2, .86, YEL, ch=0); [K.tube('steel', (x, y - .3, .28), (x, y + .3, .28), .17, n=10, tint=GREY) for x in (-1.1, -.55, 0, .55, 1.1)]
K.rbox('steel', -1.2, 1.2, -1.1, 1.1, .5, .95, BLK); K.tube('steel', (0, 0, .9), (0, 0, 1.2), .85, n=20, tint=GREY); K.grp = 'digtop'; K.rbox('steel', -2.1, 1.5, -1.3, 1.3, 1.2, 1.5, BLK)
K.rbox('steel', -2.0, .1, -1.28, .45, 1.5, 2.35, YEL, ch=.1); K.rbox('steel', -2.6, -1.7, -1.3, 1.3, 1.35, 2.55, YEL, ch=.22); K.rbox('steel', -1.7, -.2, .45, 1.28, 1.5, 2.2, YEL, ch=.08); K.tube('steel', (-1.5, -.8, 2.4), (-1.5, -.8, 2.95), .08, tint=BLK); K.rbox('steel', -1.3, -.5, -1.0, 0, 2.35, 2.45, BLK, ch=0)
for x in (-.1, 1.35):
    for y in (.38, 1.22): K.beam((x, y, 1.5), (x * .9 + .06, y, 3.05), .1, YEL)
K.rbox('glass', -.04, 1.28, .42, 1.18, 1.95, 2.95, ch=0); K.rbox('steel', -.08, 1.36, .36, 1.24, 1.5, 1.98, YEL, ch=.04); K.rbox('steel', -.1, 1.34, .34, 1.26, 3.0, 3.14, YEL, ch=.04)
def plate(P, w, h0, h1, y=-.35):  # tapered welded arm through points
    P = [np.array(p, float) for p in P]; n = len(P)
    for i in range(n - 1): a, b = P[i], P[i + 1]; ha, hb = [h0 + (h1 - h0) * k / (n - 1) for k in (i, i + 1)]; d = b - a; L = np.linalg.norm(d); t = d / L; q = np.array([-t[2], 0, t[1] if False else t[0]]); q = np.array([-t[2], 0, t[0]]); c = [a + q * ha, a - q * ha, b - q * hb, b + q * hb]; o = np.array([0, w / 2, 0]); K.poly('steel', [c[0] - o, c[1] - o, c[2] - o, c[3] - o], YEL); K.poly('steel', [c[3] + o, c[2] + o, c[1] + o, c[0] + o], YEL); K.poly('steel', [c[0] - o, c[3] - o, c[3] + o, c[0] + o], YEL); K.poly('steel', [c[1] + o, c[2] + o, c[2] - o, c[1] - o], YEL)
yb = -.35; plate([(.9, yb, 1.75), (1.9, yb, 3.35), (2.9, yb, 4.2), (4.0, yb, 4.5), (5.4, yb, 4.35)], .42, .42, .24); plate([(4.9, yb, 4.95), (5.4, yb, 4.35), (6.2, yb, 2.9), (6.55, yb, 1.75)], .34, .30, .17)
for a, b in (((1.35, yb, 1.7), (2.8, yb, 3.7)), ((3.2, yb, 4.75), (4.95, yb, 5.0)), ((5.75, yb, 4.35), (6.55, yb, 2.55))): m = [a[k] + (b[k] - a[k]) * .58 for k in range(3)]; K.tube('steel', a, m, .12, n=10, tint=YEL); K.tube('steel', m, b, .065, n=8, tint=LIGHT)
A = np.linspace(-1.9, .75, 7); R0 = .72; C0 = np.array([6.15, yb, 1.15]); prv = None  # curved bucket
for t in A:
    p = C0 + np.array([math.cos(t) * R0, 0, math.sin(t) * R0]); 
    if prv is not None: o = np.array([0, .6, 0]); K.poly('steel', [prv - o, p - o, p + o, prv + o][::-1], GREY); K.poly('steel', [prv - o, p - o, p + o, prv + o], BLK); [K.poly('steel', ([C0 + s_ * o, prv + s_ * o, p + s_ * o] if s_ < 0 else [C0 + s_ * o, p + s_ * o, prv + s_ * o]), GREY) for s_ in (-1, 1)]
    prv = p
for k in range(5): p = C0 + np.array([math.cos(-1.9) * R0, -.5 + k * .25, math.sin(-1.9) * R0]); K.beam(p, p + np.array([-.28, 0, .02]), .09, LIGHT)
MOV = ('cargo', 'tanker', 'dump', 'digger')
def summary(): return {f'{z}/{g}': sum(len(L[0]) for (a, b, m), L in K.parts.items() if (a, b) == (z, g)) for z, g in sorted({(a, b) for a, b, _ in K.parts})}
if __name__ == '__main__': S = summary(); print(S, 'total', sum(S.values()))
