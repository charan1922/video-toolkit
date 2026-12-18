import {Video} from '@remotion/media';
import React from 'react';
import {AbsoluteFill, Easing, Img, interpolate, random, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {loadFont as loadGreatVibes} from '@remotion/google-fonts/GreatVibes';
import {loadFont as loadMarcellusSC} from '@remotion/google-fonts/MarcellusSC';
import {loadFont as loadBodoni} from '@remotion/google-fonts/BodoniModa';
import {C, GRADE} from './theme';

/** Flowing script for titles. */
export const script = loadGreatVibes('normal', {weights: ['400'], subsets: ['latin']}).fontFamily;
/** Engraved small capitals for the quiet lines. */
export const caps = loadMarcellusSC('normal', {weights: ['400'], subsets: ['latin']}).fontFamily;
/** Fashion serif for dates and numbers. */
export const serif = loadBodoni('italic', {weights: ['400', '500'], subsets: ['latin']}).fontFamily;

const ease = Easing.bezier(0.22, 1, 0.36, 1);
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

// ---------------------------------------------------------------- atmosphere -------

/** Soft falling particles (snow) in three depths. Deterministic (seeded), loops forever. */
export const Snow: React.FC<{count?: number; opacity?: number}> = ({count = 110, opacity = 1}) => {
  const frame = useCurrentFrame();
  const {width, height} = useVideoConfig();
  return (
    <AbsoluteFill style={{pointerEvents: 'none', opacity}}>
      {Array.from({length: count}, (_, i) => {
        const depth = i % 3; // 0 far, 2 near
        const size = [5, 9, 16][depth] * (0.7 + random(`s${i}`) * 0.6);
        const speed = [1.3, 2.2, 3.6][depth] * (0.8 + random(`v${i}`) * 0.4);
        const x0 = random(`x${i}`) * width;
        const y = ((random(`y${i}`) * (height + 200) + frame * speed) % (height + 200)) - 100;
        const x = x0 + Math.sin(frame / (40 + depth * 12) + i) * (18 + depth * 10);
        return (
          <div key={i} style={{
            position: 'absolute', left: x, top: y, width: size, height: size, borderRadius: '50%',
            background: 'radial-gradient(circle, rgba(255,255,255,0.95) 0%, rgba(255,255,255,0.5) 45%, rgba(255,255,255,0) 72%)',
            filter: depth === 2 ? 'blur(1.6px)' : depth === 0 ? 'blur(0.4px)' : undefined,
            opacity: [0.45, 0.7, 0.85][depth],
          }} />
        );
      })}
    </AbsoluteFill>
  );
};

/** Out-of-focus lights drifting: warm gold with a few red and green tints. */
export const Bokeh: React.FC<{count?: number; opacity?: number}> = ({count = 22, opacity = 1}) => {
  const frame = useCurrentFrame();
  const {width, height} = useVideoConfig();
  const tints = ['255,206,120', '255,226,170', '255,190,95', '230,80,90', '140,200,150'];
  return (
    <AbsoluteFill style={{pointerEvents: 'none', mixBlendMode: 'screen', opacity}}>
      {Array.from({length: count}, (_, i) => {
        const r = 40 + random(`br${i}`) * 120;
        const x = random(`bx${i}`) * width + Math.sin(frame / 90 + i) * 30;
        const y = random(`by${i}`) * height - ((frame * (0.25 + random(`bs${i}`) * 0.5)) % (height + 300)) + 150;
        const yy = ((y % (height + 300)) + height + 300) % (height + 300) - 150;
        const tint = tints[Math.floor(random(`bt${i}`) * tints.length)];
        const pulse = 0.55 + 0.45 * Math.sin(frame / (25 + (i % 7) * 6) + i * 1.7);
        return (
          <div key={i} style={{
            position: 'absolute', left: x - r, top: yy - r, width: r * 2, height: r * 2, borderRadius: '50%',
            background: `radial-gradient(circle, rgba(${tint},0.55) 0%, rgba(${tint},0.28) 42%, rgba(${tint},0) 70%)`,
            opacity: 0.35 + 0.4 * pulse,
          }} />
        );
      })}
    </AbsoluteFill>
  );
};

/** Moving film grain (SVG turbulence, reseeded every 2 frames). */
export const Grain: React.FC<{amount?: number}> = ({amount = 0.07}) => {
  const frame = useCurrentFrame();
  const seed = Math.floor(frame / 2) % 12;
  return (
    <AbsoluteFill style={{pointerEvents: 'none', mixBlendMode: 'overlay', opacity: amount * 4}}>
      <svg width="100%" height="100%">
        <filter id={`g${seed}`}>
          <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" seed={seed} stitchTiles="stitch" />
          <feColorMatrix type="saturate" values="0" />
        </filter>
        <rect width="100%" height="100%" filter={`url(#g${seed})`} />
      </svg>
    </AbsoluteFill>
  );
};

export const Vignette: React.FC<{strength?: number}> = ({strength = 0.55}) => (
  <AbsoluteFill style={{pointerEvents: 'none', background: `radial-gradient(ellipse 75% 62% at 50% 46%, rgba(0,0,0,0) 55%, rgba(5,8,8,${strength}) 100%)`}} />
);

/** Warm light leak that blooms over a cut and fades. `at` = frame of the cut (local). */
export const Flare: React.FC<{at: number; side?: 'left' | 'right' | 'top'; power?: number}> = ({at, side = 'right', power = 1}) => {
  const frame = useCurrentFrame();
  const o = interpolate(frame, [at - 6, at, at + 14], [0, 0.85 * power, 0], {...clamp, easing: Easing.out(Easing.quad)});
  if (o <= 0) return null;
  const pos = side === 'left' ? '0% 40%' : side === 'top' ? '50% 0%' : '100% 55%';
  return (
    <AbsoluteFill style={{pointerEvents: 'none', mixBlendMode: 'screen', opacity: o,
      background: `radial-gradient(ellipse 80% 70% at ${pos}, rgba(255,200,120,0.95) 0%, rgba(255,140,60,0.55) 35%, rgba(180,40,60,0.2) 60%, rgba(0,0,0,0) 80%)`}} />
  );
};

// ---------------------------------------------------------------- media --------------

/** Blurred, darkened copy that fills the frame behind a whole (uncropped) picture. */
const Backdrop: React.FC<{src: string}> = ({src}) => (
  <AbsoluteFill>
    <Img src={src} style={{width: '100%', height: '100%', objectFit: 'cover', filter: 'blur(38px) brightness(0.42) saturate(1.25)', transform: 'scale(1.15)'}} />
  </AbsoluteFill>
);

/**
 * A photo (path relative to public/) shown WHOLE (no head ever cropped) over its own blurred backdrop, with a slow drift.
 * Portrait 3:4 photos fill the width; landscape ones sit in the middle band.
 */
export const Photo: React.FC<{src: string; dur: number; drift?: 'up' | 'down' | 'in'; y?: number}> = ({src: file, dur, drift = 'in', y = 0}) => {
  const frame = useCurrentFrame();
  const src = staticFile(file);
  const p = interpolate(frame, [0, dur], [0, 1], clamp);
  const s = drift === 'in' ? interpolate(p, [0, 1], [0.965, 1.0]) : 0.985;
  const ty = drift === 'up' ? interpolate(p, [0, 1], [24, -24]) : drift === 'down' ? interpolate(p, [0, 1], [-24, 24]) : 0;
  return (
    <AbsoluteFill style={{backgroundColor: C.night}}>
      <Backdrop src={src} />
      <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', transform: `translateY(${y + ty}px) scale(${s})`}}>
        <Img src={src} style={{width: '100%', height: '100%', objectFit: 'contain', filter: GRADE,
          boxShadow: '0 30px 80px rgba(0,0,0,0.55)'}} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/**
 * A landscape clip told in two views: the whole room on top (16:9, nothing cut), and below it a
 * close-up of the middle of the frame. The close-up shows 55% of the width centred at `cx`, so
 * people at the far edges fall fully outside it (no head is ever half-cut).
 */
export const DualView: React.FC<{src: string; from: number; cx?: number}> = ({src, from, cx = 0.48}) => {
  const {fps} = useVideoConfig();
  const file = staticFile(src);
  const trim = Math.round(from * fps);
  const topH = 608;
  const botH = 1100;
  const botW = (botH * 16) / 9; // 1956
  const left = 540 - botW * cx;
  return (
    <AbsoluteFill style={{backgroundColor: C.night}}>
      <div style={{position: 'absolute', left: 0, top: 110, width: 1080, height: topH, overflow: 'hidden', boxShadow: '0 20px 60px rgba(0,0,0,0.6)'}}>
        <Video src={file} trimBefore={trim} muted objectFit="cover" style={{filter: GRADE}} />
      </div>
      <div style={{position: 'absolute', left: 0, top: 110 + topH + 30, width: 1080, height: botH, overflow: 'hidden', boxShadow: '0 20px 60px rgba(0,0,0,0.6)'}}>
        <div style={{position: 'absolute', left, top: 0, width: botW, height: botH}}>
          <Video src={file} trimBefore={trim} muted objectFit="cover" style={{filter: GRADE}} />
        </div>
      </div>
    </AbsoluteFill>
  );
};

/**
 * Two landscape photos (paths relative to public/) stacked in one portrait frame, each shown whole (4:3 at full width = 810 px tall).
 * The top one is there from the start; the bottom one slides up into place `delay` frames later.
 */
export const Stack: React.FC<{top: string; bottom: string; dur: number; delay?: number}> = ({top, bottom, dur, delay = 14}) => {
  const frame = useCurrentFrame();
  const gap = 36;
  const h = 810;
  const y0 = (1920 - (2 * h + gap)) / 2;
  const p = interpolate(frame, [delay, delay + 16], [0, 1], {...clamp, easing: ease});
  const drift = interpolate(frame, [0, dur], [10, -10], clamp);
  const pic = (file: string, y: number, extra: React.CSSProperties = {}) => (
    <div style={{position: 'absolute', left: 0, top: y, width: 1080, height: h, overflow: 'hidden', boxShadow: '0 24px 70px rgba(0,0,0,0.6)', ...extra}}>
      <Img src={staticFile(file)} style={{width: '100%', height: '100%', objectFit: 'contain', filter: GRADE}} />
    </div>
  );
  return (
    <AbsoluteFill style={{backgroundColor: C.night}}>
      <Backdrop src={staticFile(top)} />
      <AbsoluteFill style={{transform: `translateY(${drift}px)`}}>
        {pic(top, y0)}
        {pic(bottom, y0 + h + gap, {transform: `translateY(${(1 - p) * 260}px)`, opacity: p})}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/**
 * A video clip. Portrait clips fill the frame; landscape clips are shown whole over a blurred backdrop.
 * `from` = second inside the source file to start at.
 */
export const Clip: React.FC<{src: string; from: number; landscape?: boolean; volume?: number | ((f: number) => number); rate?: number; zoom?: number}> = ({src, from, landscape, volume = 0, rate = 1, zoom = 1}) => {
  const {fps} = useVideoConfig();
  const file = staticFile(src);
  const muted = volume === 0;
  const v = <Video src={file} trimBefore={Math.round(from * fps)} playbackRate={rate} muted={muted} volume={muted ? undefined : volume}
    objectFit={landscape ? 'contain' : 'cover'} style={{filter: GRADE, transform: `scale(${zoom})`, transformOrigin: '50% 30%'}} />;
  if (!landscape) return <AbsoluteFill style={{backgroundColor: C.night}}>{v}</AbsoluteFill>;
  // landscape: whole frame in a centred 16:9 box over a blurred, enlarged copy
  return (
    <AbsoluteFill style={{backgroundColor: C.night}}>
      <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', filter: 'blur(40px) brightness(0.4) saturate(1.3)'}}>
        <div style={{width: 1080 * 3.2, height: 1920, position: 'relative'}}>
          <Video src={file} trimBefore={Math.round(from * fps)} playbackRate={rate} muted objectFit="cover" />
        </div>
      </AbsoluteFill>
      <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center'}}>
        <div style={{width: 1080, height: 608, position: 'relative', boxShadow: '0 30px 80px rgba(0,0,0,0.6)'}}>
          <Video src={file} trimBefore={Math.round(from * fps)} playbackRate={rate} muted={muted} volume={muted ? undefined : volume}
            objectFit="cover" style={{filter: GRADE}} />
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- shot wrapper -------

export type Enter = 'cut' | 'rise' | 'zoom' | 'slideL' | 'slideR' | 'iris';

/** Entry move for a shot, over its first `len` frames. */
export const Enter: React.FC<{type: Enter; len?: number; children: React.ReactNode}> = ({type, len = 12, children}) => {
  const frame = useCurrentFrame();
  const p = interpolate(frame, [0, len], [0, 1], {...clamp, easing: ease});
  let style: React.CSSProperties = {};
  if (type === 'rise') style = {transform: `translateY(${(1 - p) * 140}px) scale(${1.04 - 0.04 * p})`, opacity: Math.min(1, p * 2)};
  if (type === 'zoom') style = {transform: `scale(${1.12 - 0.12 * p})`, filter: `blur(${(1 - p) * 10}px)`, opacity: Math.min(1, p * 1.6)};
  if (type === 'slideL') style = {transform: `translateX(${(1 - p) * 1080}px)`};
  if (type === 'slideR') style = {transform: `translateX(${-(1 - p) * 1080}px)`};
  if (type === 'iris') style = {clipPath: `circle(${p * 120}% at 50% 45%)`};
  return <AbsoluteFill style={style}>{children}</AbsoluteFill>;
};

// ---------------------------------------------------------------- type --------------

/** Widest a title may be: frame width minus a safe margin on each side. */
const SAFE_W = 1080 - 2 * 70;

/**
 * Gold script that writes itself on (left-to-right wipe with a soft edge) and glows.
 * The box is padded generously because script swashes overhang their letter boxes and the gold
 * fill (background-clip: text) would cut them off; the whole title is then shrunk to fit SAFE_W.
 */
export const ScriptTitle: React.FC<{text: string; size?: number; at?: number; len?: number; out?: number; y?: number; color?: string}> = ({text, size = 190, at = 0, len = 26, out, y = 0, color}) => {
  const frame = useCurrentFrame();
  const fit = React.useRef<HTMLDivElement>(null);
  const ink = React.useRef<HTMLDivElement>(null);
  React.useLayoutEffect(() => {
    if (!fit.current || !ink.current) return;
    const padX = size * 0.45; // the padding below, which is empty space
    const w = ink.current.scrollWidth - 2 * padX;
    fit.current.style.transform = `scale(${Math.min(1, SAFE_W / Math.max(1, w))})`;
  });
  const p = interpolate(frame, [at, at + len], [0, 1], {...clamp, easing: Easing.inOut(Easing.cubic)});
  const o = out === undefined ? 1 : interpolate(frame, [out, out + 10], [1, 0], clamp);
  const edge = p * 130 - 15;
  const mask = `linear-gradient(90deg, #000 ${edge}%, transparent ${edge + 15}%)`;
  return (
    <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', transform: `translateY(${y}px)`, opacity: o}}>
      <div ref={fit} style={{transformOrigin: '50% 50%'}}>
      <div ref={ink} style={{
        fontFamily: script, fontSize: size, lineHeight: 1.12, textAlign: 'center', padding: `${size * 0.22}px ${size * 0.45}px`, whiteSpace: 'pre',
        color: color ?? 'transparent',
        backgroundImage: color ? undefined : `linear-gradient(180deg, #fff6dc 0%, ${C.gold} 45%, ${C.goldDeep} 100%)`,
        WebkitBackgroundClip: color ? undefined : 'text', backgroundClip: color ? undefined : 'text',
        filter: 'drop-shadow(0 4px 18px rgba(0,0,0,0.55)) drop-shadow(0 0 26px rgba(255,200,120,0.35))',
        WebkitMaskImage: mask, maskImage: mask,
      }}>{text}</div>
      </div>
    </AbsoluteFill>
  );
};

/** Spaced small capitals that rise in letter by letter. */
export const CapsLine: React.FC<{text: string; size?: number; at?: number; y?: number; out?: number; spacing?: number; color?: string}> = ({text, size = 40, at = 0, y = 0, out, spacing = 0.38, color = C.cream}) => {
  const frame = useCurrentFrame();
  const o = out === undefined ? 1 : interpolate(frame, [out, out + 10], [1, 0], clamp);
  return (
    <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', transform: `translateY(${y}px)`, opacity: o}}>
      <div style={{fontFamily: caps, fontSize: size, color, letterSpacing: `${spacing}em`, textAlign: 'center', paddingLeft: `${spacing}em`,
        textShadow: '0 2px 14px rgba(0,0,0,0.7)', whiteSpace: 'nowrap'}}>
        {text.split('').map((ch, i) => {
          const p = interpolate(frame, [at + i * 1.2, at + i * 1.2 + 14], [0, 1], {...clamp, easing: ease});
          return <span key={i} style={{display: 'inline-block', opacity: p, transform: `translateY(${(1 - p) * 22}px)`}}>{ch === ' ' ? ' ' : ch}</span>;
        })}
      </div>
    </AbsoluteFill>
  );
};

/** Thin gold rule that draws outward from the centre. */
export const Rule: React.FC<{at?: number; y?: number; width?: number}> = ({at = 0, y = 0, width = 360}) => {
  const frame = useCurrentFrame();
  const p = interpolate(frame, [at, at + 18], [0, 1], {...clamp, easing: ease});
  return (
    <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', transform: `translateY(${y}px)`}}>
      <div style={{width: width * p, height: 2, background: `linear-gradient(90deg, transparent, ${C.gold}, transparent)`, boxShadow: `0 0 12px ${C.gold}`}} />
    </AbsoluteFill>
  );
};

/** Lower caption: a small spaced label and a title in script, on a soft dark scrim. */
export const LowerThird: React.FC<{title: string; label?: string; at?: number; dur: number}> = ({title, label = '♪ LIVE', at = 6, dur}) => {
  const frame = useCurrentFrame();
  const inP = interpolate(frame, [at, at + 16], [0, 1], {...clamp, easing: ease});
  const outP = interpolate(frame, [dur - 12, dur - 2], [1, 0], clamp);
  return (
    <AbsoluteFill style={{justifyContent: 'flex-end', alignItems: 'center', paddingBottom: 300, opacity: inP * outP}}>
      <div style={{position: 'absolute', bottom: 0, left: 0, right: 0, height: 620, background: 'linear-gradient(0deg, rgba(6,10,10,0.78), rgba(6,10,10,0))'}} />
      <div style={{fontFamily: caps, fontSize: 30, letterSpacing: '0.5em', color: C.gold, marginBottom: 6, transform: `translateY(${(1 - inP) * 20}px)`}}>{label}</div>
      <div style={{fontFamily: script, fontSize: 104, maxWidth: 940, textAlign: 'center', lineHeight: 1.1, padding: '0 30px', color: C.cream, textShadow: '0 4px 20px rgba(0,0,0,0.6)', transform: `translateY(${(1 - inP) * 30}px)`}}>{title}</div>
    </AbsoluteFill>
  );
};
