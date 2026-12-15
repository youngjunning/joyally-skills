#!/usr/bin/env node

import fs from 'node:fs/promises';
import { pathToFileURL } from 'node:url';

const numericKeys = ['left', 'top', 'right', 'bottom'];

function validBox(value) {
  return value && numericKeys.every((key) => Number.isFinite(value[key])) && value.left <= value.right && value.top <= value.bottom;
}

// Both masks cover the same pixel rectangle. The body mask excludes outlines,
// tails, and any part of the drawing that cannot hold lettering.
export function measureBalloonLettering(glyphMask, bodyMask, width, height, padding) {
  if (![width, height, padding].every(Number.isInteger) || width < 1 || height < 1 ||
      padding < 1 || glyphMask.length !== width * height || bodyMask.length !== glyphMask.length) {
    throw new TypeError('Invalid lettering mask dimensions or padding');
  }
  const stride = width + 1;
  const outside = new Uint32Array(stride * (height + 1));
  for (let y = 0; y < height; y += 1) {
    let row = 0;
    for (let x = 0; x < width; x += 1) {
      row += bodyMask[y * width + x] ? 0 : 1;
      outside[(y + 1) * stride + x + 1] = outside[y * stride + x + 1] + row;
    }
  }
  const bounds = { left: width, top: height, right: -1, bottom: -1 };
  let inkPixels = 0;
  let unsafePixels = 0;
  for (let y = 0; y < height; y += 1) {
    for (let x = 0; x < width; x += 1) {
      if (!glyphMask[y * width + x]) continue;
      inkPixels += 1;
      bounds.left = Math.min(bounds.left, x);
      bounds.top = Math.min(bounds.top, y);
      bounds.right = Math.max(bounds.right, x);
      bounds.bottom = Math.max(bounds.bottom, y);
      const left = x - padding;
      const right = x + padding + 1;
      const top = y - padding;
      const bottom = y + padding + 1;
      if (left < 0 || top < 0 || right > width || bottom > height ||
          outside[bottom * stride + right] - outside[top * stride + right] -
          outside[bottom * stride + left] + outside[top * stride + left] > 0) {
        unsafePixels += 1;
      }
    }
  }
  return { bounds, inkPixels, unsafePixels, padding };
}

export function validateManifest(manifest) {
  const findings = [];
  const canvas = manifest?.canvas;
  if (!canvas || !Number.isFinite(canvas.width) || !Number.isFinite(canvas.height) || canvas.width <= 0 || canvas.height <= 0) {
    return ['canvas must have positive numeric width and height'];
  }
  if (!Array.isArray(manifest.blocks) || manifest.blocks.length === 0) {
    return ['blocks must be a non-empty array'];
  }

  for (const [index, block] of manifest.blocks.entries()) {
    const id = block?.id || `blocks[${index}]`;
    if (!validBox(block?.safeBox)) {
      findings.push(`${id}: safeBox is missing or invalid`);
      continue;
    }
    if (!validBox(block?.glyphBounds)) {
      findings.push(`${id}: glyphBounds is missing or invalid`);
      continue;
    }

    const safe = block.safeBox;
    const glyph = block.glyphBounds;
    if (safe.left < 0 || safe.top < 0 || safe.right >= canvas.width || safe.bottom >= canvas.height) {
      findings.push(`${id}: safeBox exceeds the canvas`);
    }
    if (glyph.left < safe.left || glyph.top < safe.top || glyph.right > safe.right || glyph.bottom > safe.bottom) {
      findings.push(`${id}: rendered glyphs exceed the safeBox`);
    }
    if (manifest.version === 2) {
      const { contour, fontSize, bodyCenter } = block;
      const { displayWidth, minFontSize } = manifest;
      if (!contour || !Number.isInteger(contour.inkPixels) || contour.inkPixels < 1 ||
          !Number.isInteger(contour.padding) || contour.padding < 1 || contour.unsafePixels !== 0) {
        findings.push(`${id}: rendered glyphs lack the required clearance from the balloon contour`);
      }
      if (![fontSize, displayWidth, minFontSize].every(value => Number.isFinite(value) && value > 0) ||
          fontSize * displayWidth / canvas.width < minFontSize) {
        findings.push(`${id}: font is too small at the target display width`);
      }
      const centerTolerance = 2;
      if (![bodyCenter?.x, bodyCenter?.y].every(Number.isFinite) ||
          Math.abs((glyph.left + glyph.right) / 2 - bodyCenter.x) > centerTolerance ||
          Math.abs((glyph.top + glyph.bottom) / 2 - bodyCenter.y) > centerTolerance) {
        findings.push(`${id}: rendered ink is not centered in the balloon body`);
      }
    }
  }
  return findings;
}

async function main() {
  const file = process.argv[2];
  if (!file) {
    console.error('Usage: node validate_comic_lettering.mjs <lettering-layout.json>');
    process.exitCode = 2;
    return;
  }
  const manifest = JSON.parse(await fs.readFile(file, 'utf8'));
  const findings = validateManifest(manifest);
  if (findings.length) {
    console.error(findings.join('\n'));
    process.exitCode = 1;
    return;
  }
  console.log(`Comic lettering validated: ${manifest.blocks.length} block(s), zero overflow findings.`);
}

if (process.argv[1] && pathToFileURL(process.argv[1]).href === import.meta.url) await main();
