import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { STAGES } from './stages.js';

const q = new URLSearchParams(location.search), STILL = q.has('still');
const url = (f) => (window.PLANT_ASSETS && window.PLANT_ASSETS[f]) || (window.PLANT_BASE || './') + f;
const $ = (s) => document.querySelector(s), $$ = (s) => [...document.querySelectorAll(s)];
const lerp = (a, b, t) => a + (b - a) * t, clamp = (v, a, b) => Math.max(a, Math.min(b, v)), RAD = Math.PI / 180;
const LOOP = 12;                                // seconds. every moving thing repeats after this, so clips loop without a jump
const PI_SC = Math.PI * 1.5;                    // light maps are stored divided by 1.5

/* ───────── shared shader code ───────── */
const SKY = `
vec3 ramp(float z){ vec3 a=vec3(1.,.66,.40),b=vec3(.86,.66,.52),c=vec3(.45,.52,.62),e=vec3(.22,.34,.56);
  return z<.16?mix(a,b,max(z,0.)/.16):z<.38?mix(b,c,(z-.16)/.22):mix(c,e,clamp((z-.38)/.37,0.,1.)); }`;
// aerial haze, mixed in linear light before tone mapping so hills fade into the real sky colour
THREE.ShaderChunk.fog_fragment = '';
THREE.ShaderChunk.tonemapping_fragment = `
#ifdef USE_FOG
  float fgA = 1. - exp( - max( vFogDepth - 420., 0. ) * fogDensity );
  gl_FragColor.rgb = mix( gl_FragColor.rgb, mix( vec3(.215,.150,.145), fogColor, smoothstep( .30, .92, fgA ) ), fgA );
#endif
` + THREE.ShaderChunk.tonemapping_fragment;

const U = { time: { value: 0 }, gl: { value: null }, gb: { value: new THREE.Vector4() }, tN: { value: null }, tL: { value: null }, rock: { value: null }, rockN: { value: null }, yard: { value: null }, yardN: { value: null }, pf: { value: new THREE.Vector4() } };
const GROUND_AMB = `uniform sampler2D gAmbT; uniform vec4 gb; vec4 groundAmb(vec3 p){ vec2 u=(vec2(p.x,-p.z)-gb.xz)/(gb.yw-gb.xz); vec2 e=smoothstep(vec2(0.),vec2(.05),u)*smoothstep(vec2(0.),vec2(.05),1.-u); return vec4(texture2D(gAmbT,clamp(u,0.,1.)).rgb*1.5,e.x*e.y); }`;
/* path: L = light map, S = light per corner, H = open sky (moving things), G = ground light map */
function patch(m, path, { refl = 0, tint = true, head = '', frag = '', normal = '', after = '' } = {}) {
  m.onBeforeCompile = (s) => {
    s.uniforms.gAmbT = U.gl; s.uniforms.gb = U.gb; s.uniforms.uT = U.time; for (const k of ['tN', 'tL', 'rock', 'rockN', 'yard', 'yardN', 'pf']) s.uniforms[k] = U[k];
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\nvarying vec3 vWP; varying vec3 vWN;${path === 'S' ? 'attribute vec4 _amb; varying vec3 vA;' : ''}${m.userData.vs || ''}`)
      .replace('#include <color_vertex>', `#include <color_vertex>\n${tint ? 'vColor.rgb = pow(vColor.rgb, vec3(2.2)) * 2.1;' : ''}${path === 'S' ? 'vA = pow(_amb.rgb, vec3(2.2)) * 1.5;' : ''}`)
      .replace('#include <defaultnormal_vertex>', '#include <defaultnormal_vertex>\nvWN = inverseTransformDirection(transformedNormal, viewMatrix);')
      .replace('#include <project_vertex>', `#include <project_vertex>\n{ vec4 w_ = vec4(transformed, 1.);\n#ifdef USE_INSTANCING\nw_ = instanceMatrix * w_;\n#endif\nvWP = (modelMatrix * w_).xyz; }${m.userData.vm || ''}`);
    const amb = path === 'S' ? 'vA' : path === 'H' ? 'mix(vec3(.17,.145,.12), vec3(.46,.45,.46), .5+.5*normalize(vWN).y)' : path === 'G' ? 'gA_' : 'vec3(0.)';
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vWP; varying vec3 vWN; uniform float uT;${path === 'S' ? 'varying vec3 vA;' : ''}${SKY}${path === 'G' ? GROUND_AMB : ''}${head}`)
      .replace('#include <color_fragment>', `#include <color_fragment>\n${frag}`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>\n${normal}`)
      .replace('#include <lights_fragment_end>', `${path === 'G' ? 'vec4 gS_ = groundAmb(vWP); vec3 gA_ = mix(OPEN_, gS_.rgb, gS_.a);'.replace('OPEN_', m.userData.open || 'vec3(.42,.40,.40)') : ''}\nirradiance += ${amb} * PI;\nvec3 irr_ = irradiance;\n#include <lights_fragment_end>\n${after}`)
      .replace('#include <opaque_fragment>', `${refl ? `{ vec3 V_ = normalize(vWP - cameraPosition), N_ = inverseTransformDirection(normal, viewMatrix), R_ = reflect(V_, N_); float F_ = ${refl.toFixed(3)} + (1. - ${refl.toFixed(3)}) * .7 * pow(1. - clamp(dot(-V_, N_), 0., 1.), 5.); outgoingLight += mix(vec3(.20,.14,.09), ramp(R_.y), smoothstep(-.08, .05, R_.y)) * F_ * clamp(dot(irr_, vec3(.75)), 0., 1.); }` : ''}\n#include <opaque_fragment>`);
  };
  m.customProgramCacheKey = () => path + refl + tint + head.length + frag.length + normal.length + after.length + (m.userData.key || ''); return m;
}

/* ───────── renderer ───────── */
const small = Math.min(innerWidth, innerHeight) < 620;
const r = new THREE.WebGLRenderer({ canvas: $('#gl'), antialias: true, powerPreference: 'high-performance', preserveDrawingBuffer: STILL });
const maxPR = STILL ? devicePixelRatio : Math.min(devicePixelRatio, small ? 1.5 : 2); r.setPixelRatio(maxPR);
r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = .98; r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap; r.info.autoReset = true;
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(26.2, 1, 2, 7000); scene.fog = new THREE.FogExp2(new THREE.Color(.62, .345, .235), .00072);
const aniso = Math.min(4, r.capabilities.getMaxAnisotropy()), TL = new THREE.TextureLoader(), G = { data: null };
const texes = []; const tex = async (f, { srgb = false, rep = true } = {}) => { const t = await TL.loadAsync(url(f)); t.flipY = false; t.anisotropy = aniso; if (rep) t.wrapS = t.wrapT = THREE.RepeatWrapping; if (srgb) t.colorSpace = THREE.SRGBColorSpace; texes.push(t); step(); return t; };
const bin = async (f) => { const b = await (await fetch(url(f))).arrayBuffer(); step(); return b; };
let done = 0; const TOTAL = 33; const step = () => { done++; const e = $('#bar'); if (e) e.style.transform = `scaleX(${Math.min(1, done / TOTAL)})`; };

/* ───────── world ───────── */
const movers = { belts: [], trucks: [], diggers: [] }; let kiln, terrainH;
const v3 = (a) => new THREE.Vector3(a[0], a[1], a[2]);
let D; const uv = (u, v, z = 0) => new THREE.Vector3(D.uv[0][0] + u * D.uv[1][0] + v * D.uv[2][0], z, -(D.uv[0][1] + u * D.uv[1][1] + v * D.uv[2][1]));

function sky() {
  const m = new THREE.Mesh(new THREE.SphereGeometry(6000, 48, 32), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, uniforms: { s: { value: v3([D.sun[0], D.sun[2], -D.sun[1]]) } },
    vertexShader: 'varying vec3 d; void main(){ d=normalize(position); gl_Position=projectionMatrix*viewMatrix*vec4(position+cameraPosition,1.); }',
    fragmentShader: `varying vec3 d; uniform vec3 s; void main(){ vec3 n=normalize(d); float g=max(dot(n,s),0.), z=max(n.y,0.); vec3 c=mix(vec3(1.75,.62,.25),vec3(1.5,.74,.38),smoothstep(0.,.14,z)); c=mix(c,vec3(.62,.60,.60),smoothstep(.12,.42,z)); c=mix(c,vec3(.30,.42,.62),smoothstep(.4,.95,z)); c+=vec3(1.,.55,.22)*(pow(g,8.)*.22+pow(g,90.)*.6);
      float st=sin(n.x*9.+n.y*60.)*sin(n.x*4.-n.y*34.+1.7); c+=vec3(.10,.05,.02)*smoothstep(.1,.9,st)*smoothstep(.03,.12,z)*smoothstep(.4,.2,z); gl_FragColor=vec4(c,1.);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }` })); m.renderOrder = 9; m.frustumCulled = false; m.matrixAutoUpdate = false; scene.add(m);
}
function light() {
  const s = new THREE.DirectionalLight(new THREE.Color(1, .74, .46), 4.6), dir = v3([D.sun[0], D.sun[2], -D.sun[1]]), c = new THREE.Vector3(-30, 0, -350); s.position.copy(c).addScaledVector(dir, 520); s.target.position.copy(c); s.castShadow = true; const n = small ? 2048 : Math.min(STILL ? 8192 : 4096, r.capabilities.maxTextureSize); s.shadow.mapSize.set(n, n);
  const view = new THREE.Matrix4().lookAt(s.position, c, new THREE.Vector3(0, 1, 0)).setPosition(s.position).invert(), b = new THREE.Box3();
  for (const [u0, v0] of [[-172, -96], [-172, -60], [-80, -100], [100, -72], [166, -30], [166, 50], [110, 62], [20, 62], [-95, 6]]) for (const z of [0, 40]) b.expandByPoint(uv(u0, v0, z).applyMatrix4(view)); b.expandByPoint(uv(0, 0, 78).applyMatrix4(view));
  Object.assign(s.shadow.camera, { left: b.min.x, right: b.max.x, bottom: b.min.y, top: b.max.y, near: 5, far: 1000 }); s.shadow.normalBias = .07; s.shadow.bias = -.00025; s.shadow.radius = 1.4; scene.add(s, s.target);
}
async function terrain() {
  const [h, c, n, l, rc, rn, yc, yn, gl] = await Promise.all([bin('terrain.bin'), tex('terrain_c.webp', { srgb: 1, rep: 0 }), tex('terrain_n.webp', { rep: 0 }), tex('terrain_l.webp', { rep: 0 }), tex('rock_c.webp'), tex('rock_n.webp'), tex('yard_c.webp', { srgb: 1 }), tex('yard_n.webp'), tex('ground_l.webp', { srgb: 1, rep: 0 })]);
  const H = new Int16Array(h), X = D.gx, Y = D.gy, W = X.length, L = Y.length, P = new Float32Array(W * L * 3), T = new Float32Array(W * L * 2), N = new Float32Array(W * L * 3);
  for (let j = 0, k = 0; j < L; j++) for (let i = 0; i < W; i++, k++) { P[k * 3] = X[i]; P[k * 3 + 1] = H[k] / 50; P[k * 3 + 2] = -Y[j]; T[k * 2] = i / (W - 1); T[k * 2 + 1] = j / (L - 1); N[k * 3 + 1] = 1; }
  const at = (A, x) => { let a = 0, b = A.length - 2; while (a < b) { const m = (a + b + 1) >> 1; if (A[m] <= x) a = m; else b = m - 1; } return [a, clamp((x - A[a]) / (A[a + 1] - A[a]), 0, 1)]; };
  terrainH = (x, z) => { const [i, a] = at(X, x), [j, b] = at(Y, -z), k = j * W + i; return ((H[k] * (1 - a) + H[k + 1] * a) * (1 - b) + (H[k + W] * (1 - a) + H[k + W + 1] * a) * b) / 50; };
  U.tN.value = n; U.tL.value = l; U.rock.value = rc; U.rockN.value = rn; U.yard.value = yc; U.yardN.value = yn; U.gl.value = gl; U.gb.value.set(...D.ground); U.pf.value.set(D.uv[1][0], D.uv[1][1], D.uv[2][0], D.uv[2][1]);
  const m = new THREE.MeshLambertMaterial({ map: c }); m.userData.open = 'vec3(.42,.40,.40)*tl_.g'; m.userData.key = 'terrain';
  patch(m, 'G', { tint: false, head: `uniform sampler2D tN,tL,rock,rockN,yard,yardN; uniform vec4 pf; vec3 tl_; vec3 tn_; vec2 yu_;`,
    frag: `tl_ = texture2D(tL, vMapUv).rgb; tn_ = normalize(texture2D(tN, vMapUv).xyz*2.-1.); yu_ = vec2(dot(vec2(vWP.x,-vWP.z),pf.xy), dot(vec2(vWP.x,-vWP.z),pf.zw))/12.;
      vec2 du_ = abs(tn_.y)>.72 ? vWP.xz : (abs(tn_.x)>abs(tn_.z) ? vWP.zy : vWP.xy); float r1_ = texture2D(rock, du_/9.).g, r2_ = texture2D(rock, du_/47.).g; float yk_ = smoothstep(.35,.65,tl_.b);
      float rk_ = smoothstep(2.4, 1.85, diffuseColor.r/max(diffuseColor.b,.004)), r3_ = texture2D(rock, du_.yx/4.1).g; vec3 rc_ = diffuseColor.rgb * mix((.50 + r3_*.95) * (.80 + r2_*.38), (.22 + r1_*1.45) * (.34 + r2_*1.22), rk_); vec3 yc_ = texture2D(yard, yu_).rgb * (diffuseColor.rgb/vec3(.42,.36,.29)); diffuseColor.rgb = mix(rc_, yc_*1.12, yk_);`,
    normal: `{ vec3 a_ = texture2D(rockN, du_/9.).xyz*2.-1., b_ = texture2D(rockN, du_/47.).xyz*2.-1., y_ = texture2D(yardN, yu_).xyz*2.-1.; vec3 c_ = texture2D(rockN, du_.yx/4.1).xyz*2.-1.; vec2 d_ = mix(mix(c_.yx*.55+b_.xy*.22, a_.xy*.85+b_.xy*.75, rk_), y_.xy*.7, yk_); vec3 t_ = normalize(cross(vec3(0.,0.,1.), tn_)), s_ = cross(tn_, t_); vec3 w_ = normalize(tn_ + (t_*d_.x - s_*d_.y)); normal = normalize((viewMatrix*vec4(w_,0.)).xyz); }`,
    after: 'reflectedLight.directDiffuse *= tl_.r;' });
  const B = 6, geo0 = { position: new THREE.BufferAttribute(P, 3), uv: new THREE.BufferAttribute(T, 2), normal: new THREE.BufferAttribute(N, 3) };
  for (let bj = 0; bj < B; bj++) for (let bi = 0; bi < B; bi++) {      // tiles, so land outside the view is skipped
    const i0 = Math.floor((W - 1) * bi / B), i1 = Math.floor((W - 1) * (bi + 1) / B), j0 = Math.floor((L - 1) * bj / B), j1 = Math.floor((L - 1) * (bj + 1) / B), I = []; for (let j = j0; j < j1; j++) for (let i = i0; i < i1; i++) { const k = j * W + i; I.push(k, k + 1, k + W + 1, k, k + W + 1, k + W); }
    const g = new THREE.BufferGeometry(); for (const a in geo0) g.setAttribute(a, geo0[a]); g.setIndex(I); const bx = new THREE.Box3(); for (const k of I) bx.expandByPoint(new THREE.Vector3(P[k * 3], P[k * 3 + 1], P[k * 3 + 2])); g.boundingBox = bx; g.boundingSphere = bx.getBoundingSphere(new THREE.Sphere());
    const o = new THREE.Mesh(g, m); o.receiveShadow = true; o.renderOrder = 5; o.matrixAutoUpdate = false; scene.add(o);
  }
}
const smoothLine = (P) => P.map((p) => new THREE.Vector3(p[0], 0, -p[1]));
function ribbon(L, hw, y, lines, c, n) {
  const P = [], T = [], A = [], I = []; let s = 0; L.forEach((p, i) => { if (i) s += p.distanceTo(L[i - 1]); const a = L[Math.max(0, i - 1)], b = L[Math.min(L.length - 1, i + 1)], d = b.clone().sub(a).normalize(); for (const k of [-1, 1]) { P.push(p.x - d.z * hw * k, y, p.z + d.x * hw * k); T.push(s / 9, hw * k / 9); A.push(0, 1, 0); } if (i) { const q0 = i * 2; I.push(q0 - 2, q0 - 1, q0, q0 - 1, q0 + 1, q0); } });
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(T, 2)); g.setAttribute('normal', new THREE.Float32BufferAttribute(A, 3)); g.setIndex(I);
  const m = new THREE.MeshLambertMaterial({ map: c, normalMap: n, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }); m.userData.key = 'road' + lines;
  patch(m, 'G', { tint: false, frag: lines ? `{ float a_ = abs(vMapUv.y*9.), s_ = vMapUv.x*9., w_ = max(fwidth(vMapUv.y*9.),.02); float e_ = 1.-smoothstep(.07,.07+w_,abs(a_-4.6)); float d_ = (1.-smoothstep(.07,.07+w_,a_))*step(fract(s_/9.),.42); float wear_ = .75+.25*sin(s_*3.1+a_*9.); diffuseColor.rgb = mix(diffuseColor.rgb*(1.-.13*smoothstep(1.,0.,abs(abs(a_-2.4)-.9))), vec3(.74,.70,.62), max(e_,d_)*.8*wear_); }` : '' });
  const o = new THREE.Mesh(g, m); o.receiveShadow = true; o.renderOrder = 4; o.matrixAutoUpdate = false; scene.add(o);
}
async function roads() {
  const [c, n] = await Promise.all([tex('asphalt_c.webp', { srgb: 1 }), tex('asphalt_n.webp')]); ribbon(smoothLine(D.road), 5.3, .09, 1, c, n); ribbon(smoothLine(D.branch), 4, .06, 0, c, n);
}
async function plants() {
  const [b, t] = await Promise.all([bin('plants.bin'), tex('leaf.webp', { srgb: 1, rep: 0 })]); const A = [...new Float32Array(b)]; for (const e of D.extra) A.push(...e);
  const cards = (L) => { const P = [], T = [], N = [], I = []; for (const [x, y, z, w, h, ry, rx] of L) { const m = new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, 0, 'YXZ')), new THREE.Vector3(w, h, 1)), k = P.length / 3; for (const [a, c] of [[-.5, -.5], [.5, -.5], [.5, .5], [-.5, .5]]) { const p = new THREE.Vector3(a, c, 0).applyMatrix4(m); P.push(p.x, p.y, p.z); T.push(a + .5, .5 - c); const v = p.clone().sub(new THREE.Vector3(0, .12, 0)).normalize(); v.y = v.y * .7 + .45; v.normalize(); N.push(v.x, v.y, v.z); } I.push(k, k + 1, k + 2, k, k + 2, k + 3); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(T, 2)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setIndex(I); return g; };
  const bush = cards([[0, .34, 0, 1.15, .95, 0, 0], [0, .34, 0, 1.15, .95, 1.05, 0], [0, .34, 0, 1.15, .95, 2.1, 0], [0, .42, .1, 1.0, 1.0, .5, -1.0], [0, .42, -.1, 1.0, 1.0, 3.6, -1.0]]);
  const tree = cards([[0, .62, 0, .82, .86, 0, 0], [0, .62, 0, .82, .86, 1.05, 0], [0, .62, 0, .82, .86, 2.1, 0], [.16, .50, .1, .6, .6, .4, -.8], [-.18, .55, -.08, .6, .6, 2.5, -.8], [.02, .74, .05, .66, .66, 4.4, -1.1], [0, .16, 0, .07, .5, .4, 0], [0, .16, 0, .07, .5, 1.97, 0]]);
  const hedge = cards([[0, .48, 0, .62, 1.1, 0, 0], [0, .48, 0, .62, 1.1, 1.05, 0], [0, .48, 0, .62, 1.1, 2.1, 0], [0, .5, 0, .56, .56, .3, -1.2]]);
  const tuft = cards([[0, .3, 0, 1.2, .8, 0, 0], [0, .3, 0, 1.2, .8, 1.57, 0]]);
  [bush, tree, hedge, tuft].forEach((g, k) => { const L = []; for (let i = 0; i < A.length; i += 5) if (A[i + 4] === k) L.push(i);
    const m = new THREE.MeshLambertMaterial({ map: t, alphaTest: .42, side: THREE.DoubleSide }); m.userData.key = 'leaf'; m.forceSinglePass = true; m.userData.vm = `\n{ float w_ = sin(uT*1.0472+vWP.x*.35+vWP.z*.2)*.018*max(position.y,0.); gl_Position += projectionMatrix*viewMatrix*vec4(w_*length(instanceMatrix[1].xyz),0.,0.,0.); }`; m.userData.vs = 'uniform float uT;';
    patch(m, 'H', { tint: false, normal: 'normal = normalize(vNormal);', after: 'reflectedLight.directDiffuse += .30*directLight.color*diffuseColor.rgb*BRDF_Lambert(vec3(1.));' });
    const o = new THREE.InstancedMesh(g, m, L.length), M = new THREE.Matrix4(), Q = new THREE.Quaternion(), S = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0), C = new THREE.Color();
    L.forEach((i, n) => { const s = A[i + 3], h = Math.abs(Math.sin(i * 12.9898) * 43758.5453) % 1, h2 = Math.abs(Math.sin(i * 78.233) * 12543.123) % 1; Q.setFromAxisAngle(up, h * 6.28); S.set(s * (.9 + .3 * h2), s * (k === 2 ? 1.15 : .8 + .35 * h), s * (.9 + .3 * h2)); M.compose(new THREE.Vector3(A[i], A[i + 1], A[i + 2]), Q, S); o.setMatrixAt(n, M); o.setColorAt(n, k === 3 ? C.setRGB(lerp(1.9, 3.1, h2), lerp(1.2, 1.9, h2), lerp(.8, 1.1, h)) : C.setRGB(lerp(.55, 1.45, h2), lerp(.62, 1.15, h2), lerp(.6, .85, h))); });
    o.receiveShadow = true; o.renderOrder = 3; o.computeBoundingSphere(); scene.add(o); });
}
async function plant() {
  const g = (await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(url('plant.glb'))).scene; step(); const lm = await tex('light.webp', { srgb: 1, rep: 0 }); lm.channel = 1; const T = {}, M = {};
  await Promise.all(['concrete', 'clad', 'steel', 'shell', 'gravel', 'solar', 'glass'].map(async (k) => { const [c, n] = await Promise.all([tex(k + '_c.webp', { srgb: 1 }), tex(k + '_n.webp')]); T[k] = [c, n]; }));
  const get = (k, path) => { const id = k + path; if (M[id]) return M[id]; const hard = ['steel', 'shell', 'glass', 'solar'].includes(k), o = { map: T[k][0], normalMap: T[k][1], vertexColors: true }; if (path === 'L') { o.lightMap = lm; o.lightMapIntensity = PI_SC; }
    const m = hard ? new THREE.MeshPhongMaterial({ ...o, shininess: { steel: 26, shell: 14, glass: 90, solar: 60 }[k], specular: { steel: 0x4a443c, shell: 0x32241c, glass: 0x666666, solar: 0x555555 }[k] }) : new THREE.MeshLambertMaterial(o); m.normalScale.set(.85, .85); m.userData.key = k; return (M[id] = patch(m, path, { refl: { steel: .05, glass: .10, solar: .05 }[k] || 0, after: k === 'solar' ? 'reflectedLight.directSpecular += vec3(.95,.74,.52)*.11*pow(.5+.5*cos(6.28318*(vWP.x*.0062-vWP.z*.0035-uT/12.)), 9.);' : '' })); };   // a soft sky reflection drifts over the solar panels
  const groups = {}; const all = []; g.updateMatrixWorld(true); g.traverse((o) => { if (o.isMesh) all.push(o); });
  for (const o of all) { let n = o; while (n && !n.name.includes('|')) n = n.parent; const [z, p, k] = n.name.split('|'); const moving = !['L', 'S', 'r'].includes(p); o.material = get(k, p === 'r' ? 'S' : moving ? 'H' : p); const mw = o.matrixWorld.clone(); o.castShadow = !(z === 'veh'); o.receiveShadow = true; o.removeFromParent(); mw.decompose(o.position, o.quaternion, o.scale); o.updateMatrix(); o.matrixAutoUpdate = false; if (moving) (groups[p] ||= new THREE.Group()).add(o); else { scene.add(o); if (z === 'solar') o.castShadow = false; if (z === 'shed' && k === 'clad') o.receiveShadow = false; } }
  // kiln: slope, direction, then spin about its own axis
  const hold = new THREE.Group(); hold.position.copy(v3(D.kiln.origin)); hold.quaternion.setFromUnitVectors(new THREE.Vector3(1, 0, 0), v3(D.kiln.dir).setY(-Math.sin(D.kiln.slope)).normalize()); kiln = groups.shell; hold.add(kiln); scene.add(hold);
  // belts
  const bg = { p: [], t: [], n: [], i: [] }; for (const [a, b, w] of D.belts) { const A = v3(a), B = v3(b), d = B.clone().sub(A), len = d.length(); d.normalize(); const s = new THREE.Vector3().crossVectors(d, new THREE.Vector3(0, 1, 0)).normalize(), n = new THREE.Vector3().crossVectors(s, d), X = [-.5, -.3, 0, .3, .5], Y = [.12, .16, .42, .16, .12], k = bg.p.length / 3; for (const [e, P] of [[0, A], [1, B]]) X.forEach((x, j) => { const p = P.clone().addScaledVector(s, x * w).addScaledVector(n, Y[j]); bg.p.push(p.x, p.y, p.z); bg.t.push(x * w / 3, e * len / 3); const m = n.clone().addScaledVector(s, x * 1.2).normalize(); bg.n.push(m.x, m.y, m.z); }); for (let j = 0; j < 4; j++) bg.i.push(k + j, k + j + 1, k + j + 6, k + j, k + j + 6, k + j + 5); }
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(bg.p, 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute(bg.t, 2)); geo.setAttribute('normal', new THREE.Float32BufferAttribute(bg.n, 3)); geo.setIndex(bg.i); const bm = new THREE.MeshLambertMaterial({ map: T.gravel[0], side: THREE.DoubleSide }); bm.userData.key = 'belt'; bm.map = T.gravel[0].clone(); texes.push(bm.map); const beltMat = patch(bm, 'H', { tint: false }); movers.belts.push(bm.map); const bo = new THREE.Mesh(geo, beltMat); bo.receiveShadow = true; scene.add(bo);
  // vehicles
  const blob = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d'), im = x.createImageData(64, 64); for (let i = 0; i < 4096; i++) { const a = Math.abs((i % 64) / 31.5 - 1), b = Math.abs((i >> 6) / 31.5 - 1), s = (e) => clamp((1 - e) / .34, 0, 1), v = s(a) * s(b); im.data[i * 4 + 3] = 170 * v * (2 - v); } x.putImageData(im, 0, 0); return new THREE.CanvasTexture(c); })();
  const shadowM = new THREE.MeshBasicMaterial({ map: blob, color: 0x000000, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 });
  const place = (k, still) => { const o = groups[k].clone(); o.traverse((c) => { if (c.isMesh) c.castShadow = !!still; }); const w = new THREE.Group(); w.add(o); const s = new THREE.Mesh(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), shadowM); s.renderOrder = 6; w.userData.sh = s; scene.add(w, s); return w; };
  movers.shadow = (w, len) => { const s = w.userData.sh; s.position.copy(w.position).add(new THREE.Vector3(-D.sun[0] * 1.6, .12, D.sun[1] * 1.6)); s.rotation.y = w.rotation.y; s.scale.set(len + 3.2, 1, 6.6); };
  for (const [k, u, v, a] of [['cargo', 128.5, 6, -1.02], ['tanker', 141, 1, -.9], ['cargo', 97, 6, .4]]) { const w = place(k, 1); w.position.copy(uv(u, v, .06)); w.rotation.y = Math.atan2(-D.uv[1][1], D.uv[1][0]) * -1 + a; w.userData.sh.visible = false; }
  for (const [x, y, a, s] of [[-184, 466, .15, 1.35], [-162, 431, .35, 1.35], [-112, 497, 2.7, 1.5], [-140, 508, .9, 1.4], [-196, 497, -.5, 1.4]]) { const w = place('digger', 1), top = groups.digtop.clone(); top.traverse((c) => { if (c.isMesh) c.castShadow = true; }); w.add(top); movers.diggers.push(top); w.position.set(x, terrainH(x, -y) - .1, -y); w.rotation.y = a; w.scale.setScalar(s); w.userData.sh.visible = false; }
  const L = smoothLine(D.road), acc = [0]; for (let i = 1; i < L.length; i++) acc.push(acc[i - 1] + L[i].distanceTo(L[i - 1])); movers.road = { L, acc, len: acc[acc.length - 1] };
  // one kind of truck per lane, evenly spaced: after LOOP seconds each truck stands where the next one was
  const V = 11.5; movers.gap = V * LOOP; movers.n = Math.ceil(movers.road.len / movers.gap); for (const [k, side, off] of [['dump', 1, .25], ['tanker', -1, .62]]) for (let i = 0; i < movers.n; i++) movers.trucks.push({ w: place(k), i, side, off });
}
function smoke() {
  const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d'); let sd = 7; const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647; for (let i = 0; i < 90; i++) { const a = rnd() * 6.28, d = Math.sqrt(rnd()) * 34, R = 10 + rnd() * 18, px = 64 + Math.cos(a) * d, py = 64 + Math.sin(a) * d, g = x.createRadialGradient(px, py, 0, px, py, R); g.addColorStop(0, `rgba(255,255,255,${.07 + rnd() * .08})`); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 128, 128); }
  const S = [[uv(-1.5, 1.5, 73.6), 1.5, 64], [uv(-61, -11, 44), .7, 22], [uv(5.2, 6.7, 71.2), .4, 12]], g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); const a = [], b = []; for (const [p, w, n] of S) for (let i = 0; i < n; i++) { a.push(p.x, p.y, p.z, w); b.push(i / n, rnd()); }
  g.setAttribute('a', new THREE.InstancedBufferAttribute(new Float32Array(a), 4)); g.setAttribute('b', new THREE.InstancedBufferAttribute(new Float32Array(b), 2)); g.instanceCount = b.length / 2;
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { t: { value: new THREE.CanvasTexture(c) }, uT: U.time }, vertexShader: `attribute vec4 a; attribute vec2 b; uniform float uT; varying vec2 u; varying float al; varying float k; void main(){ float l=fract(uT/(a.w>1.?12.:6.) + b.x); vec3 p=a.xyz+vec3(-1.,0.,-.25)*a.w*(l*3.+l*l*13.)+vec3(sin(b.y*40.+l*5.),0.,cos(b.y*70.+l*4.))*a.w*l*1.6; p.y+=a.w*(l*30.-l*l*9.); float s=a.w*(1.15+l*7.5); float an=b.y*6.28+l*(b.y-.5)*2.5; vec2 q=mat2(cos(an),-sin(an),sin(an),cos(an))*position.xy; vec4 v=viewMatrix*vec4(p,1.); v.xy+=q*s; gl_Position=projectionMatrix*v; u=position.xy*.5+.5; k=dot(q,normalize((viewMatrix*vec4(${D.sun[0]},${D.sun[2]},${-D.sun[1]},0.)).xy))*.5+.5; al=smoothstep(0.,.05,l)*pow(1.-l,1.25)*.66; }`,
    fragmentShader: `uniform sampler2D t; varying vec2 u; varying float al; varying float k; void main(){ float d=texture2D(t,u).a; gl_FragColor=vec4(mix(vec3(.50,.43,.42),vec3(1.25,1.0,.78),k),d*al);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }` }); const o = new THREE.Mesh(g, m); o.frustumCulled = false; o.renderOrder = 12; scene.add(o);
}

/* ───────── camera: orbit around a target, flights between stages ───────── */
const S = { t: new THREE.Vector3(), az: 0, el: 0, d: 100, f: 26 }, cur = { ...S, t: S.t.clone() }; let shift = 0, stage = 0, fly = null, views;
function buildViews() { const eye = new THREE.Vector3(0, 60, 0); views = STAGES.map((s) => { if (s.id === 'overview') { const p = 7.63 * RAD, d = 400; return { t: new THREE.Vector3(0, eye.y - Math.sin(p) * d, -Math.cos(p) * d), az: 0, el: p, d, f: 26.2, shift: 0, lim: [.34, .02, .5, 120, 520] }; } const v = s.view; return { t: v.world ? new THREE.Vector3(v.world[0], v.world[2], -v.world[1]) : uv(...v.uv), az: v.az * RAD, el: v.el * RAD, d: v.d, f: 30, shift: 1, lim: [.9, -.02, .9, v.d * .22, v.d * 1.6] }; }); }
function apply(c, sh) {
  const w = innerWidth, h = innerHeight, asp = w / h; const base = 16 / 9; let f = c.f; if (asp < base) f = 2 * Math.atan(Math.tan(c.f * RAD / 2) * Math.min(base / asp, lerp(1.9, 1.25, sh))) / RAD; cam.fov = f; cam.aspect = asp;
  const ce = Math.cos(c.el); cam.position.set(c.t.x + Math.sin(c.az) * ce * c.d, c.t.y + Math.sin(c.el) * c.d, c.t.z + Math.cos(c.az) * ce * c.d); const g = terrainH(cam.position.x, cam.position.z) + 2.2; if (cam.position.y < g) cam.position.y = g; cam.lookAt(c.t); cam.near = clamp(c.d * .02, .25, 4); 
  const wide = w > 900; cam.setViewOffset(w, h, wide ? -w * .10 * sh : 0, wide ? h * .03 * sh : h * .13 * sh, w, h); cam.updateProjectionMatrix();
}
const ease = (t) => t < .5 ? 8 * t ** 4 : 1 - (-2 * t + 2) ** 4 / 2, reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
function goTo(i, now = performance.now(), dur) { const v = views[i]; stage = i; drag.vx = drag.vy = 0; const dist = cur.t.distanceTo(v.t); fly = { t0: now, dur: reduce ? 1 : dur || clamp(1700 + dist * 5.5, 2000, 3800), a: { ...cur, t: cur.t.clone(), sh: shift }, b: v, hop: clamp(dist / 260, 0, .8) }; ui(i); }
function along({ a, b, hop }, e) { cur.t.lerpVectors(a.t, b.t, e); cur.az = lerp(a.az, b.az, e); cur.el = lerp(a.el, b.el, e) + Math.sin(e * Math.PI) * hop * .10; cur.d = Math.exp(lerp(Math.log(a.d), Math.log(b.d), e)) * (1 + Math.sin(e * Math.PI) * hop * .35); cur.f = lerp(a.f, b.f, e); shift = lerp(a.sh, b.shift, e); }
function stepFly(now) { const k = clamp((now - fly.t0) / fly.dur, 0, 1); along(fly, ease(k)); if (k === 1) fly = null; }
const drag = { on: false, x: 0, y: 0, vx: 0, vy: 0, pts: new Map(), pd: 0 };
const zoom = (k) => { const l = views[stage].lim; drag.zt = clamp((drag.zt || cur.d) * k, l[3], l[4]); fly = null; };
function controls() {
  const c = r.domElement; c.addEventListener('pointerdown', (e) => { c.setPointerCapture(e.pointerId); drag.pts.set(e.pointerId, [e.clientX, e.clientY]); drag.on = true; stopTour(); if (fly) fly = null; drag.zt = cur.d; });
  c.addEventListener('pointermove', (e) => { const p = drag.pts.get(e.pointerId); if (!p) return; const dx = e.clientX - p[0], dy = e.clientY - p[1]; p[0] = e.clientX; p[1] = e.clientY; if (drag.pts.size === 1) { drag.vx = -dx * .0032; drag.vy = dy * .0026; drag.mx = (drag.mx || 0) + drag.vx; drag.my = (drag.my || 0) + drag.vy; } else { const [a, b] = [...drag.pts.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]); if (drag.pd) zoom(drag.pd / d); drag.pd = d; } });
  const up = (e) => { drag.pts.delete(e.pointerId); drag.pd = 0; drag.on = drag.pts.size > 0; }; c.addEventListener('pointerup', up); c.addEventListener('pointercancel', up);
  c.addEventListener('wheel', (e) => { e.preventDefault(); stopTour(); zoom(Math.exp(clamp(e.deltaY, -120, 120) * .0016)); }, { passive: false });
}
function stepDrag(dt) { const l = views[stage].lim, v = views[stage], k = 1 - Math.exp(-dt * .012); if (drag.mx || drag.my) { cur.az = clamp(cur.az + (drag.mx || 0), v.az - l[0], v.az + l[0]); cur.el = clamp(cur.el + (drag.my || 0), l[1], l[2]); drag.mx = drag.my = 0; } else if (!drag.on) { const s = Math.exp(-dt * .006); drag.vx *= s; drag.vy *= s; if (Math.abs(drag.vx) + Math.abs(drag.vy) > 1e-5) { cur.az = clamp(cur.az + drag.vx, v.az - l[0], v.az + l[0]); cur.el = clamp(cur.el + drag.vy, l[1], l[2]); } } if (drag.zt) cur.d = lerp(cur.d, drag.zt, k); }

/* ───────── page ───────── */
let tour = null; const stopTour = () => { if (!tour) return; clearTimeout(tour); tour = null; const b = $('#tour'); b.textContent = 'Play tour'; b.setAttribute('aria-pressed', 'false'); };
const startTour = () => { const b = $('#tour'); b.textContent = 'Pause tour'; b.setAttribute('aria-pressed', 'true'); const next = () => { const i = (stage + 1) % STAGES.length; goTo(i); tour = setTimeout(next, 8200); }; tour = 1; next(); };
function ui(i) {
  const s = STAGES[i]; $$('#nav button').forEach((b, k) => b.setAttribute('aria-current', k === i ? 'step' : 'false')); const n = $$('#nav button')[i]; n?.parentElement.scrollTo?.({ left: n.offsetLeft - n.parentElement.clientWidth / 2 + n.clientWidth / 2, behavior: 'smooth' }); document.body.classList.toggle('stage', i > 0);
  const c = $('#card'); c.classList.remove('in'); clearTimeout(ui.t); ui.t = setTimeout(() => { $('#title').textContent = s.title; $('#text').textContent = s.blurb; $('#facts').replaceChildren(...s.metrics.map(([k, v]) => { const d = document.createElement('div'), a = document.createElement('dt'), b = document.createElement('dd'); a.textContent = k; b.textContent = v; d.append(a, b); return d; })); c.classList.add('in'); }, STILL ? 0 : 420);
}
const pins = []; function buildUI() {
  const nav = $('#nav'); STAGES.forEach((s, i) => { const b = document.createElement('button'); b.type = 'button'; b.textContent = s.label; b.addEventListener('click', () => { stopTour(); goTo(i); }); nav.append(b); if (s.pin) { const p = document.createElement('button'); p.type = 'button'; p.className = 'pin'; p.textContent = s.label; p.tabIndex = -1; p.setAttribute('aria-hidden', 'true'); p.addEventListener('click', () => { stopTour(); goTo(i); }); $('#pins').append(p); pins.push({ e: p, at: s.pin.world ? new THREE.Vector3(s.pin.world[0], s.pin.world[2], -s.pin.world[1]) : uv(...s.pin.uv) }); } });
  $('#tour').addEventListener('click', () => tour ? stopTour() : startTour()); $('#in').addEventListener('click', () => { stopTour(); zoom(.72); }); $('#out').addEventListener('click', () => { stopTour(); zoom(1.39); });
  addEventListener('keydown', (e) => { if (e.key === 'ArrowRight') { stopTour(); goTo((stage + 1) % STAGES.length); } if (e.key === 'ArrowLeft') { stopTour(); goTo((stage + STAGES.length - 1) % STAGES.length); } });
}
const pv = new THREE.Vector3(); const stepPins = () => { if (stage) return; for (const p of pins) { pv.copy(p.at).project(cam); p.e.style.transform = `translate(-50%,-100%) translate(${((pv.x * .5 + .5) * innerWidth).toFixed(1)}px,${((.5 - pv.y * .5) * innerHeight).toFixed(1)}px)`; } };

/* ───────── animation ───────── */
const roadAt = (s, side, out) => { const { L, acc, len } = movers.road; const on = s > .5 && s < len - .5; out.visible = out.userData.sh.visible = on; if (!on) return; let i = 1; while (acc[i] < s) i++; const k = (s - acc[i - 1]) / (acc[i] - acc[i - 1]), a = L[i - 1], b = L[i], c = L[Math.min(i + 1, L.length - 1)], dx = lerp(b.x - a.x, c.x - b.x || b.x - a.x, k), dz = lerp(b.z - a.z, c.z - b.z || b.z - a.z, k), n = Math.hypot(dx, dz); out.position.set(lerp(a.x, b.x, k) - dz / n * 2.35 * side, .1, lerp(a.z, b.z, k) + dx / n * 2.35 * side); out.rotation.y = Math.atan2(-dz * side, dx * side); };
const SWING = [[-.55, .35, 0], [.62, -.30, .3], [-.5, .5, .55], [.45, -.45, .15], [-.4, .5, .7]], swing = (p) => { p = ((p % 1) + 1) % 1; const s = (x) => (1 - Math.cos(Math.PI * clamp(x, 0, 1))) / 2; return s((p - .08) / .32) - s((p - .55) / .35); };   // turn, wait at the bucket, turn back, wait
function animate(t) { U.time.value = t; movers.diggers.forEach((g, i) => { const [a, b, o] = SWING[i]; g.rotation.y = lerp(a, b, swing(t / LOOP + o)); }); if (kiln) kiln.rotation.x = t * 2 * Math.PI / LOOP; for (const b of movers.belts) b.offset.y = -((t * 7 / LOOP) % 1); const gap = movers.gap, u = (t / LOOP) % 1; for (const k of movers.trucks) { const s = (k.i + (k.off + u) % 1) * gap; roadAt(k.side > 0 ? s : movers.road.len - s, k.side, k.w); if (k.w.visible) movers.shadow(k.w, 11); } }
let pr = maxPR, movePR = maxPR, slow = 0, fast = 0, avg = 16, prev = 0, restAt = 0; const lastCam = new THREE.Vector3();
const setPR = (v) => { v = clamp(v, .6, maxPR); if (Math.abs(v - pr) > .01) { pr = v; r.setPixelRatio(pr); } };
function adapt(now) {      // fewer pixels while the camera moves on slower machines, full sharpness when it rests
  const dt = now - prev; prev = now; if (dt > 250) return; avg += (dt - avg) * .1; if (lastCam.distanceToSquared(cam.position) > 1e-4) { restAt = now; lastCam.copy(cam.position); } if (now - restAt > 450) { setPR(maxPR); return; }
  if (pr > movePR) { setPR(movePR); avg = 17; } if (avg > 21) { if (++slow > 8) { movePR = Math.max(.6, movePR * .86); setPR(movePR); slow = 0; avg = 17; } } else slow = 0; if (avg < 17.5) { if (++fast > 150) { movePR = Math.min(maxPR, movePR * 1.06); setPR(movePR); fast = 0; } } else fast = 0;
}
const resize = () => { r.setSize(innerWidth, innerHeight, false); if (views) apply(cur, shift); };
async function start() {
  const [a, b] = await Promise.all(['layout.json', 'plant.json'].map(async (f) => (await fetch(url(f))).json())); D = { ...a, ...b }; step(); sky(); light(); await terrain(); await Promise.all([roads(), plants(), plant()]); smoke(); buildViews(); buildUI(); const v = views[0]; cur.t.copy(v.t); Object.assign(cur, { az: v.az, el: v.el, d: v.d, f: v.f }); resize(); animate(0);
  r.shadowMap.autoUpdate = false; r.shadowMap.needsUpdate = true; await r.compileAsync(scene, cam); texes.forEach((t) => r.initTexture(t)); apply(cur, 0); r.render(scene, cam); step(); ui(0); document.body.classList.add('ready'); window.ready = true; if (STILL) return; controls(); addEventListener('resize', resize);
  const hud = $('#fps'); let n = 0, last = performance.now(), pt = last; r.setAnimationLoop(() => { const now = performance.now(), dt = Math.min(60, now - pt); pt = now; if (fly) { stepFly(now); drag.zt = 0; } else stepDrag(dt); animate(now / 1000); apply(cur, shift); adapt(now); r.render(scene, cam); stepPins(); n++; if (now - last > 1000) { hud.textContent = `${Math.round(n * 1000 / (now - last))} frames per second, ${Math.round(pr / maxPR * 100)}% resolution`; n = 0; last = now; } });
}
window.shot = (o, t = 3) => { if (typeof o === 'number') { const v = views[o]; stage = o; cur.t.copy(v.t); Object.assign(cur, { az: v.az, el: v.el, d: v.d, f: v.f }); shift = v.shift; ui(o); } else { cur.t.copy(o.uv ? uv(...o.uv) : new THREE.Vector3(o.w[0], o.w[2], -o.w[1])); Object.assign(cur, { az: o.az * RAD, el: o.el * RAD, d: o.d, f: o.f || 30 }); shift = 0; } animate(t); apply(cur, shift); r.render(scene, cam); stepPins(); return { calls: r.info.render.calls, tris: r.info.render.triangles }; };
// ───────── video clips. Every stage zooms in from the whole plant and out to it again, so any stage can follow any other.
//   { loop: i }  12 s, still camera      { in: i }  whole plant to stage i      { out: i }  stage i back to the whole plant      { tour: 1 }  all stages in one film
// Clock: in-clips run 0 to IN, so stage loops start at IN. Out-clips end at 0, where the whole-plant loop starts. That way every join is exact.
const CLIP = { in: 3.2, out: 2.8, hold0: 2, fly: 3.8, hold: 4, back: 3.4 }, soft = (x) => (1 - Math.cos(Math.PI * clamp(x, 0, 1))) / 2; window.CLIP = { ...CLIP, loop: LOOP, tour: CLIP.hold0 + (STAGES.length - 1) * (CLIP.fly + CLIP.hold) + CLIP.back };
const pose = (i, w = 0) => { const v = views[i]; return { t: v.t, az: v.az + w * 2.6 * RAD, el: v.el + w * .4 * RAD, d: v.d * (1 - w * .035), f: v.f, sh: v.shift, shift: v.shift }; };
const move = (a, b, e) => along({ a, b, hop: clamp(a.t.distanceTo(b.t) / 260, 0, .8) }, e), stand = (p) => { cur.t.copy(p.t); Object.assign(cur, { az: p.az, el: p.el, d: p.d, f: p.f }); shift = p.sh; };
function tourAt(t) { const n = STAGES.length, step = CLIP.fly + CLIP.hold; if (t <= CLIP.hold0) return stand(pose(0)); t -= CLIP.hold0; const i = Math.floor(t / step), u = t - i * step; if (i >= n - 1) return move(pose(n - 1, 1), pose(0), soft((t - (n - 1) * step) / CLIP.back)); if (u < CLIP.fly) return move(pose(i, i ? 1 : 0), pose(i + 1), soft(u / CLIP.fly)); stand(pose(i + 1, soft((u - CLIP.fly) / CLIP.hold))); }
window.pinSpots = () => { window.shot(0); return pins.map(({ at }) => { const p = at.clone().project(cam); return [+(p.x * 50 + 50).toFixed(2), +(50 - p.y * 50).toFixed(2)]; }); };   // label positions on the whole-plant video, in percent
let mix, clip;
window.clipFrame = (k, c, fps, sub = 1) => {                      // sub > 1: several moments per frame are averaged, like the shutter of a real camera
  const id = JSON.stringify(c); if (id !== clip) { clip = id; animate(0); r.shadowMap.needsUpdate = true; stand(pose(0)); apply(cur, shift); r.render(scene, cam); }   // same shadows at the start of every clip
  for (let j = 0; j < sub; j++) { const t = (k + j / sub * .5) / fps; let T = t;
    if (c.loop !== undefined) { T = t + (c.loop ? CLIP.in : 0); stand(pose(c.loop)); } else if (c.in) move(pose(0), pose(c.in), soft(t / CLIP.in)); else if (c.out) { T = t - CLIP.out; move(pose(c.out), pose(0), soft(t / CLIP.out)); } else tourAt(t);
    animate(((T % LOOP) + LOOP) % LOOP); if (c.loop === 1 || c.in === 1 || c.out === 1 || (c.tour && t > CLIP.hold0 && t < CLIP.hold0 + CLIP.fly * 2 + CLIP.hold)) r.shadowMap.needsUpdate = true; apply(cur, shift); r.render(scene, cam); if (sub === 1) return gl;
    if (!mix) { mix = document.createElement('canvas'); mix.width = gl.width; mix.height = gl.height; mix.x = mix.getContext('2d', { alpha: false }); } mix.x.globalAlpha = 1 / (j + 1); mix.x.drawImage(gl, 0, 0); }
  return mix; };
start().catch((e) => { console.error(e); document.body.classList.add('failed'); });
