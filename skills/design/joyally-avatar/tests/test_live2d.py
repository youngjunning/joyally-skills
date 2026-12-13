import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts/check_live2d.py'
spec = importlib.util.spec_from_file_location('live2d', SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class Live2DTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.path = self.root / 'avatar.model3.json'
        # Synthetic file-header fixtures: intentionally NOT renderable Cubism assets.
        (self.root / 'avatar.moc3').write_bytes(b'MOC3fixture')
        (self.root / 'texture.png').write_bytes(b'\x89PNG\r\n\x1a\nfixture')
        self.data = {'Version': 3, 'FileReferences': {
            'Moc': 'avatar.moc3', 'Textures': ['texture.png']},
            'Groups': [{'Target': 'Parameter', 'Name': 'LipSync', 'Ids': ['CustomMouth']},
                       {'Target': 'Parameter', 'Name': 'EyeBlink', 'Ids': ['CustomEye']}]}

    def check(self, require_groups=False):
        self.path.write_text(json.dumps(self.data), encoding='utf-8')
        return module.audit(self.path, require_groups)

    def test_pass_does_not_certify_a_renderable_model(self):
        result = self.check(True)
        self.assertEqual(result['status'], 'pass')
        for gate in ('moc_consistency', 'runtime_loading', 'parameter_deformation', 'perceptual_sync'):
            self.assertEqual(result[gate], 'not_evaluated')
        self.assertEqual(result['groups']['LipSync'], ['CustomMouth'])

    def test_missing_and_empty_assets(self):
        (self.root / 'texture.png').unlink()
        self.assertEqual(self.check()['status'], 'fail')
        (self.root / 'texture.png').touch()
        self.assertEqual(self.check()['status'], 'fail')

    def test_png_renamed_as_moc_is_rejected(self):
        (self.root / 'avatar.moc3').write_bytes(b'\x89PNG\r\n\x1a\n')
        self.assertEqual(self.check()['status'], 'fail')

    def test_optional_motion_sound_is_checked(self):
        (self.root / 'talk.motion3.json').write_text('{}')
        self.data['FileReferences']['Motions'] = {'Talk': [
            {'File': 'talk.motion3.json', 'Sound': 'missing.wav'}]}
        self.assertEqual(self.check()['status'], 'fail')
        (self.root / 'missing.wav').write_bytes(b'fixture')
        self.assertEqual(self.check()['status'], 'pass')

    def test_expressions_and_optional_json_are_checked(self):
        self.data['FileReferences']['Expressions'] = [{'File': 'smile.exp3.json'}]
        (self.root / 'smile.exp3.json').write_text('{')
        self.assertEqual(self.check()['status'], 'fail')
        (self.root / 'smile.exp3.json').write_text('{}')
        self.data['FileReferences']['Physics'] = 'missing.physics3.json'
        self.assertEqual(self.check()['status'], 'fail')

    def test_custom_mapping_may_omit_groups(self):
        self.data.pop('Groups')
        self.assertEqual(self.check()['status'], 'pass')
        self.assertEqual(len(self.check()['warnings']), 2)
        self.assertEqual(self.check(True)['status'], 'fail')

    def test_references_must_form_local_bundle(self):
        for ref in ('../outside.moc3', '/tmp/outside.moc3', 'https://example.com/a.moc3', '\0'):
            self.data['FileReferences']['Moc'] = ref
            self.assertEqual(self.check()['status'], 'fail')

    def test_malformed_structures_fail_without_crashing(self):
        for field, value in [('Textures', None), ('Expressions', {}), ('Motions', []), ('Moc', {})]:
            old = self.data['FileReferences'].get(field)
            self.data['FileReferences'][field] = value
            self.assertEqual(self.check()['status'], 'fail')
            if old is None:
                self.data['FileReferences'].pop(field)
            else:
                self.data['FileReferences'][field] = old
        self.data['Groups'] = [{'Name': [], 'Ids': None}]
        self.assertEqual(self.check()['status'], 'fail')
        self.data = []
        self.assertEqual(self.check()['status'], 'fail')

    def test_cli_exit_codes_and_malformed_json(self):
        self.check()
        command = [sys.executable, str(SCRIPT), str(self.path), '--require-groups']
        result = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.path.write_text('{')
        result = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(result.stdout)['status'], 'fail')


if __name__ == '__main__':
    unittest.main()
