import copy
import json
from pathlib import Path
import struct
import tempfile
import unittest

from audit_character import audit, load_document


def fixture():
    # Structural fixture only: intentionally no vertex payload.
    return {'asset': {'version': '2.0'},
            'accessors': [{'type': 'VEC3', 'count': 3}, {'type': 'VEC4', 'count': 3},
                          {'type': 'VEC4', 'count': 3}, {'type': 'VEC3', 'count': 3}],
            'meshes': [{'primitives': [{'attributes': {'POSITION': 0, 'JOINTS_0': 1, 'WEIGHTS_0': 2},
                                        'targets': [{'POSITION': 3}]}]}],
            'nodes': [{'mesh': 0, 'skin': 0}, {}, {}], 'skins': [{'joints': [1, 2]}],
            'extensions': {'VRMC_vrm': {
                'humanoid': {'humanBones': {'hips': {'node': 1}, 'head': {'node': 2}}},
                'expressions': {'preset': {name: {'morphTargetBinds': [{'node': 0, 'index': 0, 'weight': 1}]}
                                           for name in ['aa', 'ih', 'ou', 'ee', 'oh', 'blink']}}}}}


class AuditTests(unittest.TestCase):
    def test_vrm1_and_scope(self):
        report = audit(fixture(), True)
        self.assertEqual(report['errors'], [])
        self.assertEqual(report['scope'], 'declared_structure_only')

    def test_names_without_binds_fail(self):
        doc = fixture()
        doc['extensions']['VRMC_vrm']['expressions']['preset']['aa']['morphTargetBinds'] = []
        self.assertTrue(any('vowel aa' in e for e in audit(doc, True)['errors']))

    def test_bad_morph_references_and_weights(self):
        for field, value in [('node', 99), ('index', -1), ('index', True), ('weight', 0), ('weight', float('nan'))]:
            with self.subTest(field=field, value=value):
                doc = fixture()
                doc['extensions']['VRMC_vrm']['expressions']['preset']['aa']['morphTargetBinds'][0][field] = value
                self.assertTrue(audit(doc, True)['errors'])

    def test_missing_position_delta(self):
        doc = fixture()
        doc['meshes'][0]['primitives'][0]['targets'][0] = {'NORMAL': 3}
        self.assertTrue(audit(doc, True)['errors'])

    def test_broken_skin(self):
        for field in ('joints', 'weights'):
            doc = fixture()
            if field == 'joints':
                doc['skins'][0]['joints'] = [99]
            else:
                doc['accessors'][2]['count'] = 2
            self.assertTrue(audit(doc, True)['errors'])

    def test_all_primitives_have_target(self):
        doc = fixture()
        second = copy.deepcopy(doc['meshes'][0]['primitives'][0])
        second['targets'] = []
        doc['meshes'][0]['primitives'].append(second)
        self.assertTrue(audit(doc, True)['errors'])

    def test_vrm0_aliases(self):
        doc = fixture()
        doc['extensions'] = {'VRM': {
            'humanoid': {'humanBones': [{'bone': 'hips', 'node': 1}, {'bone': 'head', 'node': 2}]},
            'blendShapeMaster': {'blendShapeGroups': [
                {'presetName': name, 'binds': [{'mesh': 0, 'index': 0, 'weight': 100}]}
                for name in ['a', 'i', 'u', 'e', 'o', 'blink_l', 'blink_r']]}}}
        self.assertEqual(audit(doc, True)['errors'], [])

    def test_static_model_cannot_pass_speaking_gate(self):
        doc = fixture()
        doc.pop('extensions')
        doc['nodes'][0].pop('skin')
        self.assertEqual(audit(doc)['errors'], [])
        self.assertTrue(audit(doc, True)['errors'])

    def test_glb_container_and_truncation(self):
        payload = json.dumps(fixture()).encode()
        payload += b' ' * (-len(payload) % 4)
        data = struct.pack('<4sII', b'glTF', 2, 20 + len(payload))
        data += struct.pack('<II', len(payload), 0x4E4F534A) + payload
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'model.vrm'
            path.write_bytes(data)
            self.assertEqual(load_document(path), fixture())
            path.write_bytes(data[:-1])
            with self.assertRaises(ValueError):
                load_document(path)

    def test_json_and_no_network(self):
        doc = fixture()
        doc['buffers'] = [{'uri': 'https://invalid.example/test.bin', 'byteLength': 36}]
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'model.gltf'
            path.write_text(json.dumps(doc))
            report = audit(load_document(path), True)
        self.assertEqual(report['errors'], [])
        self.assertIn('not fetched', report['warnings'][0])


if __name__ == '__main__':
    unittest.main()
