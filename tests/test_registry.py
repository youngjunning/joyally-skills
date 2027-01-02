import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from scripts.check_sources import check_sources
from scripts.validate import validate_registry


ROOT = Path(__file__).resolve().parents[1]


class DirectoryTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.skill = self.root
        for file in ('SKILL.md', 'find.py', 'registry.json'):
            shutil.copy2(ROOT / file, self.skill / file)
        for folder in ('references', 'agents'):
            shutil.copytree(ROOT / folder, self.skill / folder)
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
        self.assertIn('--skill joyally-3d', self.lookup('骨骼'))
        self.assertIn('--skill joyally-avatar', self.lookup('Cubism'))
        video = self.lookup('joyally-video')
        self.assertIn('joyally-motion', video.split('常见协作（可选）')[1])
        self.assertEqual(video.count('--skill'), 1)
        self.assertIn('--skill joyally-video', self.lookup('镜头运动'))
        for query in ('动态插画', 'Animated Illustration', '互动插画',
                      'joyally-illust', 'joyally-animated-illustration'):
            self.assertIn('youngjunning/joyally-illust --skill joyally-illust',
                          self.lookup(query))
            self.assertEqual(self.lookup(query).count('--skill'), 1)
        self.assertIn('youngjunning/joyally-motion --skill joyally-motion', self.lookup('动效'))
        self.assertEqual(self.lookup('JOYALLY-IMAGE').count('npx'), 1)
        self.assertEqual(self.lookup('no-such-skill', 1), '')

    def query(self, *args, code=0):
        result = subprocess.run([sys.executable, self.skill / 'find.py', '--json', *args],
                                cwd=self.root, capture_output=True, text=True)
        self.assertEqual(result.returncode, code, result.stderr)
        return json.loads(result.stdout)

    def test_delivery_terms_and_shared_helpers(self):
        for skill, terms in {
            'video': ('口播视频', '分镜'), 'avatar': ('口播', 'Live2D', 'Cubism'),
            'diagrams': ('思维导图', '技术配图', '交互结构图', 'draw.io'),
            'design': ('主题', '语义色', '主题设计', 'Theme', 'joyally-theme', 'HTML 报告', '演示稿'),
            'image': ('3D 风格海报',), 'motion': ('网页动效',),
            'cpa': ('银行对账',), 'clean': ('清理磁盘',),
        }.items():
            for term in terms:
                with self.subTest(term=term):
                    step, = self.query('--task', term)
                    self.assertEqual([r['name'] for r in step['candidates']], ['joyally-' + skill])
        for term in ('Theme', 'joyally-theme'):
            self.assertEqual([r['name'] for r in self.query(term)], ['joyally-design'])
        by_name = {r['name']: r['helpers'] for r in self.entries}
        for owner in ('image', '3d', 'design', 'video', 'avatar'):
            self.assertIn('joyally-motion', by_name['joyally-' + owner])
        self.assertTrue({'joyally-3d', 'joyally-media'} <= set(by_name['joyally-video']))
        self.assertIn('joyally-media', by_name['joyally-writing'])

    def test_illustration_migration(self):
        for term in ('joyally-animated-illustration', 'joyally-illust', '做一幅动态插画',
                     '水彩绘本动态插画', '2.5D 动态插画'):
            lead = self.query('--task', term)[0]
            self.assertEqual([r['name'] for r in lead['candidates']], ['joyally-illust'])

    def test_illustration_technique_and_delivery(self):
        for term in ('动态插画创作技术', '动态插画动画驱动', '动态插画技术选型', '动态插画渲染方式'):
            lead = self.query('--task', term)[0]
            self.assertEqual([row['name'] for row in lead['candidates']], ['joyally-illust'])

    def test_scenic_hero_is_owned_by_illust(self):
        for hero in ('Scenic Narrative Hero', '场景叙事型 Hero', '场景叙事型首屏',
                     '静态场景叙事型 Hero', '动态场景叙事型 Hero'):
            self.assertEqual([r['name'] for r in self.query(hero)], ['joyally-illust'])
            plan = self.query('--task', hero, '--need', '动态插画')
            self.assertEqual([(s['status'], [r['name'] for r in s['candidates']]) for s in plan],
                             [('candidate', ['joyally-illust']), ('covered', ['joyally-illust'])])

    def test_landing_page_integrates_scenic_hero(self):
        for page in ('落地页', '网页设计'):
            plan = self.query('--task', page, '--need', '场景叙事型 Hero')
            self.assertEqual([(s['role'], s['candidates'][0]['name']) for s in plan],
                             [('lead', 'joyally-design'), ('support', 'joyally-illust')])

    def test_studio_browsing_does_not_create_a_lead(self):
        for args in [('Studio',), ('音视频',), ('--group', 'STUDIO'), ('--group', '音视频')]:
            self.assertEqual({r['name'] for r in self.query(*args)},
                             {'joyally-' + n for n in ('video', 'avatar', 'media', 'voice', 'music',
                                                       'illust')})
        self.assertEqual(self.query('--task', 'Studio', code=1)[0]['status'], 'missing')

    def test_chrome_cleanup_routes(self):
        for command in ("clean tab", "clean tabs", "Clean Chrome", "清理 Chrome 标签页"):
            row, = self.query("--task", command)
            self.assertEqual([c["name"] for c in row["candidates"]], ["joyally-clean"])

    def test_entry_overview_lists_all_groups_and_preserves_json_and_detail(self):
        def render(*args):
            return subprocess.check_output([sys.executable, self.skill / 'find.py', *args],
                                           cwd=self.root, text=True)
        overview = render()
        self.assertIn('--task', overview)
        self.assertNotIn('npx skills add', overview)
        for row in self.entries:
            self.assertIn(row['name'], overview)
            self.assertIn(row['group'], overview)
        self.assertEqual(self.query(), self.entries)
        self.assertEqual(self.query('--all'), self.entries)
        self.assertIn('npx skills add', render('--all'))

    def test_existing_assets_skip_only_the_named_work(self):
        steps = self.query('--task', '网页', '--have', '配音', '--have', '配 音',
                           '--need', '配音', '--need', '人声修复', '--need', '音乐')
        self.assertEqual([(s['role'], s['status']) for s in steps],
                         [('lead', 'candidate'), ('input', 'reuse'),
                          ('support', 'candidate'), ('support', 'candidate')])
        self.assertEqual([[c['name'] for c in s['candidates']] for s in steps],
                         [['joyally-design'], [], ['joyally-voice'], ['joyally-music']])
        plan = self.query('--task', '视频', '--have', '视频', '--have', '已授权片头',
                          '--need', '剪辑', '--need', '未知能力', code=1)
        self.assertEqual([s['status'] for s in plan],
                         ['candidate', 'reuse', 'reuse', 'covered', 'missing'])
        for args in [('--have', '音乐'), ('--task', '视频', '--have', '  ')]:
            result = subprocess.run([sys.executable, self.skill / 'find.py', *args],
                                    cwd=self.root, capture_output=True)
            self.assertEqual(result.returncode, 2)

    def test_handoff_text_distinguishes_reuse_and_pending_leads(self):
        def render(*args, code=0):
            result = subprocess.run([sys.executable, self.skill / 'find.py', *args],
                                    cwd=self.root, capture_output=True, text=True)
            self.assertEqual(result.returncode, code, result.stderr)
            return result.stdout
        text = render('--task', '网页', '--have', '配音', '--need', '背景音乐')
        self.assertIn('复用 · 配音', text)
        self.assertNotIn('joyally-voice', text)
        self.assertIn('协作 · 背景音乐 · joyally-music', text)
        self.assertIn('最终验收 · joyally-design', text)
        for target in ('仪表盘', '未知成果'):
            unresolved = render('--task', target, '--need', '背景音乐', code=1)
            self.assertIn('主导方待确认', unresolved)
            self.assertNotIn('最终验收 ·', unresolved)

    def test_dashboard_needs_a_scope_before_assigning_a_lead(self):
        step, = self.query('--task', '仪表盘', code=1)
        self.assertEqual(step['status'], 'ambiguous')
        self.assertEqual({x['name'] for x in step['candidates']},
                         {'joyally-design', 'joyally-charts'})
        for task, skill in [('仪表盘页面', 'design'), ('仪表盘图表', 'charts'),
                            ('技能选型', 'skills'), ('安装来源', 'skills')]:
            step, = self.query('--task', task)
            self.assertEqual([x['name'] for x in step['candidates']], ['joyally-' + skill])

    def test_browser_extension_has_one_entry_for_mv3_and_agent_work(self):
        name = 'joyally-browser-extension'
        plan = self.query('--task', '浏览器扩展', '--need', 'MV3', '--need', '浏览器 Agent')
        self.assertEqual([step['status'] for step in plan], ['candidate', 'covered', 'covered'])
        for step in plan:
            self.assertEqual([row['name'] for row in step['candidates']], [name])
        self.assertIn('--skill ' + name, self.lookup('AICE'))
        for old in ('joyally-chrome-extensions', 'joyally-aice'):
            self.assertNotIn(old, {row['name'] for row in self.catalog + self.entries})

    def test_independent_sources_are_discoverable_without_local_copies(self):
        repos = {
            'design': ('design',),
            'cpa': ('cpa',),
            'writing': ('writing', 'fiction'),
            'tools': ('answer', 'page', 'clean', 'craft', 'browser-extension',
                      'package', 'web-perf', 'macos', 'ubuntu', 'aliyun'),
            'motion': ('motion',),
            'images': ('image', 'charts', 'icons', 'diagrams', '3d'),
            'studio': ('music', 'voice', 'video', 'avatar', 'media'),
            'illust': ('illust',),
        }
        self.assertEqual([(r['name'], r['path']) for r in self.catalog], [('joyally-skills', '.')])
        self.assertFalse((ROOT / 'skills').exists())
        self.assertEqual({r['name'] for r in self.entries if r['repository']},
                         {'joyally-skills'} | {'joyally-' + n for names in repos.values() for n in names})
        self.assertFalse(any('snapshot' in row for row in self.catalog))
        for repo, suffixes in repos.items():
            for suffix in suffixes:
                name = 'joyally-' + suffix
                with self.subTest(skill=name):
                    self.assertNotIn(name, {row['name'] for row in self.catalog})
                    self.assertIn(f'youngjunning/joyally-{repo} --skill {name}', self.lookup(name))
        self.assertEqual({row['name'] for row in self.query('--group', 'Video')},
                         {'joyally-video', 'joyally-avatar', 'joyally-media', 'joyally-illust'})

    def test_source_checkout_detects_drift(self):
        repo = self.root / 'joyally-test'
        skill = repo / 'skills/joyally-test'
        skill.mkdir(parents=True)
        rows = [{'name': 'joyally-test', 'repository': 'youngjunning/joyally-test'}]
        entry = skill / 'SKILL.md'
        entry.write_text('---\nname: joyally-test\n---\n')
        readme = repo / 'README.md'
        readme.write_text('npx skills add youngjunning/joyally-test --skill joyally-test')
        self.assertEqual(check_sources(self.root, rows), [])
        entry.write_text('---\nname: wrong\n---\n')
        (repo / 'catalog.json').write_text('[]')
        readme.write_text(readme.read_text().replace('youngjunning/joyally-test', 'youngjunning/joyally-old'))
        errors = '\n'.join(check_sources(self.root, rows))
        for reason in ('catalog mismatch', 'name mismatch', 'wrong source'):
            self.assertIn(reason, errors)
        entry.unlink()
        self.assertIn('registry mismatch', '\n'.join(check_sources(self.root, rows)))

    def test_sources_must_be_explicit(self):
        self.assertEqual(validate_registry(self.root, self.catalog), [])
        name = 'joyally-motion'
        entry = next(row for row in self.entries if row['name'] == name)
        entry['repository'] = None
        self.file.write_text(json.dumps(self.entries))
        self.assertIn('missing public source: ' + name, validate_registry(self.root, self.catalog))
        entry['hostOnly'] = True
        self.file.write_text(json.dumps(self.entries))
        self.assertEqual(validate_registry(self.root, self.catalog), [])
        entry.update(hostOnly=True, repository='youngjunning/example')
        self.file.write_text(json.dumps(self.entries))
        self.assertIn('invalid host-only entry: ' + name, validate_registry(self.root, self.catalog))

    def test_keyword_search_stays_broad_when_a_capability_matches_exactly(self):
        for keyword, expected in [('视频', {'joyally-video', 'joyally-media'}),
                                  ('审计', {'joyally-cpa', 'joyally-web-perf', 'joyally-clean'}),
                                  ('运动', {'joyally-video', 'joyally-motion'})]:
            self.assertTrue(expected <= {row['name'] for row in self.query(keyword)})
        plan = self.query('--task', '视频')
        self.assertEqual([item['name'] for item in plan[0]['candidates']], ['joyally-video'])

    def test_consumer_can_request_unlisted_specialists(self):
        for target, needs, expected in [
            ('网页', ['配乐', '配音', '动效'], ['design', 'music', 'voice', 'motion']),
            ('网页', [], ['design']),
            ('Chrome Manifest V3 扩展', ['扩展图标'], ['browser-extension', 'icons']),
            ('配音', ['界面'], ['voice', 'design']),
            ('视频', ['物体运动', '建模', '美术指导'], ['video', 'motion', '3d', 'design']),
            ('视频', ['运动规律', 'Blender 动画'], ['video', 'motion', '3d']),
            ('运镜设计', ['Blender 运镜'], ['video', '3d']),
            ('Blender 渲染', [], ['3d']),
            ('3D 风格插画', [], ['image']),
            ('网页', ['3d 模型'], ['design', '3d']),
        ]:
            with self.subTest(target=target, needs=needs):
                plan = self.query('--task', target, *(x for n in needs for x in ('--need', n)))
                self.assertEqual([p['role'] for p in plan], ['lead'] + ['support'] * len(needs))
                self.assertEqual([p['candidates'][0]['name'] for p in plan],
                                 ['joyally-' + name for name in expected])
                self.assertTrue(all(p['status'] == 'candidate' for p in plan))

    def test_groups_are_independent_of_repositories(self):
        design = {row['name']: row for row in self.query('--group', 'Design')}
        self.assertEqual(set(design), {'joyally-design', 'joyally-icons'})
        self.assertEqual(design['joyally-icons']['repository'], 'youngjunning/joyally-images')
        self.assertEqual({item['name'] for item in self.query('--group', 'audio')},
                         {'joyally-music', 'joyally-voice'})

    def test_directory_extensions_do_not_require_caller_changes(self):
        extra = dict(self.entries[0], name='specialist', repository='youngjunning/example',
                     provides=['新专项', '配音'])
        extra.pop('helpers')
        self.entries.append(extra)
        self.file.write_text(json.dumps(self.entries))
        self.assertEqual(validate_registry(self.root, self.catalog), [])
        plan = self.query('--task', '界面', '--need', '网页', '--need', '新专项',
                          '--need', '配音', '--need', '未知专项', code=1)
        self.assertEqual([p['status'] for p in plan],
                         ['candidate', 'covered', 'candidate', 'ambiguous', 'missing'])
        self.assertEqual(plan[2]['candidates'][0]['name'], 'specialist')
        self.assertEqual(len(plan[3]['candidates']), 2)
        self.assertEqual(plan[-1]['candidates'], [])
        extra['provides'] = []
        extra.pop('inputs')
        self.file.write_text(json.dumps(self.entries))
        errors = validate_registry(self.root, self.catalog)
        self.assertIn('invalid provides: specialist', errors)
        self.assertIn('invalid inputs: specialist', errors)

    def test_wrong_source_dangling_helper_duplicate_and_missing(self):
        self.assertEqual(validate_registry(self.root, self.catalog), [])
        by_name = {entry['name']: entry for entry in self.entries}
        by_name['joyally-image']['repository'] = 'youngjunning/joyally-skills'
        by_name['joyally-design']['helpers'].append('missing')
        self.entries.append(by_name['joyally-icons'])
        self.entries.remove(by_name['joyally-skills'])
        self.file.write_text(json.dumps(self.entries))
        errors = validate_registry(self.root, self.catalog)
        self.assertIn('local source mismatch: joyally-image', errors)
        self.assertIn('invalid helpers: joyally-design', errors)
        self.assertIn('duplicate registry name', errors)
        self.assertIn('unregistered local skill: joyally-skills', errors)

    def test_linker_preserves_existing_installations_even_on_replace(self):
        dest = self.root / 'installed'
        dest.mkdir()
        legacy = [r['name'][8:] for r in self.entries if r['name'] != 'joyally-skills'] + ['theme']
        for suffix in legacy:
            (dest / ('joyally-' + suffix)).write_text('keep')
        subprocess.run([sys.executable, ROOT / 'scripts/link-skills.py',
                        '--dest', dest, '--replace'], cwd=self.root,
                       capture_output=True, check=True)
        for suffix in legacy:
            self.assertEqual((dest / ('joyally-' + suffix)).read_text(), 'keep')
        self.assertEqual((dest / 'joyally-skills').resolve(), ROOT)
