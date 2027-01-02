import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import bundle
from scripts.pin_releases import resolve


class BundleTest(unittest.TestCase):
    def setUp(self):
        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        root = Path(td.name)
        self.dest = root / 'skills'
        self.repo = root / 'fixtures'
        self.name = 'joyally-boat'
        self.origin = 'youngjunning/joyally-lake'
        self.entry = self.dest / self.name / 'SKILL.md'
        self.path = 'skills/' + self.name
        self.src = self.repo / self.path
        self.src.mkdir(parents=True)
        self.git('init', '-q')
        self.one = self.release('v0.1.0')
        self.two = self.release('v0.2.0')
        original = bundle.git

        def local(*args):
            return original(*(self.repo.as_uri() if arg == 'https://github.com/' + self.origin + '.git'
                              else arg for arg in args))

        mock = patch.object(bundle, 'git', side_effect=local)
        mock.start()
        self.addCleanup(mock.stop)

    def git(self, *args):
        return subprocess.check_output(['git', '-C', str(self.repo), '-c', 'user.name=Test',
                                        '-c', 'user.email=test@example.org', *args], text=True).strip()

    def release(self, tag):
        (self.src / 'SKILL.md').write_text(f'---\nname: {self.name}\n---\n{tag}\n')
        self.git('add', '.')
        self.git('commit', '-qm', tag)
        self.git('tag', tag)
        pin = {'tag': tag, 'commit': self.git('rev-parse', 'HEAD'), 'skills': {self.name: self.path}}
        return bundle.validate({'schema': 1, 'sources': {self.origin: pin}}, {self.name: self.origin})

    def test_illust_snapshot_layout_depends_on_source(self):
        name = 'joyally-illust'
        self.assertEqual(bundle.entry_path('youngjunning/joyally-studio', name), 'skills/' + name)
        self.assertEqual(bundle.entry_path('youngjunning/joyally-illust', name), '.')

    def test_install_upgrade_offline_rollback(self):
        bundle.apply('install', self.dest, self.one, [self.name])
        prior = self.dest.resolve()
        self.assertIn('v0.1.0', self.entry.read_text())
        bundle.apply('upgrade', self.dest, self.two)
        self.assertIn('v0.2.0', self.entry.read_text())
        self.assertNotEqual(self.dest.resolve(), prior)
        with patch.object(bundle, 'checkout', side_effect=AssertionError):
            bundle.apply('upgrade', self.dest, self.two)
            bundle.apply('rollback', self.dest)
        self.assertEqual(self.dest.resolve(), prior)
        with self.assertRaises(ValueError):
            bundle.apply('rollback', self.dest)

    def test_failed_upgrade_leaves_previous_active(self):
        bundle.apply('install', self.dest, self.one)
        prior = self.dest.resolve()
        self.two['sources'][self.origin]['commit'] = 'f' * 40
        with self.assertRaisesRegex(ValueError, 'locked commit'):
            bundle.apply('upgrade', self.dest, self.two)
        self.assertEqual(self.dest.resolve(), prior)
        self.assertIn('v0.1.0', self.entry.read_text())

    def test_unmanaged_dest_and_local_edits(self):
        self.dest.mkdir()
        with self.assertRaises(ValueError):
            bundle.apply('install', self.dest, self.one)
        self.dest.rmdir()
        self.dest.symlink_to(self.repo)
        with self.assertRaises(ValueError):
            bundle.apply('upgrade', self.dest, self.two)
        self.dest.unlink()
        bundle.apply('install', self.dest, self.one)
        self.entry.write_text('local')
        with self.assertRaisesRegex(ValueError, 'Local changes'):
            bundle.apply('upgrade', self.dest, self.two)
        self.assertEqual(self.entry.read_text(), 'local')

    def test_invalid_lock_and_missing_selection(self):
        with self.assertRaises(ValueError):
            bundle.apply('install', self.dest, self.one, ['joyally-unknown'])
        with self.assertRaises(ValueError):
            bundle.validate(self.one, {})
        self.one['sources'][self.origin]['skills'][self.name] = '../escape'
        with self.assertRaises(ValueError):
            bundle.validate(self.one, {self.name: self.origin})
        self.assertFalse(self.dest.is_symlink())

    def test_stable_release_only(self):
        for field in ('draft', 'prerelease'):
            data = {'tag_name': 'v0.1.0', 'draft': False, 'prerelease': False, field: True}
            with patch('subprocess.check_output', return_value=json.dumps(data)):
                with self.assertRaises(ValueError):
                    resolve(self.origin, 'v0.1.0', [self.name])

    def test_same_name_does_not_imply_root(self):
        self.assertEqual(bundle.entry_path('youngjunning/joyally-writing', 'joyally-writing'),
                         'skills/joyally-writing')
        self.assertEqual(bundle.entry_path('youngjunning/joyally-design', 'joyally-design'), '.')

    def test_committed_inventory(self):
        pins = json.loads((bundle.ROOT / 'versions.json').read_text())
        bundle.validate(pins, bundle.registry())
