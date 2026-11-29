#!/usr/bin/env python3
"""Read-only glTF/GLB/VRM structural preflight; not a geometry validator."""
import argparse
import json
import math
from pathlib import Path
import struct


def load_document(path):
    data = Path(path).read_bytes()
    if data[:4] != b'glTF':
        document = json.loads(data)
    else:
        if len(data) < 20:
            raise ValueError('Truncated GLB header')
        _, version, length = struct.unpack_from('<4sII', data)
        if version != 2 or length != len(data):
            raise ValueError('Unsupported GLB version or incorrect file length')
        offset, chunks = 12, []
        while offset < length:
            if offset + 8 > length:
                raise ValueError('Truncated GLB chunk header')
            size, kind = struct.unpack_from('<II', data, offset)
            offset += 8
            if size % 4 or offset + size > length:
                raise ValueError('Invalid GLB chunk length')
            chunks.append((kind, data[offset:offset + size]))
            offset += size
        if not chunks or chunks[0][0] != 0x4E4F534A:
            raise ValueError('GLB must start with a JSON chunk')
        if sum(kind == 0x4E4F534A for kind, _ in chunks) != 1:
            raise ValueError('GLB must have exactly one JSON chunk')
        document = json.loads(chunks[0][1])
    if not isinstance(document, dict) or document.get('asset', {}).get('version') != '2.0':
        raise ValueError('Expected a glTF 2.0 document')
    return document


def index_ok(index, items):
    return type(index) is int and 0 <= index < len(items)


def audit(document, require_speaking=False):
    errors, warnings = [], []
    meshes = document.get('meshes', [])
    nodes = document.get('nodes', [])
    skins = document.get('skins', [])
    accessors = document.get('accessors', [])

    def accessor_ok(index, kind, count=None):
        if not index_ok(index, accessors):
            return False
        a = accessors[index]
        return (a.get('type') == kind and type(a.get('count')) is int
                and a['count'] > 0 and (count is None or a['count'] == count))

    primitive_count = 0
    for mi, mesh in enumerate(meshes):
        for pi, primitive in enumerate(mesh.get('primitives', [])):
            primitive_count += 1
            pos = primitive.get('attributes', {}).get('POSITION')
            if not accessor_ok(pos, 'VEC3'):
                errors.append(f'mesh {mi} primitive {pi}: missing/invalid POSITION accessor')
    if not primitive_count:
        errors.append('No mesh primitives')

    valid_skinned_nodes = []
    for ni, node in enumerate(nodes):
        if 'mesh' in node and not index_ok(node['mesh'], meshes):
            errors.append(f'node {ni}: invalid mesh reference')
        if 'skin' not in node:
            continue
        si, mi = node['skin'], node.get('mesh')
        if not index_ok(si, skins) or not index_ok(mi, meshes):
            errors.append(f'node {ni}: invalid skin/mesh reference')
            continue
        joints = skins[si].get('joints', [])
        valid = bool(joints) and all(index_ok(j, nodes) for j in joints)
        primitives = meshes[mi].get('primitives', [])
        valid = valid and bool(primitives)
        for p in primitives:
            attrs = p.get('attributes', {})
            pos = attrs.get('POSITION')
            count = accessors[pos]['count'] if accessor_ok(pos, 'VEC3') else None
            valid = (valid and count is not None
                     and accessor_ok(attrs.get('JOINTS_0'), 'VEC4', count)
                     and accessor_ok(attrs.get('WEIGHTS_0'), 'VEC4', count))
        if valid:
            valid_skinned_nodes.append(ni)
        else:
            errors.append(f'node {ni}: skin needs valid joints and matched position/joint/weight counts')

    extensions = document.get('extensions', {})
    vrm1 = extensions.get('VRMC_vrm')
    vrm0 = extensions.get('VRM')
    expressions = {}

    def bind_ok(mesh_index, target_index, weight):
        if (not index_ok(mesh_index, meshes) or type(target_index) is not int
                or not isinstance(weight, (int, float)) or isinstance(weight, bool)
                or not math.isfinite(weight) or weight <= 0):
            return False
        primitives = meshes[mesh_index].get('primitives', [])
        if not primitives:
            return False
        for p in primitives:
            targets = p.get('targets', [])
            pos = p.get('attributes', {}).get('POSITION')
            if not index_ok(target_index, targets) or not accessor_ok(pos, 'VEC3'):
                return False
            delta = targets[target_index].get('POSITION')
            if not accessor_ok(delta, 'VEC3', accessors[pos]['count']):
                return False
        return True

    def check_expression(name, binds, legacy=False):
        usable = 0
        for bind in binds:
            if legacy:
                mi = bind.get('mesh')
            else:
                ni = bind.get('node')
                mi = nodes[ni].get('mesh') if index_ok(ni, nodes) else None
            if bind_ok(mi, bind.get('index'), bind.get('weight', 0)):
                usable += 1
            else:
                errors.append(f'expression {name}: invalid/zero-weight morph binding')
        expressions[name] = usable

    if isinstance(vrm1, dict):
        for name, expression in vrm1.get('expressions', {}).get('preset', {}).items():
            check_expression(name, expression.get('morphTargetBinds', []))
        human = vrm1.get('humanoid', {}).get('humanBones', {})
        bones = {name: value.get('node') for name, value in human.items()}
        version = '1'
    elif isinstance(vrm0, dict):
        aliases = {'a': 'aa', 'i': 'ih', 'u': 'ou', 'e': 'ee', 'o': 'oh',
                   'blink_l': 'blinkLeft', 'blink_r': 'blinkRight', 'joy': 'happy'}
        for group in vrm0.get('blendShapeMaster', {}).get('blendShapeGroups', []):
            name = group.get('presetName', 'unknown')
            if name != 'unknown':
                check_expression(aliases.get(name, name), group.get('binds', []), True)
        bones = {b.get('bone'): b.get('node') for b in vrm0.get('humanoid', {}).get('humanBones', [])}
        version = '0'
    else:
        bones, version = {}, None

    for name, ni in bones.items():
        if not index_ok(ni, nodes):
            errors.append(f'humanoid bone {name}: invalid node')
    if require_speaking:
        if not version:
            errors.append('Speaking gate requires VRM 0/1; inspect non-VRM facial mapping separately')
        if not valid_skinned_nodes:
            errors.append('Speaking gate: no structurally valid skinned mesh node')
        for name in ('aa', 'ih', 'ou', 'ee', 'oh'):
            if not expressions.get(name):
                errors.append(f'Speaking gate: missing bound vowel {name}')
        if not (expressions.get('blink') or
                (expressions.get('blinkLeft') and expressions.get('blinkRight'))):
            errors.append('Speaking gate: missing bound blink or left/right pair')
        for name in ('hips', 'head'):
            if not index_ok(bones.get(name), nodes):
                errors.append(f'Speaking gate: missing humanoid {name}')

    resources = sum('uri' in r for kind in ('buffers', 'images') for r in document.get(kind, []))
    if resources:
        warnings.append(f'{resources} URI resources declared; not fetched or decoded')
    warnings.append('Accessor contents, full glTF conformance, appearance, deformation, performance and rights are not validated')
    return {'scope': 'declared_structure_only', 'status': 'fail' if errors else 'pass',
            'vrm_version': version, 'meshes': len(meshes), 'primitives': primitive_count,
            'skinned_nodes': valid_skinned_nodes, 'humanoid_bones': len(bones),
            'expression_bind_counts': expressions, 'errors': errors, 'warnings': warnings}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('model', type=Path)
    parser.add_argument('--require-speaking', action='store_true')
    args = parser.parse_args()
    try:
        result = audit(load_document(args.model), args.require_speaking)
    except (OSError, ValueError, TypeError, KeyError, AttributeError, IndexError, struct.error) as exc:
        print(json.dumps({'status': 'unreadable', 'error': str(exc)}, ensure_ascii=False))
        return 2
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 1 if result['errors'] else 0


if __name__ == '__main__':
    raise SystemExit(main())
