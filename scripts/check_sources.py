"""Compare the public registry with local source checkouts, without installing anything."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
INSTALL = re.compile(r'\bnpx skills add (youngjunning/joyally-[\w-]+) --skill (joyally-[\w-]+)')


def check_sources(parent, entries):
    sources = {item['name']: item['repository'] for item in entries}
    repos = defaultdict(set)
    for name, source in sources.items():
        if source:
            repos[source].add(name)
    errors = []
    for source, expected in repos.items():
        if not re.fullmatch(r'youngjunning/[a-z0-9-]+', source):
            errors.append(f'invalid repository: {source}')
            continue
        repo = parent / source.split('/')[1]
        paths = {}
        docs = [repo / 'README.md']
        for pattern in ('SKILL.md', 'skills/*/SKILL.md', 'skills/*/*/SKILL.md'):
            for entry in repo.glob(pattern):
                path = entry.parent.relative_to(repo).as_posix()
                name = entry.parent.name
                front = entry.read_text(encoding='utf-8').split('\n---\n', 1)[0]
                if not front.startswith('---\n') or not re.search(r'^name: *' + re.escape(name) + r' *$', front, re.M):
                    errors.append(f'{source}/{path}: name mismatch')
                if name in paths:
                    errors.append(f'{source}: duplicate entry {name}')
                paths[name] = path
                docs.append(entry)
        if expected != set(paths):
            errors.append(f'{source}: registry mismatch {sorted(expected ^ set(paths))}')
        catalog = repo / 'catalog.json'
        if catalog.exists():
            rows = json.loads(catalog.read_text(encoding='utf-8'))
            if len(rows) != len(paths) or {r['name']: r['path'] for r in rows} != paths:
                errors.append(f'{source}: catalog mismatch')
        for folder in ('app', 'components', 'content'):
            docs.extend((repo / 'website' / folder).rglob('*.tsx'))
        for doc in docs:
            if not doc.is_file():
                errors.append(f'{source}: missing {doc.name}')
                continue
            for target, skill in INSTALL.findall(doc.read_text(encoding='utf-8')):
                if sources.get(skill) != target:
                    errors.append(f'{source}/{doc.relative_to(repo)}: wrong source for {skill}: {target}')
    return errors


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('parent', type=Path)
    args = parser.parse_args()
    registry = ROOT / 'skills/productivity/joyally-skills/registry.json'
    entries = json.loads(registry.read_text(encoding='utf-8'))
    errors = check_sources(args.parent.resolve(), entries)
    if errors:
        raise SystemExit('\n'.join(errors))
    public = [row['repository'] for row in entries if row['repository']]
    print(f'Checked {len(public)} skills across {len(set(public))} source repositories.')
