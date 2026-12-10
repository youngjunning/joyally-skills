import assert from 'node:assert/strict';
import test from 'node:test';

import { validateManifest } from '../scripts/validate_comic_lettering.mjs';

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
