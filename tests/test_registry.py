import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from scripts.validate import validate_registry


ROOT = Path(__file__).resolve().parents[1]
DIRECTORY = Path('skills/productivity/joyally-skills')


class DirectoryTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.skill = shutil.copytree(ROOT / DIRECTORY, self.root / DIRECTORY)
        self.file = self.skill / 'registry.json'
        self.entries = json.loads(self.file.read_text())
        self.catalog = json.loads((ROOT / 'catalog.json').read_text())

    def lookup(self, keyword, code=0):
        result = subprocess.run([sys.executable, self.skill / 'find.py', keyword],
                                cwd=self.root, capture_output=True, text=True)
        self.assertEqual(result.returncode, code, result.stderr)
        return result.stdout

    def test_standalone_discovery(self):
        for query, expected in [('架构图', 'diagrams'), ('扩展图标', 'icons'),
                                ('统计图', 'charts'), ('插画', 'image')]:
            with self.subTest(query=query):
                self.assertIn('youngjunning/joyally-images --skill joyally-' + expected,
                              self.lookup(query))
        dashboard = self.lookup('仪表盘')
        self.assertIn('--skill joyally-design', dashboard)
        self.assertIn('--skill joyally-charts', dashboard)
        self.assertIn('--skill joyally-image', self.lookup('骨骼'))
        self.assertIn('--skill joyally-avatar', self.lookup('Cubism'))
        self.assertNotIn('joyally-motion', self.lookup('joyally-video'))
        self.assertIn('--skill joyally-video', self.lookup('镜头运动'))
        self.assertNotIn('npx', self.lookup('joyally-motion'))
        self.assertEqual(self.lookup('JOYALLY-IMAGE').count('npx'), 1)
        self.assertEqual(self.lookup('no-such-skill', 1), '')

    def test_wrong_source_dangling_helper_duplicate_and_missing(self):
        self.assertEqual(validate_registry(self.root, self.catalog), [])
        by_name = {entry['name']: entry for entry in self.entries}
        by_name['joyally-image']['repository'] = 'youngjunning/joyally-skills'
        by_name['joyally-design']['helpers'].append('missing')
        self.entries.append(by_name['joyally-icons'])
        self.entries.remove(by_name['joyally-video'])
        self.file.write_text(json.dumps(self.entries))
        errors = validate_registry(self.root, self.catalog)
        self.assertIn('local source mismatch: joyally-image', errors)
        self.assertIn('invalid helpers: joyally-design', errors)
        self.assertIn('duplicate registry name', errors)
        self.assertIn('unregistered local skill: joyally-video', errors)

    def test_linker_preserves_existing_installations_even_on_replace(self):
        dest = self.root / 'installed'
        dest.mkdir()
        legacy = ['image', 'charts', 'diagrams', 'icons', 'motion']
        for suffix in legacy:
            (dest / ('joyally-' + suffix)).write_text('keep')
        subprocess.run([sys.executable, ROOT / 'scripts/link-skills.py',
                        '--dest', dest, '--replace'], cwd=self.root,
                       capture_output=True, check=True)
        for suffix in legacy:
            self.assertEqual((dest / ('joyally-' + suffix)).read_text(), 'keep')
        self.assertEqual((dest / 'joyally-skills').resolve(), ROOT / DIRECTORY)
