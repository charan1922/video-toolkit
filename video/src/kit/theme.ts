/** Frame size, palette and picture grade shared by the reel kit. Portrait 1080x1920 at 30 fps. */
export const FPS = 30;
export const W = 1080;
export const H = 1920;

/** Seconds to whole frames. */
export const f = (sec: number) => Math.round(sec * FPS);

/** Festive night palette: change it to restyle every effect and title in the kit. */
export const C = {
  night: '#0b1413',
  pine: '#12302a',
  cranberry: '#9e1b32',
  gold: '#e6c27a',
  goldDeep: '#b8893b',
  cream: '#fbf3e4',
};

/** CSS filter applied to every photo and clip: a little contrast and warmth. */
export const GRADE = 'contrast(1.06) saturate(1.1) sepia(0.06) brightness(1.02)';
