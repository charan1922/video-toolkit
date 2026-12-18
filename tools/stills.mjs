// Render many stills of one composition with a single bundle + browser.
// Usage: node stills.mjs <compId> <outDir> <scale> <sec> [sec...]
import {bundle} from '@remotion/bundler';
import {openBrowser, renderStill, selectComposition} from '@remotion/renderer';
import path from 'node:path';

const [compId, outDir, scale, ...secs] = process.argv.slice(2);
import {fileURLToPath} from 'node:url';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../video');
const serveUrl = await bundle({entryPoint: path.join(root, 'src/index.ts'), rootDir: root, publicDir: path.join(root, 'public')});
const browser = await openBrowser('chrome', {chromiumOptions: {gl: 'angle'}});
const composition = await selectComposition({serveUrl, id: compId, puppeteerInstance: browser});
for (const s of secs) {
  const frame = Math.min(composition.durationInFrames - 1, Math.round(Number(s) * composition.fps));
  const output = path.join(outDir, `${compId}_${String(s).padStart(6, '0')}.jpg`);
  await renderStill({serveUrl, composition, frame, output, imageFormat: 'jpeg', jpegQuality: 85, scale: Number(scale), puppeteerInstance: browser});
  console.log('still', s, output);
}
await browser.close({silent: true});
