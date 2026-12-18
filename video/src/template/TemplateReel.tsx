import {Audio} from '@remotion/media';
import React from 'react';
import {AbsoluteFill, interpolate, Sequence, staticFile} from 'remotion';
import {beatLen, songTime} from '../kit/beat';
import {Bokeh, CapsLine, Clip, DualView, Enter, type Enter as EnterType, Flare, Grain, LowerThird, Photo, Rule, ScriptTitle, Snow, Stack, Vignette} from '../kit/fx';
import {C, f, FPS, H, W} from '../kit/theme';
import {DEMO, type ReelSpec, type Shot} from './spec';

export {W, H, FPS};

const MUSIC = 0.62; // music level when nobody is talking or singing
const DUCK = 0.2; // ...and under a voice (fraction of MUSIC)
const XF = 6; // frames a voice starts before its cut, so it crossfades over the join
const OV = 10; // frames a moving entrance overlaps the previous shot, landing exactly on the beat
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;


/** Turns the spec into frame ranges: title card, every shot, closing card. */
const plan = (spec: ReelSpec) => {
  const bl = beatLen(spec.beats);
  const at = (beat: number) => f(beat * bl);
  const items: {from: number; to: number; enter: EnterType; body: (dur: number) => React.ReactNode}[] = [];

  items.push({
    from: 0, to: at(spec.titleBeats), enter: 'cut',
    body: (dur) => (
      <AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 40%, ${C.pine}, ${C.night} 70%)`}}>
        <Bokeh count={26} />
        <ScriptTitle text={spec.title} size={200} at={6} y={-60} out={dur - 12} />
        <Rule at={24} y={150} />
        <CapsLine text={spec.subtitle} size={34} at={30} y={230} out={dur - 12} />
      </AbsoluteFill>
    ),
  });

  let beat = spec.titleBeats;
  for (const s of spec.shots) {
    const from = at(beat);
    const to = at(beat + s.beats);
    const caption = 'caption' in s ? s.caption : undefined;
    const body = (dur: number) => (
      <>
        {s.kind === 'photo' && <Photo src={s.src} dur={dur} drift={s.drift ?? 'in'} />}
        {s.kind === 'stack' && <Stack top={s.top} bottom={s.bottom} dur={dur} />}
        {s.kind === 'clip' && <Clip src={s.src} from={s.from} landscape={s.landscape} rate={s.rate} />}
        {s.kind === 'dual' && <DualView src={s.src} from={s.from} />}
        {caption ? <LowerThird title={caption} label="" dur={dur} /> : null}
      </>
    );
    items.push({from, to, enter: s.enter ?? 'cut', body});
    beat += s.beats;
  }

  const endFrom = at(beat);
  const total = at(beat + spec.endBeats) + f(spec.tail);
  items.push({
    from: endFrom, to: total, enter: 'zoom',
    body: (dur) => (
      <AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 45%, ${C.pine}, ${C.night} 72%)`}}>
        <Bokeh count={20} />
        <ScriptTitle text={spec.closing} size={200} at={4} y={-40} out={dur - 18} />
        <Rule at={22} y={150} />
        <CapsLine text={spec.closingNote} size={30} at={28} y={230} out={dur - 18} />
      </AbsoluteFill>
    ),
  });
  return {items, total};
};

/** Total length in frames, for the composition registration. */
export const reelFrames = (spec: ReelSpec) => plan(spec).total;

/** Music level (0..1) at film second t: full, ducked to DUCK under any voice, with smooth ramps. */
const musicLevel = (spec: ReelSpec, t: number, total: number) => {
  const bl = beatLen(spec.beats);
  const bump = Math.max(0, ...(spec.vox ?? []).map((v) => {
    const s = v.atBeat * bl;
    const e = (v.atBeat + v.beats) * bl;
    return interpolate(t, [s - 0.5, s - 0.1, e + 0.1, e + 0.5], [0, 1, 1, 0], clamp);
  }));
  const fadeIn = interpolate(t, [0, 0.4], [0, 1], clamp);
  const fadeOut = interpolate(t, [total / FPS - 1.4, total / FPS], [1, 0], clamp);
  return (1 - (1 - DUCK) * bump) * fadeIn * fadeOut;
};

export const TemplateReel: React.FC<{spec?: ReelSpec}> = ({spec = DEMO}) => {
  const {items, total} = plan(spec);
  const bl = beatLen(spec.beats);
  return (
    <AbsoluteFill style={{backgroundColor: C.night}}>
      {items.map((it, i) => {
        // a moving entrance starts OV frames early, over the outgoing shot, and lands on the cut (the beat)
        const moving = it.enter !== 'cut' && it.from >= OV;
        const ov = moving ? OV : 0;
        const from = it.from - ov;
        const dur = Math.max(1, it.to - it.from + ov);
        return (
          <Sequence key={i} from={from} durationInFrames={dur} name={i === 0 ? 'title' : i === items.length - 1 ? 'closing' : `shot ${i}`}>
            <Enter type={it.enter} len={ov || 12}>{it.body(dur)}</Enter>
            {i > 0 && i < items.length - 1 ? <Flare at={ov} side={i % 2 ? 'right' : 'left'} power={0.5} /> : null}
          </Sequence>
        );
      })}

      <Snow count={80} opacity={0.7} />
      <Vignette strength={0.6} />
      <Grain amount={0.05} />

      <Sequence from={0} durationInFrames={total} name="music">
        <Audio src={staticFile(spec.music)} trimBefore={Math.round(songTime(spec.beats, spec.musicStartBeat) * FPS)}
          volume={(fr) => MUSIC * musicLevel(spec, fr / FPS, total)} />
      </Sequence>
      {(spec.vox ?? []).map((v, i) => {
        const start = f(v.atBeat * bl) - XF;
        const len = f((v.atBeat + v.beats) * bl) - f(v.atBeat * bl) + 2 * XF;
        return (
          <Sequence key={i} from={start} durationInFrames={len} name={`voice ${i + 1}`}>
            {/* tools/vox_clean.sh outputs start 0.3 s (9 frames) before the segment; we enter XF frames early */}
            <Audio src={staticFile(v.src)} trimBefore={9 - XF}
              volume={(fr) => interpolate(fr, [0, 2 * XF, len - 2 * XF, len], [0, 1, 1, 0], clamp)} />
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};
