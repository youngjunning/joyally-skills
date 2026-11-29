#!/usr/bin/env python3
"""Joyally Image's bundled Blender tools: integrity, discovery and in-Blender loading."""
import argparse
import ast
import hashlib
import importlib
import json
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1] / 'runtime' / 'blender'
DOMAINS = {
    'expert': ('bx_audit', 'bx_review', 'bx_gui'),
    'sculpting': ('bx_sculpt',),
    'retopology': ('bx_retopo',),
    'uv-baking': ('bx_uvbake',),
    'texturing-shading': ('bx_materials',),
    'hair': ('bx_hair',),
    'rigging': ('bx_rig',),
}


def check_bundle(root=ROOT):
    """Check shipped bytes, syntax and bx_* dependency closure, without importing bpy."""
    root = Path(root).resolve()
    manifest = json.loads((root / 'UPSTREAM.json').read_text())
    errors, modules, dependencies = [], set(), set()
    for entry in manifest['files']:
        path = (root / entry['path']).resolve()
        if not path.is_relative_to(root) or not path.is_file():
            errors.append('Missing or out-of-bundle file: ' + entry['path'])
            continue
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != entry['sha256']:
            errors.append('Hash mismatch: ' + entry['path'])
        if path.suffix != '.py':
            continue
        modules.add(path.stem)
        try:
            tree = ast.parse(data, filename=entry['path'])
        except SyntaxError as exc:
            errors.append(str(exc))
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                dependencies.update(a.name for a in node.names if a.name.startswith('bx_'))
            elif isinstance(node, ast.ImportFrom) and (node.module or '').startswith('bx_'):
                dependencies.add(node.module)
    expected = {module for values in DOMAINS.values() for module in values}
    for missing in sorted((expected | dependencies) - modules):
        errors.append('Missing internal tool: ' + missing)
    license_path = root / 'LICENSE'
    if not license_path.is_file() or hashlib.sha256(license_path.read_bytes()).hexdigest() != manifest['license_sha256']:
        errors.append('Missing or changed upstream license')
    return {'scope': 'bundle_integrity_only', 'status': 'fail' if errors else 'pass', 'files': len(manifest['files']),
            'tool_modules': sorted(modules), 'commit': manifest['commit'], 'errors': errors}


def load(domain):
    """Call inside Blender; returns the requested module(s) without installing anything."""
    if domain not in DOMAINS:
        raise ValueError('Unknown domain: ' + domain)
    importlib.import_module('bpy')
    report = check_bundle()
    if report['errors']:
        raise RuntimeError('; '.join(report['errors']))
    for name in {n for names in DOMAINS.values() for n in names}:
        existing = sys.modules.get(name)
        if existing is not None and not Path(getattr(existing, '__file__', '')).resolve().is_relative_to(ROOT.resolve()):
            raise RuntimeError('Conflicting external module already loaded: ' + name)
    for name in DOMAINS:
        folder = str(ROOT / ('scenario-blender-' + name) / 'scripts')
        if folder not in sys.path:
            sys.path.insert(0, folder)
    result = tuple(importlib.import_module(name) for name in DOMAINS[domain])
    return result[0] if len(result) == 1 else result


def doctor():
    binary = shutil.which('blender')
    mac = Path('/Applications/Blender.app/Contents/MacOS/Blender')
    if not binary and mac.is_file():
        binary = str(mac)
    report = check_bundle()
    report['blender_binary'] = binary
    report['runtime'] = 'found_not_executed' if binary else 'missing'
    report['execution_verified'] = False
    return report


def probe():
    """Import the tools in an actual Blender process; no scene operations or network."""
    bpy = importlib.import_module('bpy')
    imported = []
    for domain, names in DOMAINS.items():
        load(domain)
        imported.extend(names)
    return {'status': 'pass', 'blender_version': bpy.app.version_string,
            'modules_imported': imported, 'scope': 'imports_only_not_modeling_or_rendering'}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--check-bundle', action='store_true')
    mode.add_argument('--probe', action='store_true')
    args = parser.parse_args(argv)
    try:
        report = probe() if args.probe else check_bundle() if args.check_bundle else doctor()
    except (OSError, ValueError, ImportError, RuntimeError, KeyError) as exc:
        print(json.dumps({'status': 'unavailable', 'error': str(exc)}))
        return 2
    print(json.dumps(report, indent=2))
    return 1 if report.get('errors') else 0


if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    raise SystemExit(main(args))
