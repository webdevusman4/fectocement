"""One self-contained HTML file for sharing a preview: python pack.py out.html"""
import base64, json, os, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'public', 'plant-3d'); T = dict(webp='image/webp', glb='model/gltf-binary', bin='application/octet-stream', json='application/json', svg='image/svg+xml', woff2='font/woff2')
uri = lambda f: f"data:{T[f.rsplit('.', 1)[1]]};base64," + base64.b64encode(open(f'{R}/{f}', 'rb').read()).decode()
h = open(R + '/index.html').read(); js = open(R + '/plant.js').read().replace('</script', '<\\/script'); A = {f: uri(f) for f in sorted(os.listdir(R)) if f.rsplit('.', 1)[1] in ('webp', 'glb', 'bin', 'json')}
h = h.replace('url(inter.woff2)', f"url({uri('inter.woff2')})").replace('src="fecto-logo.svg"', f'src="{uri("fecto-logo.svg")}"').replace('<!--ASSETS-->', '<script>window.PLANT_ASSETS=' + json.dumps(A) + '</script>').replace('<script type="module" src="plant.js"></script>', '<script type="module">' + js + '</script>')
open(sys.argv[1], 'w').write(h); print(round(len(h) / 1e6, 1), 'MB')
