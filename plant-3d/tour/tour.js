// Clickable plant tour made only of video clips. Plain JavaScript, no server code, so it runs on any WordPress hosting.
// Every stage has three clips: <id>-in (whole plant to stage), <id>-loop, <id>-out (back to the whole plant).
// Going from one stage to another plays out, then in. The clips are rendered so that each one ends on the first frame of the next.
import { STAGES } from '../stages.js';
import META from './meta.json';
const root = document.querySelector('#plant-tour'), $ = (s) => root.querySelector(s), frame = $('.fp-frame'), card = $('.fp-card'), nav = $('.fp-nav'), bTour = $('[data-tour]'), bPause = $('[data-pause]');
const packed = window.PLANT_CLIPS, only = window.PLANT_ONLY || STAGES.map((_, i) => i), still = matchMedia('(prefers-reduced-motion: reduce)').matches || !!navigator.connection?.saveData;
const size = Math.min(innerWidth, 1920) * Math.min(devicePixelRatio, 2) > 1300 ? '1080' : '720', src = (n) => packed ? packed[n] : `video/${size}/${n}.mp4`, poster = (i) => window.PLANT_POSTERS?.[STAGES[i].id] || `poster/${STAGES[i].id}.webp`;
const clip = (i, k) => `${STAGES[i].id}-${k}`, wait = (ms) => new Promise((r) => setTimeout(r, ms)), vids = {}; let top = null, z = 1, at = 0, want = 0, running = false, touring = false, paused = false;

function vid(n) { if (vids[n]) return vids[n]; const v = document.createElement('video'); Object.assign(v, { muted: true, playsInline: true, preload: 'auto', loop: n.endsWith('-loop'), tabIndex: -1, disableRemotePlayback: true, src: src(n) }); v.setAttribute('muted', ''); v.setAttribute('aria-hidden', 'true'); frame.insertBefore(v, $('.fp-pins')); return (vids[n] = v); }
const preload = (i) => { if (!still && i) for (const k of ['in', 'loop', 'out']) vid(clip(i, k)); };
const ready = (v) => v.readyState >= 3 ? 0 : new Promise((ok, no) => { root.classList.add('busy'); const done = (f) => () => { root.classList.remove('busy'); f(); }; v.addEventListener('canplay', done(ok), { once: true }); v.addEventListener('error', done(() => no(new Error('video ' + v.src.slice(0, 80)))), { once: true }); if (v.preload !== 'auto') v.preload = 'auto'; v.load(); });
const painted = (v) => Promise.race([wait(300), new Promise((r) => v.requestVideoFrameCallback ? v.requestVideoFrameCallback(r) : requestAnimationFrame(() => requestAnimationFrame(r)))]);
// put a clip on top once its first frame is really on screen, so there is never a black flash
async function show(n, fade) { const v = vid(n), old = top; await ready(v); v.style.transition = 'none'; v.style.opacity = 0; v.style.zIndex = ++z; v.playbackRate = 1; if (v.currentTime) v.currentTime = 0; const p = painted(v); if (!paused) await v.play(); await p; v.style.transition = fade ? `opacity ${fade}ms linear` : 'none'; v.style.opacity = 1; top = v; if (fade) await wait(fade); requestAnimationFrame(() => requestAnimationFrame(() => { if (old && old !== v && old !== top) { old.pause(); old.style.transition = 'none'; old.style.opacity = 0; } })); return v; }
const ended = (v) => v.ended ? 0 : new Promise((r) => v.addEventListener('ended', r, { once: true }));

function ui(i, arrived) { [...nav.children].forEach((b) => { const on = +b.dataset.i === i; if (on) { b.setAttribute('aria-current', 'step'); if (nav.scrollWidth > nav.clientWidth) nav.scrollTo({ left: b.offsetLeft - nav.clientWidth / 2 + b.offsetWidth / 2, behavior: still ? 'auto' : 'smooth' }); } else b.removeAttribute('aria-current'); }); root.dataset.at = arrived ? i : 'moving';
  if (!arrived) return card.classList.remove('in'); if (card.dataset.i !== String(i)) { const s = STAGES[i]; card.dataset.i = i; card.querySelector('h2').textContent = s.title; card.querySelector('p').textContent = s.blurb; card.querySelector('dl').replaceChildren(...s.metrics.map(([k, v]) => { const d = document.createElement('div'), a = document.createElement('dt'), b = document.createElement('dd'); a.textContent = k; b.textContent = v; d.append(a, b); return d; })); } card.classList.add('in'); }

async function go(i) { want = i; setPause(false); if (still) { at = i; const m = frame.querySelector('img'); m.src = poster(i); return ui(i, true); } ui(i, false); preload(i); if (running) { if (top && !top.loop && !touring) top.playbackRate = 1.8; return; } running = true;
  try { let fade = 180; if (touring) { touring = false; label(); fade = 320; } let settled = false;
    while (!settled) { const t = want; if (at === t) { await show(clip(at, 'loop'), fade); settled = want === at; fade = settled ? 0 : 180; if (settled) ui(at, true); }
      else if (at) { const v = await show(clip(at, 'out'), fade); await ended(v); at = 0; fade = 0; } else { preload(t); const v = await show(clip(t, 'in'), fade); at = t; await ended(v); fade = 0; } }
  } catch (e) { console.error(e); at = want; frame.querySelector('img').src = poster(at); for (const v of Object.values(vids)) v.style.opacity = 0; top = null; ui(at, true); } running = false; }

// full tour: one film, the text follows the clock it was rendered with
const C = META.clock, stop = (t) => { t -= C.hold0; if (t < 0) return [0, true]; const n = STAGES.length - 1, st = C.fly + C.hold, k = Math.floor(t / st); return k >= n ? [0, false] : [k + 1, t - k * st > C.fly - .5]; };
const label = () => { bTour.textContent = touring ? 'Stop tour' : 'Play full tour'; };
async function tour() { if (touring) return go(at); if (at || running) { await go(0); while (running) await wait(60); } touring = true; label(); setPause(false); let v; try { v = await show('tour', 180); } catch { touring = false; label(); return; } v.ontimeupdate = () => { if (!touring) return; const [i, here] = stop(v.currentTime); at = i; want = i; ui(i, here); }; v.onended = async () => { if (!touring) return; touring = false; at = want = 0; label(); await show(clip(0, 'loop'), 0); ui(0, true); }; }
function setPause(p) { paused = p; bPause.textContent = p ? 'Play' : 'Pause'; if (top) p ? top.pause() : top.play().catch(() => {}); }

STAGES.forEach((s, i) => { if (!only.includes(i)) return; const b = document.createElement('button'); b.type = 'button'; b.dataset.i = i; b.textContent = s.label; b.onclick = () => go(i); b.onpointerenter = b.onfocus = () => preload(i); nav.append(b); if (!i) return; const p = document.createElement('button'); p.type = 'button'; p.className = 'fp-pin'; p.tabIndex = -1; p.textContent = s.label; [p.style.left, p.style.top] = META.pins[i - 1].map((x) => x + '%'); p.onclick = () => go(i); p.onpointerenter = () => preload(i); $('.fp-pins').append(p); });
bTour.onclick = tour; bTour.hidden = still || (packed && !packed.tour); bPause.hidden = still; bPause.onclick = () => setPause(!paused); root.addEventListener('keydown', (e) => { const k = only.indexOf(want), n = only.length; if (e.key === 'ArrowRight') go(only[(k + 1) % n]); else if (e.key === 'ArrowLeft') go(only[(k + n - 1) % n]); else if (e.key === 'Escape' && want) go(0); });
document.addEventListener('visibilitychange', () => { if (!paused && top) document.hidden ? top.pause() : top.play().catch(() => {}); });
frame.querySelector('img').src = poster(0); ui(0, true); if (!still) show(clip(0, 'loop'), 300).catch((e) => console.error(e)); window.plantTour = { go, tour, state: () => ({ at, want, running, touring, top: Object.keys(vids).find((n) => vids[n] === top) }) };
