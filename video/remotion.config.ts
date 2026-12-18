import {Config} from '@remotion/cli/config';

// @remotion/effects (grading, grain, light leaks, film burn) run on WebGL2.
Config.setChromiumOpenGlRenderer('angle');
Config.setVideoImageFormat('jpeg');
Config.setJpegQuality(95);
