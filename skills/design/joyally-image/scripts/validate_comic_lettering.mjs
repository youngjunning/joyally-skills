#!/usr/bin/env node

import fs from 'node:fs/promises';
import { pathToFileURL } from 'node:url';

const numericKeys = ['left', 'top', 'right', 'bottom'];

function validBox(value) {
  return value && numericKeys.every((key) => Number.isFinite(value[key])) && value.left <= value.right && value.top <= value.bottom;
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

if (pathToFileURL(process.argv[1]).href === import.meta.url) await main();
