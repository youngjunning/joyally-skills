#!/usr/bin/env node
import { spawnSync } from 'node:child_process';
import { existsSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const chartsEntry = resolve(dirname(fileURLToPath(import.meta.url)), '../../joyally-charts/scripts/joyally-diagram.mjs');
if (!existsSync(chartsEntry)) {
  console.error('Diagram commands moved to joyally-charts. Install joyally-charts and use its scripts/joyally-diagram.mjs.');
  process.exit(2);
}
console.error('[deprecated] Use joyally-charts/scripts/joyally-diagram.mjs.');
const result = spawnSync(process.execPath, [chartsEntry, ...process.argv.slice(2)], { cwd: process.cwd(), env: process.env, stdio: 'inherit' });
if (result.error) console.error(result.error.message);
process.exit(result.status ?? 1);
