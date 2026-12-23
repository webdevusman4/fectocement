"""python3 joins.py [1080|720]   checks the encoded website clips: length, and how well the last frame of each clip matches the first of the next"""
import subprocess as sp, sys, os, numpy as np
from concurrent.futures import ThreadPoolExecutor as Pool
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'public', 'plant-tour', 'video', sys.argv[1] if len(sys.argv) > 1 else '1080'); ids = 'crusher stacker-reclaimer raw-grinding kiln cement-mill packing power'.split(); W, H = 640, 360
def ends(n):
    raw = lambda a: np.frombuffer(sp.run(['ffmpeg', '-loglevel', 'error', *a, '-vf', f'scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout, 'u1'); f = f'{D}/{n}.mp4'; a = raw(['-i', f, '-frames:v', '1']); z = raw(['-sseof', '-0.2', '-i', f])
    c = int(sp.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=nb_frames', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout); return a.astype(float), z[-W * H:].astype(float), c, os.path.getsize(f)
names = ['overview-loop'] + [f'{i}-{k}' for i in ids for k in ('in', 'loop', 'out')]; E = dict(zip(names, Pool(3).map(ends, names))); d = lambda a, b: abs(a - b).mean(); o = E['overview-loop']; bad = 0
for i in ids:
    a, l, z = (E[f'{i}-{k}'] for k in ('in', 'loop', 'out')); r = dict(plant_in=d(o[0], a[0]), in_loop=d(a[1], l[0]), loop_loop=d(l[1], l[0]), loop_out=d(l[0], z[0]), out_plant=d(z[1], o[0])); ok = max(r.values()) < 3.5 and (a[2], l[2], z[2]) == (96, 360, 84); bad += not ok
    print(f'{i:18}', 'OK ' if ok else 'BAD', ' '.join(f'{k} {v:.2f}' for k, v in r.items()), '| MB', ' '.join(f'{x[3] / 1e6:.1f}' for x in (a, l, z)))
print('overview-loop', o[2], 'frames', f'{o[3] / 1e6:.1f} MB', '| total MB', round(sum(x[3] for x in E.values()) / 1e6, 1), '| problems', bad)
