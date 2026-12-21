import assert from 'node:assert/strict';
import { readFileSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import test from 'node:test';
import { c4SystemContextDiagnostics, validateArchitectureView } from '../runtime/diagram/renderers/shared/architecture-views.mjs';

const examplePath = fileURLToPath(new URL('../runtime/diagram/examples/appointment-portal.c4-context.architecture.json', import.meta.url));
const cliPath = fileURLToPath(new URL('../scripts/joyally-diagram.mjs', import.meta.url));
const example = JSON.parse(readFileSync(examplePath, 'utf8'));
const clone = () => structuredClone(example);

test('C4 system context accepts one scoped system and directly related actors', () => {
  assert.deepEqual(c4SystemContextDiagnostics(clone()), []);
  assert.doesNotThrow(() => validateArchitectureView('architecture', clone()));
});

test('C4 system context rejects a misplaced scope, unlabeled relationship and detached actor', () => {
  const diagram = clone();
  diagram.meta.system_id = 'customer';
  diagram.components[1].sublabel = '';
  diagram.connections[0].label = '';
  diagram.connections.pop();
  const codes = new Set(c4SystemContextDiagnostics(diagram).map((entry) => entry.code));
  for (const code of [
    'architecture/c4-system-scope',
    'architecture/c4-element-description',
    'architecture/c4-relationship-label',
    'architecture/c4-direct-relationship',
  ]) assert.ok(codes.has(code), `missing ${code}`);
});

test('C4-specific fields require the opt-in view and cannot share deployment semantics', () => {
  const withoutView = clone();
  delete withoutView.meta.architecture_view;
  assert.throws(() => validateArchitectureView('architecture', withoutView), /C4 fields require/);
  const mixed = clone();
  mixed.meta.engineering_profile = 'deployment-ownership';
  mixed.boundaries = [{ kind: 'region', label: 'Region', wraps: ['portal'] }];
  const codes = c4SystemContextDiagnostics(mixed).map((entry) => entry.code);
  assert.ok(codes.includes('architecture/c4-context-deployment-profile'));
  assert.ok(codes.includes('architecture/c4-context-boundaries'));
});

test('C4 context requires a visible legend', () => {
  const hidden = clone();
  hidden.meta.legend = { mode: 'hidden' };
  assert.ok(c4SystemContextDiagnostics(hidden).some((entry) => entry.code === 'architecture/c4-legend-required'));
  assert.throws(() => validateArchitectureView('architecture', hidden), /must show a legend/);
});

test('public CLI validates the example and rejects an invalid relationship', () => {
  const accepted = spawnSync(process.execPath, [cliPath, 'validate', 'architecture', examplePath, '--json'], { encoding: 'utf8' });
  assert.equal(accepted.status, 0, accepted.stderr);
  assert.equal(JSON.parse(accepted.stdout).ok, true);

  const directory = mkdtempSync(join(tmpdir(), 'joyally-c4-context-'));
  try {
    const renderedPath = join(directory, 'context.html');
    const rendered = spawnSync(process.execPath, [cliPath, 'render', 'architecture', examplePath, renderedPath], { encoding: 'utf8' });
    assert.equal(rendered.status, 0, rendered.stderr);
    const html = readFileSync(renderedPath, 'utf8');
    assert.match(html, /data-c4-kind="person"/);
    assert.match(html, /System in scope/);
    assert.match(html, /Neighbouring system/);
    assert.match(html, /data-legend=""/);
    assert.match(html, /data-c4-legend-symbol="person"/);
    assert.match(html, /<text data-c4-kind-label=""[^>]*>Software system<\/text>/);
    assert.doesNotMatch(html, /<text[^>]*data-detail="context"[^>]*data-c4-kind-label/);

    const invalid = clone();
    invalid.connections[0].label = '';
    const invalidPath = join(directory, 'invalid.json');
    writeFileSync(invalidPath, JSON.stringify(invalid));
    const rejected = spawnSync(process.execPath, [cliPath, 'validate', 'architecture', invalidPath, '--json'], { encoding: 'utf8' });
    assert.notEqual(rejected.status, 0);
    assert.match(rejected.stdout + rejected.stderr, /c4-relationship-label|needs a directional label/);

    const tooShort = clone();
    tooShort.meta.viewBox = [940, 360];
    const tooShortPath = join(directory, 'too-short.json');
    writeFileSync(tooShortPath, JSON.stringify(tooShort));
    const overflow = spawnSync(process.execPath, [cliPath, 'render', 'architecture', tooShortPath, join(directory, 'too-short.html')], { encoding: 'utf8' });
    assert.notEqual(overflow.status, 0);
    assert.match(overflow.stdout + overflow.stderr, /legend\/vertical-overflow/);
  } finally {
    rmSync(directory, { recursive: true, force: true });
  }
});
