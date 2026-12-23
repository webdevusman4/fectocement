"""Bakes sky light and bounced sun light (Blender Cycles), then writes the plant as GLB.
Every polygon gets its own block of texels and is sampled at texel centres, so there are no seams or leaks."""
import sys, os, time, json, struct, math; import numpy as np
from PIL import Image
import plant as PL; from kit import MATS, TILE; from layout import *
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = HERE + '/../public/plant-3d'; B = HERE + '/build'; t0 = time.time(); log = lambda *a: print(round(time.time() - t0, 1), *a, flush=True)
SPP = int(os.environ.get('SPP', 24)); ALB = dict(concrete=(.44, .385, .31), clad=(.42, .375, .315), steel=(.27, .255, .23), shell=(.36, .145, .09), gravel=(.38, .33, .26), glass=(.02, .02, .03), solar=(.01, .015, .04))
K = PL.K; KO = np.array(PL.KILN['origin']); Rk = PL.PLANT.m @ PL.rotax((0, 1, 0), PL.KILN['slope'])
S, R = [], []     # static polygons, and everything else
for (z, g, m), L in K.parts.items():
    P, N, T, C = [np.array(a, 'f8') for a in L[:4]]; pid = np.array(L[4]); (S if g == 'b' else R).append(dict(z=z, g=g, m=m, P=P, N=N, T=T, C=C, pid=pid))
P = np.concatenate([d['P'] for d in S]); pid = np.concatenate([d['pid'] for d in S]); COL = np.concatenate([d['C'][:, 0] * np.array(ALB[d['m']]) for d in S]); nt = len(P); st_ = np.flatnonzero(np.r_[True, pid[1:] != pid[:-1]]); cnt = np.diff(np.r_[st_, nt]); log('tris', nt, 'polys', len(st_))
# local 2D box of every polygon
poly = np.repeat(np.arange(len(st_)), cnt); e = P[st_, 1] - P[st_, 0]; e2 = P[st_, 2] - P[st_, 1]; ax = np.where((np.linalg.norm(e, axis=1) >= np.linalg.norm(e2, axis=1))[:, None], e, e2); ax /= np.linalg.norm(ax, axis=1)[:, None] + 1e-12; nn = np.cross(P[st_, 1] - P[st_, 0], P[st_, 2] - P[st_, 0]); nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-12; ay = np.cross(nn, ax)
q = np.dstack([np.einsum('ijk,ik->ij', P, ax[poly]), np.einsum('ijk,ik->ij', P, ay[poly])]); lo = np.full((len(st_), 2), 1e9); hi = -lo; [np.minimum.at(lo, poly, q[:, k]) for k in range(3)]; [np.maximum.at(hi, poly, q[:, k]) for k in range(3)]; sz = np.maximum(hi - lo, 1e-6); f = (q - lo[poly][:, None]) / sz[poly][:, None]
big = (sz.min(1) > .55) & (sz.prod(1) > 2.2); log('large polygons', big.sum(), 'area', round(sz[big].prod(1).sum()))
def pack(wh, W, pad):
    o = np.argsort(-wh[:, 1], kind='stable'); pos = np.zeros_like(wh); x = y = rowh = 0
    for i in o:
        w, h = wh[i] + 2 * pad
        if x + w > W: x = 0; y += rowh; rowh = 0
        if rowh == 0: rowh = h
        pos[i] = (x + pad, y + pad); x += w
    return pos, y + rowh
RES = 2048
for den in np.arange(9, 1, -.25):
    wh = np.clip(np.ceil(sz * den), 2, 420).astype(int); pos, H = pack(wh[big], RES, 1)
    if H <= RES: break
log('texels per metre', den, 'height', H); whS = np.clip(np.ceil(sz[~big] * .7), 2, 8).astype(int); posS, HS = pack(whS, 1024, 0); log('small atlas height', HS); HS = int(2 ** math.ceil(math.log2(HS)))
WH = np.zeros((len(st_), 2), int); PO = WH.copy(); WH[big] = wh[big]; PO[big] = pos; WH[~big] = whS; PO[~big] = posS
bt = big[poly]; res = np.where(bt[:, None], [[RES, RES]], [[1024, HS]]).astype(float); uvb = (PO[poly][:, None] + f * WH[poly][:, None]) / res[:, None]; uvr = (PO[poly][:, None] + .5 + f * (WH[poly][:, None] - 1)) / res[:, None]   # bake / render coordinates, origin top-left
import bpy
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def mesh(name, P, col, uv=None):
    me = bpy.data.meshes.new(name); n = len(P); me.vertices.add(3 * n); me.vertices.foreach_set('co', P.astype('f4').ravel()); me.loops.add(3 * n); me.loops.foreach_set('vertex_index', np.arange(3 * n, dtype='i4')); me.polygons.add(n); me.polygons.foreach_set('loop_start', np.arange(0, 3 * n, 3, dtype='i4')); me.update(calc_edges=True)
    a = me.attributes.new('Col', 'FLOAT_COLOR', 'FACE'); a.data.foreach_set('color', np.column_stack([np.clip(col, 0, .85), np.ones(n)]).astype('f4').ravel())
    if uv is not None: u = me.uv_layers.new(name='B'); uv = uv.copy(); uv[..., 1] = 1 - uv[..., 1]; u.data.foreach_set('uv', uv.astype('f4').ravel())
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); at = t.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'Col'; d = t.nodes.new('ShaderNodeBsdfDiffuse'); ou = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(at.outputs['Color'], d.inputs[0]); t.links.new(d.outputs[0], ou.inputs[0]); me.materials.append(m); return o
oL = mesh('large', P[bt], COL[bt], uvb[bt]); oS = mesh('small', P[~bt], COL[~bt], uvb[~bt])
X = np.concatenate([d['P'] @ Rk.T + KO if d['g'] == 'shell' else d['P'] for d in R if d['g'] in ('shell',)]); mesh('shell', X, np.repeat([ALB['shell']], len(X), 0))
GB = (-250, 210, 170, 540); gx = np.linspace(GB[0], GB[1], 231); gy = np.linspace(GB[2], GB[3], 186); xx, yy = np.meshgrid(gx, gy); zz = height(xx, yy); V_ = np.dstack([xx, yy, zz]); a, b, c, d = V_[:-1, :-1], V_[:-1, 1:], V_[1:, 1:], V_[1:, :-1]; GP = np.concatenate([np.stack([a, b, c], 2).reshape(-1, 3, 3), np.stack([a, c, d], 2).reshape(-1, 3, 3)]); GU = np.dstack([(GP[..., 0] - GB[0]) / (GB[1] - GB[0]), (GP[..., 1] - GB[2]) / (GB[3] - GB[2])]); oG = mesh('ground', GP, np.repeat([(.36, .28, .20)], len(GP), 0), GU)
sun = bpy.data.lights.new('sun', 'SUN'); sun.angle = math.radians(.8); sun.color = (1, .74, .46); so = bpy.data.objects.new('sun', sun); sc.collection.objects.link(so); so.rotation_euler = Vector(-SUN).to_track_quat('-Z', 'Y').to_euler()
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt_ = w.node_tree; bg = nt_.nodes.get('Background') or nt_.nodes.new('ShaderNodeBackground'); geo = nt_.nodes.new('ShaderNodeTexCoord'); sep = nt_.nodes.new('ShaderNodeSeparateXYZ'); ramp = nt_.nodes.new('ShaderNodeValToRGB'); nt_.links.new(geo.outputs['Generated'], sep.inputs[0]); nt_.links.new(sep.outputs['Z'], ramp.inputs[0]); nt_.links.new(ramp.outputs[0], bg.inputs[0])
e = ramp.color_ramp.elements; e[0].position = 0; e[0].color = (1, .66, .40, 1); e[1].position = .75; e[1].color = (.22, .34, .56, 1); x = e.new(.16); x.color = (.86, .66, .52, 1); x = e.new(.38); x.color = (.45, .52, .62, 1)
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 3; sc.cycles.diffuse_bounces = 3; sc.render.bake.margin = 0; sc.view_settings.view_transform = 'Raw'
def bake(o, W, H, spp):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; acc = 0; sc.cycles.samples = spp
    for sky, sn, flt in ((.95, 0, {'DIRECT', 'INDIRECT'}), (0, 4.2, {'INDIRECT'})):
        im = bpy.data.images.new('i', W, H, float_buffer=True, alpha=True); im.generated_color = (0, 0, 0, 0); t = o.data.materials[0].node_tree; n = t.nodes.new('ShaderNodeTexImage'); n.image = im; t.nodes.active = n; bg.inputs[1].default_value = sky; sun.energy = sn; bpy.ops.object.bake(type='DIFFUSE', pass_filter=flt, margin=0); a = np.empty(W * H * 4, 'f4'); im.pixels.foreach_get(a); a = a.reshape(H, W, 4)[::-1]; acc = acc + a; t.nodes.remove(n); bpy.data.images.remove(im); log(o.name, 'pass', sky, sn)
    return acc[..., :3], acc[..., 3] > .5
if 'geo' not in sys.argv:
    which = [a for a in sys.argv[1:] if a in ('large', 'small', 'ground')] or ['small', 'ground', 'large']
    for k in which:
        if k == 'small': a, m = bake(oS, 1024, HS, SPP)
        elif k == 'ground': a, m = bake(oG, 1024, 824, SPP)
        else: a, m = bake(oL, RES, RES, SPP)
        np.savez(f'{B}/bake_{k}.npz', a=a.astype('f2'), m=m); log(k, 'mean', a[m].mean(0), 'covered', m.mean())
