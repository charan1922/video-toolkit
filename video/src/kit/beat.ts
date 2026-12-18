/**
 * Beat helpers. Get bpm and firstBeat for your song with tools/beat_grid.py, then place every cut on a beat
 * so the picture lands with the music.
 */
export type Beats = {bpm: number; firstBeat: number};

/** Seconds per beat. */
export const beatLen = (b: Beats) => 60 / b.bpm;

/** Song time (s) of beat number n (beat 0 = the first beat of the song). */
export const songTime = (b: Beats, n: number) => b.firstBeat + n * beatLen(b);
