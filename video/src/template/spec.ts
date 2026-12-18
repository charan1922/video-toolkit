import type {Beats} from '../kit/beat';
import type {Enter} from '../kit/fx';

/** One shot of the reel. `beats` is how long it lasts; every cut lands on a beat of the music. */
export type Shot =
  | {kind: 'photo'; src: string; beats: number; drift?: 'in' | 'up' | 'down'; enter?: Enter; caption?: string}
  | {kind: 'stack'; top: string; bottom: string; beats: number; enter?: Enter}
  | {kind: 'clip'; src: string; from: number; beats: number; landscape?: boolean; rate?: number; enter?: Enter; caption?: string}
  | {kind: 'dual'; src: string; from: number; beats: number; enter?: Enter; caption?: string};

/** A voice (speech or singing) laid over the music. The music ducks under it, smoothly. */
export type Vox = {src: string; atBeat: number; beats: number};

export type ReelSpec = {
  /** Big script title on the first card. */
  title: string;
  subtitle: string;
  /** Closing card. */
  closing: string;
  closingNote: string;
  /** Tempo of the music (tools/beat_grid.py gives both numbers). */
  beats: Beats;
  /** Music file, relative to video/public/. */
  music: string;
  /** Beat of the song that falls on the first frame of the reel. */
  musicStartBeat: number;
  titleBeats: number;
  endBeats: number;
  /** Seconds of silence-fade kept after the last beat. */
  tail: number;
  shots: Shot[];
  vox?: Vox[];
};

/**
 * The demo reel. It plays the placeholder media from video/public/demo/ (made by tools/make_demo_media.py).
 * To make your own: put your media under video/public/media/ (tools/prep_media.sh), then change the
 * paths, beats and texts below. Nothing else needs touching.
 */
export const DEMO: ReelSpec = {
  title: 'Your Title',
  subtitle: 'A SHORT SUBTITLE · 2026',
  closing: 'Thank You',
  closingNote: 'MADE WITH THE REEL TEMPLATE',
  beats: {bpm: 120, firstBeat: 0},
  music: 'demo/music.wav',
  musicStartBeat: 0,
  titleBeats: 8,
  endBeats: 8,
  tail: 1.2,
  shots: [
    {kind: 'photo', src: 'demo/photo1.jpg', beats: 4, drift: 'in', caption: 'Photos are shown whole'},
    {kind: 'photo', src: 'demo/photo2.jpg', beats: 4, drift: 'up', enter: 'rise'},
    {kind: 'stack', top: 'demo/photo3.jpg', bottom: 'demo/photo1.jpg', beats: 4, enter: 'zoom'},
    {kind: 'clip', src: 'demo/clip.mp4', from: 0, beats: 6, landscape: true, enter: 'slideL', caption: 'A clip'},
    {kind: 'photo', src: 'demo/photo4.jpg', beats: 4, drift: 'down', enter: 'iris'},
    {kind: 'dual', src: 'demo/clip.mp4', from: 1, beats: 6, enter: 'rise', caption: 'Whole room + close-up'},
  ],
  vox: [],
};
