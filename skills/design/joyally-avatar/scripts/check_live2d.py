#!/usr/bin/env python3
"""Check a local Cubism model3 bundle, without loading or certifying its model."""

import argparse
import json
from pathlib import Path


def audit(model_path, require_groups=False):
    path = Path(model_path).resolve()
    errors, warnings, checked = [], [], []
    groups = {}
    root = path.parent

    def report():
        return {
            'status': 'fail' if errors else 'pass',
            'scope': 'bundle_files_and_declared_groups_only',
            'model': str(path), 'files': checked, 'groups': groups,
            'errors': errors, 'warnings': warnings,
            'moc_consistency': 'not_evaluated',
            'runtime_loading': 'not_evaluated',
            'parameter_deformation': 'not_evaluated',
            'perceptual_sync': 'not_evaluated',
        }

    def file_ref(value, label, signature=None):
        if not isinstance(value, str) or not value.strip():
            errors.append(f'{label}: expected nonempty local relative path')
            return
        try:
            candidate = (root / value).resolve()
        except (OSError, ValueError, RuntimeError) as exc:
            errors.append(f'{label}: invalid path: {exc}')
            return
        if Path(value).is_absolute() or not candidate.is_relative_to(root) or '://' in value:
            errors.append(f'{label}: reference must stay inside the local model bundle')
            return
        try:
            if not candidate.is_file() or candidate.stat().st_size == 0:
                errors.append(f'{label}: missing or empty file: {value}')
                return
            if signature:
                with candidate.open('rb') as stream:
                    if stream.read(len(signature)) != signature:
                        errors.append(f'{label}: unexpected file signature: {value}')
                        return
            if candidate.suffix.lower() == '.json':
                data = json.loads(candidate.read_text(encoding='utf-8-sig'))
                if not isinstance(data, dict):
                    errors.append(f'{label}: JSON root must be an object: {value}')
                    return
            checked.append(value)
        except (OSError, ValueError) as exc:
            errors.append(f'{label}: cannot read {value}: {exc}')

    if not path.name.endswith('.model3.json'):
        errors.append('Expected a .model3.json entry point')
    try:
        data = json.loads(path.read_text(encoding='utf-8-sig'))
    except (OSError, ValueError) as exc:
        errors.append(f'Cannot read model JSON: {exc}')
        return report()
    if not isinstance(data, dict):
        errors.append('Model JSON root must be an object')
        return report()
    if type(data.get('Version')) is not int or data['Version'] != 3:
        errors.append('Expected model JSON Version 3')
    refs = data.get('FileReferences')
    if not isinstance(refs, dict):
        errors.append('FileReferences must be an object')
        return report()
    file_ref(refs.get('Moc'), 'Moc', b'MOC3')
    textures = refs.get('Textures')
    if not isinstance(textures, list) or not textures:
        errors.append('Textures must be a nonempty list')
    else:
        for i, texture in enumerate(textures):
            file_ref(texture, f'Textures[{i}]', b'\x89PNG\r\n\x1a\n')
    for name in ('Physics', 'Pose', 'UserData', 'DisplayInfo'):
        if name in refs:
            file_ref(refs[name], name)
    expressions = refs.get('Expressions', [])
    if not isinstance(expressions, list):
        errors.append('Expressions must be a list')
    else:
        for i, entry in enumerate(expressions):
            file_ref(entry.get('File') if isinstance(entry, dict) else None,
                     f'Expressions[{i}].File')
    motions = refs.get('Motions', {})
    if not isinstance(motions, dict):
        errors.append('Motions must be an object')
    else:
        for name, entries in motions.items():
            if not isinstance(entries, list):
                errors.append(f'Motions.{name}: expected a list')
                continue
            for i, entry in enumerate(entries):
                label = f'Motions.{name}[{i}]'
                file_ref(entry.get('File') if isinstance(entry, dict) else None, label + '.File')
                if isinstance(entry, dict) and 'Sound' in entry:
                    file_ref(entry['Sound'], label + '.Sound')
    known = {'Moc', 'Textures', 'Physics', 'Pose', 'UserData', 'DisplayInfo', 'Expressions', 'Motions'}
    for name in refs.keys() - known:
        warnings.append(f'Unrecognized FileReferences.{name}: inspect with the target runtime')
    declared = data.get('Groups', [])
    if not isinstance(declared, list):
        errors.append('Groups must be a list')
    else:
        for i, entry in enumerate(declared):
            if not isinstance(entry, dict):
                errors.append(f'Groups[{i}]: expected an object')
                continue
            name, ids = entry.get('Name'), entry.get('Ids')
            if not isinstance(name, str) or not isinstance(ids, list) or not all(
                    isinstance(item, str) and item.strip() for item in ids):
                errors.append(f'Groups[{i}]: expected Name and a list of parameter IDs')
                continue
            if entry.get('Target') == 'Parameter':
                if name in groups:
                    errors.append(f'Duplicate parameter group: {name}')
                groups[name] = ids
    for name in ('LipSync', 'EyeBlink'):
        if not groups.get(name):
            message = f'{name}: no declared parameter IDs; verify custom mapping or export group settings'
            (errors if require_groups else warnings).append(message)
    return report()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('model', type=Path)
    parser.add_argument('--require-groups', action='store_true',
                        help='Require nonempty LipSync and EyeBlink parameter group declarations')
    args = parser.parse_args()
    result = audit(args.model, args.require_groups)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 1 if result['status'] == 'fail' else 0


if __name__ == '__main__':
    raise SystemExit(main())
