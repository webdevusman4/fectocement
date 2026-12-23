"""Turns the bake into a light map + per-corner light, and writes plant.glb (then compressed with gltf-transform)."""
import re, runpy, sys
src = open(__file__.replace('export.py', 'bake.py')).read().split('import bpy')[0]; exec(compile(src, 'bake.py', 'exec'))
from scipy import ndimage as ndi
srgb8 = lambda a: (np.clip(np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-6) ** (1 / 2.4) - .055), 0, 1) * 255 + .5).astype('u1')
SC = 1.5
def load(k): z = np.load(f'{B}/bake_{k}.npz'); return z['a'].astype('f4'), z['m']
A, M = load('large'); As, Ms = load('small'); G_, Mg = load('ground')
def clean(a, m, sig):
    """fill unbaked texels, soften noise, inside one block only"""
    if not m.any(): return np.full_like(a, .2)
    if not m.all(): idx = ndi.distance_transform_edt(~m, return_distances=False, return_indices=True); a = a[tuple(idx)]
    return ndi.gaussian_filter(a, (min(sig, a.shape[0] / 6), min(sig, a.shape[1] / 6), 0), mode='nearest') if sig else a
Lm = np.zeros_like(A)
for i in np.flatnonzero(big):
    (x, y), (w_, h_) = PO[i], WH[i]; a = clean(A[y:y + h_, x:x + w_], M[y:y + h_, x:x + w_], 1.1); Lm[y - 1:y + h_ + 1, x - 1:x + w_ + 1] = np.pad(a, ((1, 1), (1, 1), (0, 0)), 'edge')
Image.fromarray(srgb8(Lm / SC)).save(OUT + '/light.webp', quality=90, method=6)
g = clean(G_, Mg, 1.0); Image.fromarray(srgb8(g / SC)).save(OUT + '/ground_l.webp', quality=88, method=6); log('maps', os.path.getsize(OUT + '/light.webp') // 1024, os.path.getsize(OUT + '/ground_l.webp') // 1024)
for i in np.flatnonzero(~big): (x, y), (w_, h_) = PO[i], WH[i]; As[y:y + h_, x:x + w_] = clean(As[y:y + h_, x:x + w_], Ms[y:y + h_, x:x + w_], 0)
px = np.clip(np.round(uvr * res[:, None] - .5).astype(int), 0, None); amb = As[np.minimum(px[..., 1], HS - 1), np.minimum(px[..., 0], 1023)]
def skyamb(n): t = n[..., 2:3]; return (np.array([.20, .175, .15]) * (1 - t) / 2 + np.array([.47, .46, .47]) * (1 + t) / 2) * .8
UV1 = np.concatenate([uvr]); sizes = np.cumsum([0] + [len(d['P']) for d in S])
# ───── GLB writer
buf = bytearray(); acc, views, meshes, nodes, mats = [], [], [], [], {}
def add(a, ct, ty, norm=False, target=34962):
    global buf
    while len(buf) % 4: buf += b'\0'
    views.append(dict(buffer=0, byteOffset=len(buf), byteLength=a.nbytes, target=target)); buf += a.tobytes(); d = dict(bufferView=len(views) - 1, componentType=ct, count=len(a), type=ty)
    if norm: d['normalized'] = True
    if ty == 'VEC3' and ct == 5126: d['min'] = [float(v) for v in a.min(0)]; d['max'] = [float(v) for v in a.max(0)]
    acc.append(d); return len(acc) - 1
def emit(name, m, P, N, T, C, amb=None, uv1=None):
    y = lambda a: np.stack([a[..., 0], a[..., 2], -a[..., 1]], -1).reshape(-1, 3); p = y(P).astype('f4'); n = y(N); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; t = T.reshape(-1, 2).astype('f4').copy(); t[:, 1] *= -1; c = np.clip(np.where(C <= 0, 0, C / 2.1), 0, 1).reshape(-1, 3) ** (1 / 2.2)
    cols = [np.round(p, 4), np.round(n, 3).astype('f4'), np.round(t, 4), np.round(c * 255).astype('f4')]
    if amb is not None: cols.append(srgb8(amb.reshape(-1, 3) / SC).astype('f4'))
    if uv1 is not None: cols.append(np.round(uv1.reshape(-1, 2), 6).astype('f4'))
    D = np.column_stack(cols).astype('f4'); u, inv = np.unique(D, axis=0, return_inverse=True); at = dict(POSITION=add(u[:, :3].copy(), 5126, 'VEC3'), NORMAL=add(u[:, 3:6].copy(), 5126, 'VEC3'), TEXCOORD_0=add(u[:, 6:8].copy(), 5126, 'VEC2')); one = np.full((len(u), 1), 255, 'u1'); at['COLOR_0'] = add(np.hstack([u[:, 8:11].astype('u1'), one]), 5121, 'VEC4', True); k = 11
    if amb is not None: at['_AMB'] = add(np.hstack([u[:, k:k + 3].astype('u1'), one]), 5121, 'VEC4', True); k += 3
    if uv1 is not None: at['TEXCOORD_1'] = add(u[:, k:k + 2].copy(), 5126, 'VEC2')
    ix = add(inv.astype('u4').ravel(), 5125, 'SCALAR', target=34963); mi = mats.setdefault(name.split('|')[2], len(mats)); meshes.append(dict(name=name, primitives=[dict(attributes=at, indices=ix, material=mi)])); nodes.append(dict(mesh=len(meshes) - 1, name=name)); return len(u)
tv = 0
for i, d in enumerate(S):
    a, b = sizes[i], sizes[i + 1]; bb = bt[a:b]
    if bb.any(): tv += emit(f"{d['z']}|L|{d['m']}", d['m'], d['P'][bb], d['N'][bb], d['T'][bb], d['C'][bb], uv1=uvr[a:b][bb])
    if (~bb).any(): tv += emit(f"{d['z']}|S|{d['m']}", d['m'], d['P'][~bb], d['N'][~bb], d['T'][~bb], d['C'][~bb], amb=amb[a:b][~bb])
for d in R: tv += emit(f"{d['z']}|{d['g']}|{d['m']}", d['m'], d['P'], d['N'], d['T'], d['C'], amb=skyamb(d['N']) if d['g'] == 'r' else None)
js = dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=list(range(len(nodes))))], nodes=nodes, meshes=meshes, materials=[dict(name=k) for k in mats], accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(buf))]); j = json.dumps(js).encode(); j += b' ' * (-len(j) % 4); buf += b'\0' * (-len(buf) % 4)
open(B + '/raw.glb', 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(buf)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(buf), b'BIN\0') + bytes(buf)); log('vertices', tv, 'meshes', len(meshes), 'raw MB', len(buf) // 2 ** 20)
# belts, kiln, plants in planters
J = {}; y3 = lambda p: [round(float(p[0]), 3), round(float(p[2]), 3), round(-float(p[1]), 3)]; J['belts'] = [[y3(a), y3(b), w_] for a, b, w_ in K.belts]; J['kiln'] = dict(origin=y3(KO), slope=PL.KILN['slope'], dir=y3((U[0], U[1], 0))); J['extra'] = [[*y3(p[:3]), round(p[3], 2), p[4]] for p in K.extra]; J['ground'] = [-250, 210, 170, 540]; J['uv'] = [[float(O[0]), float(O[1])], [float(U[0]), float(U[1])], [float(V[0]), float(V[1])]]; J['branch'] = [[round(float(a), 2) for a in p] for p in catmull(BRANCH, 8)]; json.dump(J, open(OUT + '/plant.json', 'w'))
