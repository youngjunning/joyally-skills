import assert from 'node:assert/strict';
import { readFileSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import test from 'node:test';
import { c4ContainerDiagnostics, validateArchitectureView } from '../runtime/diagram/renderers/shared/architecture-views.mjs';

const examplePath = fileURLToPath(new URL('../runtime/diagram/examples/appointment-portal.c4-container.architecture.json', import.meta.url));
const cliPath = fileURLToPath(new URL('../scripts/joyally-diagram.mjs', import.meta.url));
const example = JSON.parse(readFileSync(examplePath, 'utf8'));
const clone = () => structuredClone(example);

test('C4 container view accepts one system boundary with application and data-store containers', () => {
  assert.deepEqual(c4ContainerDiagnostics(clone()), []);
  assert.doesNotThrow(() => validateArchitectureView('architecture', clone()));
});

test('C4 container view rejects incomplete scope, technology and relationship semantics', () => {
  const diagram = clone();
  diagram.meta.system_id = 'wrong';
  diagram.meta.engineering_profile = 'deployment-ownership';
  diagram.meta.legend = { mode: 'hidden' };
  diagram.boundaries[0].wraps = ['web', 'customer'];
  diagram.components[1].technology = '';
  diagram.components[2].c4_role = 'application';
  diagram.components[2].size = [210, 75];
  diagram.components[0].sublabel = '';
  diagram.connections[0].label = '';
  diagram.connections[1].technology = '';
  const codes = new Set(c4ContainerDiagnostics(diagram).map((entry) => entry.code));
  for (const code of [
    'architecture/c4-container-scope',
    'architecture/c4-container-deployment-profile',
    'architecture/c4-container-legend',
    'architecture/c4-container-membership',
    'architecture/c4-container-technology',
    'architecture/c4-container-role',
    'architecture/c4-container-card-height',
    'architecture/c4-container-description',
    'architecture/c4-container-relationship-label',
    'architecture/c4-container-relationship-technology',
  ]) assert.ok(codes.has(code), `missing ${code}`);
});

test('C4 container view keeps outside elements adjacent to containers and requires opt-in', () => {
  const outside = clone();
  outside.connections.shift();
  assert.ok(c4ContainerDiagnostics(outside).some((entry) => entry.code === 'architecture/c4-container-direct-relationship'));

  const unsupported = clone();
  delete unsupported.meta.architecture_view;
  assert.throws(() => validateArchitectureView('architecture', unsupported), /C4 fields require/);

  const mixed = clone();
  mixed.components[0].c4_kind = 'container';
  mixed.components[0].c4_role = 'application';
  mixed.components[0].technology = 'React';
  assert.ok(c4ContainerDiagnostics(mixed).some((entry) => entry.code === 'architecture/c4-container-membership'));
});

test('public CLI renders type, technology, protocol and legend; invalid input fails', () => {
  const directory = mkdtempSync(join(tmpdir(), 'joyally-c4-container-'));
  try {
    const htmlPath = join(directory, 'container.html');
    const rendered = spawnSync(process.execPath, [cliPath, 'render', 'architecture', examplePath, htmlPath], { encoding: 'utf8' });
    assert.equal(rendered.status, 0, rendered.stderr);
    const html = readFileSync(htmlPath, 'utf8');
    assert.match(html, /Appointment Portal \[Software system\]/);
    assert.match(html, /data-c4-kind="container"/);
    assert.match(html, /data-c4-kind-label=""[^>]*>Container · Application<\/text>/);
    assert.match(html, /data-c4-technology=""[^>]*>PostgreSQL<\/text>/);
    assert.match(html, /data-node-technology="PostgreSQL"/);
    assert.match(html, /aria-label="[^"]*PostgreSQL[^"]*"/);
    assert.match(html, /<title>Booking Database · [^<]*PostgreSQL<\/title>/);
    assert.match(html, /Stores bookings · SQL/);
    assert.match(html, /data-legend-semantic-kind="system-boundary"/);
    assert.doesNotMatch(html, /<text[^>]*data-detail="context"[^>]*data-c4-kind-label/);

    const invalid = clone();
    delete invalid.connections[1].technology;
    const invalidPath = join(directory, 'invalid.json');
    writeFileSync(invalidPath, JSON.stringify(invalid));
    const rejected = spawnSync(process.execPath, [cliPath, 'validate', 'architecture', invalidPath, '--json'], { encoding: 'utf8' });
    assert.notEqual(rejected.status, 0);
    assert.match(rejected.stdout + rejected.stderr, /c4-container-relationship-technology|Communication between containers/);

    const tooShort = clone();
    tooShort.meta.viewBox = [1220, 365];
    const tooShortPath = join(directory, 'too-short.json');
    writeFileSync(tooShortPath, JSON.stringify(tooShort));
    const overflow = spawnSync(process.execPath, [cliPath, 'render', 'architecture', tooShortPath, join(directory, 'too-short.html')], { encoding: 'utf8' });
    assert.notEqual(overflow.status, 0);
    assert.match(overflow.stdout + overflow.stderr, /legend\/vertical-overflow/);
  } finally {
    rmSync(directory, { recursive: true, force: true });
  }
});
