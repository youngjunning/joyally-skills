import importlib.util
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

spec = importlib.util.spec_from_file_location('link_skills', Path(__file__).resolve().parents[1] / 'scripts/link-skills.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class LinkSkillsTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name).resolve()
        self.source = self.base / 'source'
        self.source.mkdir()
        (self.source / 'SKILL.md').write_text('test fixture')
        self.dest = self.base / 'agent'
        self.backups = self.base / 'backups'

    def install(self, **kwargs):
        return module.install([('sample', self.source)], self.dest, backup_root=self.backups, **kwargs)

    def test_dry_run_does_not_create_destination(self):
        self.assertEqual(self.install(dry_run=True), [('sample', 'link')])
        self.assertFalse(self.dest.exists())

    def test_install_is_idempotent(self):
        self.install()
        self.assertEqual((self.dest / 'sample').resolve(), self.source)
        self.assertEqual(self.install(), [('sample', 'unchanged')])

    def test_conflict_stops_before_any_mutation(self):
        self.dest.mkdir()
        (self.dest / 'sample').mkdir()
        with self.assertRaises(ValueError):
            module.install([('first', self.source), ('sample', self.source)], self.dest)
        self.assertFalse((self.dest / 'first').exists())
        self.assertFalse(self.backups.exists())

    def test_replace_preserves_existing_contents(self):
        old = self.dest / 'sample'
        old.mkdir(parents=True)
        (old / 'custom.txt').write_text('keep my changes')
        self.install(replace=True)
        self.assertTrue(old.is_symlink())
        backup = next(self.backups.glob('*/sample/custom.txt'))
        self.assertEqual(backup.read_text(), 'keep my changes')

    def test_dangling_link_is_preserved_in_backup(self):
        self.dest.mkdir()
        (self.dest / 'sample').symlink_to(self.base / 'missing')
        self.install(replace=True)
        backup = next(self.backups.iterdir()) / 'sample'
        self.assertTrue(backup.is_symlink())
        self.assertEqual(backup.readlink(), self.base / 'missing')

    def test_destination_inside_source_checkout_is_rejected(self):
        with self.assertRaises(ValueError):
            module.install([('sample', self.source)], module.ROOT / 'skills', dry_run=True)

    def test_codex_agents_rule_preserves_content_and_is_idempotent(self):
        agents = self.base / 'codex' / 'AGENTS.md'
        agents.parent.mkdir()
        agents.write_text('# Existing guidance\n\nKeep this.\n', encoding='utf-8')
        sources = [('joyally-answer', self.source)]
        kwargs = {'agents_file': agents}
        self.assertEqual(module.install(sources, self.dest, dry_run=True, **kwargs)[-1], ('Codex AGENTS.md', 'update'))
        self.assertEqual(agents.read_text(encoding='utf-8'), '# Existing guidance\n\nKeep this.\n')
        module.install(sources, self.dest, **kwargs)
        content = agents.read_text(encoding='utf-8')
        self.assertTrue(content.startswith('# Existing guidance\n\nKeep this.\n'))
        self.assertEqual(content.count(module.AGENTS_BEGIN), 1)
        self.assertIn(module.AGENTS_RULE, content)
        self.assertEqual(module.install(sources, self.dest, **kwargs)[-1], ('Codex AGENTS.md', 'unchanged'))
        self.assertEqual(agents.read_text(encoding='utf-8'), content)

    def test_existing_manual_rule_is_not_duplicated(self):
        agents = self.base / 'AGENTS.md'
        original = '# 回复规范\n\n每次给出最终回复前，使用 `joyally-answer` 技能。\n'
        agents.write_text(original, encoding='utf-8')
        result = module.install([('joyally-answer', self.source)], self.dest, agents_file=agents)
        self.assertEqual(result[-1], ('Codex AGENTS.md', 'unchanged'))
        self.assertEqual(agents.read_text(encoding='utf-8'), original)

    def test_marked_rule_is_updated_without_touching_other_content(self):
        agents = self.base / 'AGENTS.md'
        agents.write_text(f'Before\n{module.AGENTS_BEGIN}\nold rule\n{module.AGENTS_END}\nAfter\n', encoding='utf-8')
        module.install([('joyally-answer', self.source)], self.dest, agents_file=agents)
        self.assertEqual(agents.read_text(encoding='utf-8'), f'Before\n{module.AGENTS_BLOCK}\nAfter\n')

    def test_marked_rule_with_conflict_outside_block_stops_installation(self):
        agents = self.base / 'AGENTS.md'
        agents.write_text(f'{module.AGENTS_BLOCK}\n最终回复不要使用 `joyally-answer` 技能。\n', encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'review it manually'):
            module.install([('joyally-answer', self.source)], self.dest, agents_file=agents)
        self.assertFalse(self.dest.exists())

    def test_ambiguous_rule_stops_before_links_are_created(self):
        agents = self.base / 'AGENTS.md'
        agents.write_text('Consider joyally-answer when useful.\n', encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'review it manually'):
            module.install([('joyally-answer', self.source)], self.dest, agents_file=agents)
        self.assertFalse(self.dest.exists())

    def test_negative_rule_is_not_treated_as_equivalent(self):
        agents = self.base / 'AGENTS.md'
        agents.write_text('最终回复不要使用 `joyally-answer` 技能。\n', encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'review it manually'):
            module.install([('joyally-answer', self.source)], self.dest, agents_file=agents)
        self.assertFalse(self.dest.exists())

    def test_equivalent_and_conflicting_rules_still_stop_installation(self):
        agents = self.base / 'AGENTS.md'
        agents.write_text('每次给出最终回复前，使用 `joyally-answer` 技能。\n最终回复不要使用 `joyally-answer` 技能。\n',
                          encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'review it manually'):
            module.install([('joyally-answer', self.source)], self.dest, agents_file=agents)
        self.assertFalse(self.dest.exists())

    def test_codex_cli_configures_only_codex_destination(self):
        codex_home = self.base / 'codex'
        environment = {**os.environ, 'CODEX_HOME': str(codex_home)}
        script = module.ROOT / 'scripts' / 'link-skills.py'
        result = subprocess.run([sys.executable, str(script), '--dest', str(codex_home / 'skills')],
                                env=environment, text=True, capture_output=True, check=True)
        self.assertIn('Codex AGENTS.md: update', result.stdout)
        self.assertIn(module.AGENTS_RULE, (codex_home / 'AGENTS.md').read_text(encoding='utf-8'))
        other = self.base / 'other-agent' / 'skills'
        subprocess.run([sys.executable, str(script), '--dest', str(other)],
                       env=environment, text=True, capture_output=True, check=True)
        self.assertFalse((other.parent / 'AGENTS.md').exists())

    def test_codex_cli_detects_symlinked_skills_directory(self):
        codex_home = self.base / 'codex'
        codex_home.mkdir()
        physical_skills = self.base / 'physical-skills'
        physical_skills.mkdir()
        (codex_home / 'skills').symlink_to(physical_skills, target_is_directory=True)
        environment = {**os.environ, 'CODEX_HOME': str(codex_home)}
        script = module.ROOT / 'scripts' / 'link-skills.py'
        result = subprocess.run([sys.executable, str(script), '--dest', str(codex_home / 'skills')],
                                env=environment, text=True, capture_output=True, check=True)
        self.assertIn('Codex AGENTS.md: update', result.stdout)
        self.assertIn(module.AGENTS_RULE, (codex_home / 'AGENTS.md').read_text(encoding='utf-8'))


if __name__ == '__main__':
    unittest.main()
