import assert from 'node:assert/strict';
import test from 'node:test';

import { measureBalloonLettering, validateManifest } from '../scripts/validate_comic_lettering.mjs';

const manifest = (glyphBounds, safeBox = { left: 20, top: 20, right: 180, bottom: 80 }) => ({
  version: 1,
  canvas: { width: 200, height: 100 },
  blocks: [{ id: 'bubble-1', safeBox, glyphBounds }],
});

test('accepts rendered glyphs inside the declared safe box', () => {
  assert.deepEqual(validateManifest(manifest({ left: 30, top: 30, right: 170, bottom: 70 })), []);
});

test('rejects glyphs crossing a balloon safe box', () => {
  assert.deepEqual(validateManifest(manifest({ left: 10, top: 30, right: 170, bottom: 70 })), [
    'bubble-1: rendered glyphs exceed the safeBox',
  ]);
});

test('rejects a safe box outside the canvas', () => {
  assert.deepEqual(
    validateManifest(manifest({ left: 30, top: 30, right: 170, bottom: 70 }, { left: 20, top: 20, right: 205, bottom: 80 })),
    ['bubble-1: safeBox exceeds the canvas'],
  );
});

test('rejects missing render evidence', () => {
  assert.deepEqual(validateManifest({ canvas: { width: 200, height: 100 }, blocks: [{ id: 'bubble-1' }] }), [
    'bubble-1: safeBox is missing or invalid',
  ]);
});

test('rejects ink inside the rectangle but too close to a curved contour', () => {
  const width = 21;
  const height = 21;
  const body = Uint8Array.from({ length: width * height }, (_, pixel) =>
    Math.hypot(pixel % width - 10, Math.floor(pixel / width) - 10) <= 9);
  const ink = new Uint8Array(width * height);
  ink[4 * width + 4] = 255;
  ink[10 * width + 10] = 255;
  assert.deepEqual(measureBalloonLettering(ink, body, width, height, 2), {
    bounds: { left: 4, top: 4, right: 10, bottom: 10 },
    inkPixels: 2,
    unsafePixels: 1,
    padding: 2,
  });
});

test('version 2 rejects valid box geometry with off-center or undersized ink', () => {
  const layout = {
    ...manifest({ left: 30, top: 30, right: 170, bottom: 70 }),
    version: 2,
    displayWidth: 100,
    minFontSize: 14,
  };
  Object.assign(layout.blocks[0], {
    bodyCenter: { x: 105, y: 50 },
    fontSize: 24,
    contour: { inkPixels: 15, unsafePixels: 0, padding: 4 },
  });
  assert.deepEqual(validateManifest(layout), [
    'bubble-1: font is too small at the target display width',
    'bubble-1: rendered ink is not centered in the balloon body',
  ]);
});
