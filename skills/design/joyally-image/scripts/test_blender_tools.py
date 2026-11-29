import importlib.util
from pathlib import Path
import shutil
import tempfile
import unittest

import blender_tools


class BlenderBundleTests(unittest.TestCase):
    def test_integrity_and_dependency_closure(self):
        report = blender_tools.check_bundle()
        self.assertEqual(report['errors'], [])
        self.assertEqual(len(report['tool_modules']), 9)

    def test_standalone_installation(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / 'joyally-image'
            shutil.copytree(blender_tools.ROOT, root / 'runtime' / 'blender')
            (root / 'scripts').mkdir()
            path = root / 'scripts' / 'blender_tools.py'
            shutil.copyfile(blender_tools.__file__, path)
            spec = importlib.util.spec_from_file_location('isolated_blender_tools', path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            self.assertEqual(module.check_bundle()['errors'], [])
            self.assertTrue(module.ROOT.is_relative_to(root.resolve()))

    def test_missing_internal_module_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / 'bundle'
            shutil.copytree(blender_tools.ROOT, root)
            (root / 'scenario-blender-expert/scripts/bx_review.py').unlink()
            errors = blender_tools.check_bundle(root)['errors']
            self.assertTrue(any('Missing internal tool: bx_review' in e for e in errors))

    def test_modified_tool_is_detected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / 'bundle'
            shutil.copytree(blender_tools.ROOT, root)
            with (root / 'scenario-blender-expert/scripts/bx_review.py').open('a') as f:
                f.write('\n# changed\n')
            self.assertTrue(any('Hash mismatch' in e for e in blender_tools.check_bundle(root)['errors']))

    def test_unknown_domain_fails_before_runtime(self):
        with self.assertRaisesRegex(ValueError, 'Unknown domain'):
            blender_tools.load('not-a-domain')

    def test_no_nested_skill_registration_or_external_install(self):
        self.assertEqual(list(blender_tools.ROOT.rglob('SKILL.md')), [])
        for guide in blender_tools.ROOT.glob('*/workflow.md'):
            text = guide.read_text()
            self.assertNotIn('skill_get', text, guide)
            self.assertNotIn('ask the user to install', text, guide)


if __name__ == '__main__':
    unittest.main()
