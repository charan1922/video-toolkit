import {Composition} from 'remotion';
import {FPS, H, W} from './kit/theme';
import {DEMO} from './template/spec';
import {reelFrames, TemplateReel} from './template/TemplateReel';

export const RemotionRoot = () => (
  <>
    {/* Edit video/src/template/spec.ts, or copy it and register one Composition per reel. */}
    <Composition id="Template-Reel" component={TemplateReel} width={W} height={H} fps={FPS} durationInFrames={reelFrames(DEMO)} defaultProps={{}} />
  </>
);
