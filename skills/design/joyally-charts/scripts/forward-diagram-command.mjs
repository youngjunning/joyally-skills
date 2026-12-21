
import { spawnSync } from 'node:child_process';
import { existsSync, realpathSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

export function forwardDiagramCommand(legacyUrl, filename) {
  if (!process.argv[1] || realpathSync(process.argv[1]) !== fileURLToPath(legacyUrl)) return;

  const target = fileURLToPath(new URL(`../../joyally-diagrams/scripts/${filename}`, legacyUrl));
  if (!existsSync(target)) {
    console.error('Install joyally-diagrams beside joyally-charts to use the legacy diagram command.');
    process.exitCode = 2;
    return;
  }
  console.error(`[deprecated] Use joyally-diagrams/scripts/${filename}.`);
  const result = spawnSync(process.execPath, [target, ...process.argv.slice(2)], { stdio: 'inherit' });
  if (result.error) console.error(result.error.message);
  process.exitCode = result.status ?? 1;
}
