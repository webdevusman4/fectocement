'use client';

import React, { useEffect, useRef, useState } from 'react';
import { ChevronDown } from 'lucide-react';
import { STAGES } from '../../../../plant-3d/stages.js';
import META from '../../../../plant-3d/tour/meta.json';
import { clipSize, createPlantTour, wantsStill, type TourState } from '../../../../plant-3d/tour/engine.js';
import css from './PlantTourHero.module.css';

/**
 * Homepage hero: intro copy over a video of the 3D plant, then a tour of every production stage.
 *
 * The clips are plain MP4 files in /public/plant-tour, played by plant-3d/tour/engine.js (no framework, no live 3D),
 * so this block can move to WordPress: the engine, the CSS file and the markup below are all it needs.
 * Copy and sample figures live in plant-3d/stages.js. The former hero is still in PlantAnatomy.tsx (variant="hero").
 */
const BASE = '/plant-tour';
const INTRO = {
  eyebrow: 'Fecto Cement · Since 1981',
  title: "Building Pakistan's Future.",
  sub: 'High-performance cement for the towers, motorways and dams this country is built on.',
};
const FIRST: TourState = { stage: 0, here: true, touring: false, paused: false, busy: false, poster: 0 };
const FOCUS =
  'focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#F4D5AB] focus-visible:ring-offset-2 focus-visible:ring-offset-[#0A0F1F]';

type Player = ReturnType<typeof createPlantTour>;

export default function PlantTourHero({ onRequestQuote }: { onRequestQuote: () => void }) {
  const videos = useRef<HTMLDivElement>(null);
  const nav = useRef<HTMLElement>(null);
  const player = useRef<Player | null>(null);
  const moveFocus = useRef(false);
  const [tour, setTour] = useState<TourState>(FIRST);
  const [exploring, setExploring] = useState(false);
  const [still, setStill] = useState(false);
  const [shown, setShown] = useState(0); // the card keeps its old text while it fades out

  useEffect(() => {
    if (!videos.current) return;
    const size = clipSize();
    const noVideo = wantsStill();
    setStill(noVideo);
    setTour(FIRST);
    const p = createPlantTour({
      frame: videos.current,
      ids: STAGES.map((s) => s.id),
      clock: META.clock,
      src: (clip) => `${BASE}/video/${size}/${clip}.mp4`,
      onChange: setTour,
      still: noVideo,
    });
    player.current = p;
    // The still image is the first paint. The video starts once the rest of the page has loaded.
    if (document.readyState === 'complete') p.start();
    else window.addEventListener('load', p.start, { once: true });
    return () => {
      window.removeEventListener('load', p.start);
      p.destroy();
      player.current = null;
    };
  }, []);

  useEffect(() => {
    if (tour.here) setShown(tour.stage);
  }, [tour.here, tour.stage]);

  // "Explore the plant" disappears once it is pressed, so hand the focus to the stage buttons
  useEffect(() => {
    if (!exploring || !moveFocus.current) return;
    moveFocus.current = false;
    (nav.current?.children[0] as HTMLElement | undefined)?.focus({ preventScroll: true });
  }, [exploring]);

  // Below the desktop width the stage buttons scroll sideways: keep the current one in view
  useEffect(() => {
    const bar = nav.current;
    const b = bar?.children[tour.stage] as HTMLElement | undefined;
    if (bar && b && bar.scrollWidth > bar.clientWidth) {
      bar.scrollTo({ left: b.offsetLeft - bar.clientWidth / 2 + b.offsetWidth / 2, behavior: still ? 'auto' : 'smooth' });
    }
  }, [tour.stage, still]);

  const go = (i: number) => {
    setExploring(true);
    player.current?.go(i);
  };
  const explore = () => {
    moveFocus.current = true;
    setExploring(true);
  };
  const playTour = () => {
    setExploring(true);
    player.current?.tour();
  };
  const onKeyDown = (e: React.KeyboardEvent) => {
    const step = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0;
    if (step) go((tour.stage + step + STAGES.length) % STAGES.length);
    else if (e.key === 'Escape' && tour.stage) go(0);
    else return;
    e.preventDefault();
    if (step && nav.current?.contains(document.activeElement)) {
      (nav.current.children[(tour.stage + step + STAGES.length) % STAGES.length] as HTMLElement).focus({ preventScroll: true });
    }
  };

  const card = STAGES[shown];
  const poster = `${BASE}/poster/${STAGES[tour.poster].id}`;

  return (
    <section
      id="plant-tour"
      data-tone="dark"
      data-exploring={exploring}
      data-overview={tour.here && tour.stage === 0}
      data-busy={tour.busy}
      aria-label="Inside the Sangjani plant"
      className={css.hero}
    >
      <div className={css.frame}>
        <picture>
          <source media="(max-width: 900px) and (orientation: portrait)" srcSet={`${poster}-800.webp`} />
          {/* eslint-disable-next-line @next/next/no-img-element -- already sized and compressed, and it has to work without Next.js */}
          <img src={`${poster}.webp`} alt="The Fecto Cement plant with its quarry, kiln, silos and solar field" fetchPriority="high" />
        </picture>
        <div ref={videos} className={css.videos} />
        <div className={css.pins}>
          {STAGES.slice(1).map((s, i) => (
            <button
              key={s.id}
              type="button"
              tabIndex={-1}
              className={css.pin}
              style={{ left: `${META.pins[i][0]}%`, top: `${META.pins[i][1]}%` }}
              onClick={() => go(i + 1)}
              onPointerEnter={() => player.current?.preload(i + 1)}
            >
              {s.label}
            </button>
          ))}
        </div>
      </div>
      <div className={css.scrim} aria-hidden="true" />
      <div className={css.line} aria-hidden="true" />

      <div className={css.intro}>
        <span className="font-mono text-xs uppercase tracking-[0.18em] text-[#F4D5AB] md:text-sm">{INTRO.eyebrow}</span>
        <h1 className="mt-3 max-w-2xl font-display text-4xl font-bold leading-[1.04] tracking-tight text-white sm:text-5xl lg:text-6xl">{INTRO.title}</h1>
        <p className="mt-4 max-w-xl text-base leading-relaxed text-white/80 md:mt-5 md:text-lg">{INTRO.sub}</p>
        <div className="mt-6 flex flex-wrap items-center gap-3 md:mt-8">
          <button
            type="button"
            onClick={onRequestQuote}
            className={`rounded-full bg-white px-6 py-3 text-sm font-semibold text-[#000080] shadow-sm transition-colors hover:bg-[#F4D5AB] md:text-base ${FOCUS}`}
          >
            Request a bulk quote
          </button>
          <button
            type="button"
            onClick={explore}
            className={`flex items-center gap-2 rounded-full border border-white/25 bg-white/10 px-6 py-3 text-sm font-semibold text-white backdrop-blur-md transition-colors hover:bg-white/20 md:text-base ${FOCUS}`}
          >
            Explore the plant
            <ChevronDown className="size-4" aria-hidden="true" />
          </button>
        </div>
      </div>

      <p className={css.note}>Illustrative 3D model, sample figures</p>

      <div className={css.dock} onKeyDown={onKeyDown}>
        <div className={css.card} data-in={exploring && tour.here} aria-live="polite">
          <h2>{card.title}</h2>
          <p>{card.blurb}</p>
          <dl>
            {card.metrics.map(([label, value]) => (
              <div key={label}>
                <dt>{label}</dt>
                <dd>{value}</dd>
              </div>
            ))}
          </dl>
        </div>
        <div className={css.bars}>
          <nav ref={nav} className={css.nav} aria-label="Production stages">
            {STAGES.map((s, i) => (
              <button
                key={s.id}
                type="button"
                aria-current={exploring && i === tour.stage ? 'step' : undefined}
                onClick={() => go(i)}
                onPointerEnter={() => player.current?.preload(i)}
                onFocus={() => player.current?.preload(i)}
              >
                {s.label}
              </button>
            ))}
          </nav>
          {!still && (
            <div className={css.tools}>
              <button type="button" onClick={playTour}>
                {tour.touring ? 'Stop tour' : 'Play full tour'}
              </button>
              <button type="button" onClick={() => player.current?.setPaused(!tour.paused)}>
                {tour.paused ? 'Play' : 'Pause'}
              </button>
            </div>
          )}
        </div>
      </div>
    </section>
  );
}
