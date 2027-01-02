#!/usr/bin/env python3
"""Install one verified Joyally collection, upgrade it, or switch back offline."""
import argparse
import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = re.compile(r"youngjunning/joyally-[a-z0-9-]+")
NAME = re.compile(r"joyally-[a-z0-9-]+")
TAG = re.compile(r"v(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)")


def entry_path(repo, name):
    if name in {'joyally-cpa', 'joyally-motion', 'joyally-design', 'joyally-illust'} and repo.endswith('/' + name):
        return '.'
    return 'skills/' + name


def registry():
    rows = json.loads((ROOT / 'registry.json').read_text(encoding='utf-8'))
    return {r['name']: r['repository'] for r in rows
            if r['repository'] and r['name'] != 'joyally-skills'}


def validate(lock, sources):
    if lock.get('schema') != 1 or set(lock['sources']) != set(sources.values()):
        raise ValueError('Lock and professional sources differ')
    for repo, pin in lock['sources'].items():
        if not SOURCE.fullmatch(repo) or not TAG.fullmatch(pin['tag']):
            raise ValueError(f'Invalid source or tag: {repo}')
        if not re.fullmatch('[0-9a-f]{40}', pin['commit']):
            raise ValueError(f'Invalid commit for {repo}')
        expected = {name for name, origin in sources.items() if origin == repo}
        if set(pin['skills']) != expected:
            raise ValueError(f'Skill inventory differs for {repo}')
        for name, path in pin['skills'].items():
            if not NAME.fullmatch(name) or path != entry_path(repo, name):
                raise ValueError(f'Invalid layout: {name}')
    return lock


def git(*args):
    return subprocess.check_output(['git', *args], text=True).strip()


def checkout(repo, pin, target):
    url = f'https://github.com/{repo}.git'
    git('clone', '-q', '--depth=1', '--branch', pin['tag'], '--no-checkout', url, str(target))
    tagged = git('-C', str(target), 'rev-parse', 'refs/tags/' + pin['tag'] + '^{commit}')
    if tagged != pin['commit'] or git('-C', str(target), 'rev-parse', 'HEAD') != tagged:
        raise ValueError(f"{repo} {pin['tag']} does not match the locked commit")
    tree = git('-C', str(target), 'ls-tree', '-r', 'HEAD')
    if any(line[:6] not in ('100644', '100755') for line in tree.splitlines()):
        raise ValueError(f'Unexpected link or submodule in {repo}')
    git('-C', str(target), 'checkout', '-q', '--detach', pin['commit'])
    for name, path in pin['skills'].items():
        text = (target / path / 'SKILL.md').read_text(encoding='utf-8')
        if not text.startswith('---\n') or not re.search(r'^name: *' + re.escape(name) + r' *$', text.split('\n---\n')[0], re.M):
            raise ValueError(f'Invalid entry: {repo}/{path}')


def active(dest, store):
    if not dest.is_symlink():
        if dest.exists():
            raise ValueError('Destination already exists. Choose a new, dedicated skills directory.')
        return None
    folder = dest.resolve(strict=True)
    if folder.parent.parent != store or folder.name != 'skills' or not folder.parent.name.startswith('set-'):
        raise ValueError('Refusing to replace an unrelated link')
    return folder.parent


def metadata(folder):
    info = json.loads((folder / 'installed.json').read_text(encoding='utf-8'))
    installed = {n: repo for repo, pin in info['sources'].items() for n in pin['skills']}
    validate({'schema': 1, 'sources': info['sources']}, installed)
    for repo, pin in info['sources'].items():
        root = folder / repo.split('/')[1]
        if root.is_symlink() or not (root / '.git').is_dir() or git('-C', str(root), 'rev-parse', 'HEAD') != pin['commit']:
            raise ValueError(f'Changed checkout: {repo}')
        if git('-C', str(root), 'status', '--porcelain', '--untracked-files=no'):
            raise ValueError(f'Local changes: {repo}. Keep this snapshot and resolve edits first.')
    skills = folder / 'skills'
    if set(p.name for p in skills.iterdir()) != set(info['selection']):
        raise ValueError('Installed skill list was modified')
    for name in info['selection']:
        repo = installed[name]
        path = info['sources'][repo]['skills'][name]
        root = folder / repo.split('/')[1]
        if (skills / name).resolve(strict=True) != root / path:
            raise ValueError(f'Modified entry: {name}')
    return info


def switch(dest, store, before, target):
    with tempfile.TemporaryDirectory(dir=store) as tmp:
        link = Path(tmp) / 'active'
        link.symlink_to(target / 'skills', target_is_directory=True)
        if active(dest, store) != before:
            raise ValueError('Destination changed during installation')
        if before is None:
            dest.symlink_to(target / 'skills', target_is_directory=True)
        else:
            os.replace(link, dest)


def apply(action, dest, lock=None, names=None):
    dest = dest.expanduser().absolute()
    dest = dest.parent.resolve() / dest.name
    store = dest.with_name('.' + dest.name + '-joyally')
    if store.is_symlink():
        raise ValueError('Refusing a linked snapshot store')
    old = active(dest, store)
    if action == 'install' and old:
        raise ValueError('Already installed. Use upgrade.')
    if action != 'install' and not old:
        raise ValueError('No managed installation')
    current = metadata(old) if old else None
    if action == 'status':
        return current
    if action == 'rollback':
        previous = current['previous']
        if not previous or not re.fullmatch(r'set-[a-z0-9_]+', previous):
            raise ValueError('No previous snapshot')
        prior = store / previous
        if prior.is_symlink() or (prior / 'skills').is_symlink():
            raise ValueError('Invalid previous snapshot')
        info = metadata(prior)
        switch(dest, store, old, prior)
        return info

    if current:
        names = None if current['all'] else current['selection']
    available = {n: repo for repo, pin in lock['sources'].items() for n in pin['skills']}
    selected = sorted(set(available if names is None else names))
    if not selected or set(selected) - set(available):
        raise ValueError('Missing or unknown skill selection')
    pins = {available[n]: lock['sources'][available[n]] for n in selected}
    info = dict(selection=selected, sources=pins, all=names is None,
                previous=old.name if old else None)
    if current and current['sources'] == pins and current['selection'] == selected:
        return current
    store.mkdir(parents=True, exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix='set-', dir=store))
    try:
        (folder / 'skills').mkdir()
        for repo, pin in pins.items():
            checkout(repo, pin, folder / repo.split('/')[1])
        for name in selected:
            repo = available[name]
            entry = folder / repo.split('/')[1] / pins[repo]['skills'][name]
            (folder / 'skills' / name).symlink_to(entry, target_is_directory=True)
        (folder / 'installed.json').write_text(json.dumps(info, indent=2) + '\n', encoding='utf-8')
        metadata(folder)
        switch(dest, store, old, folder)
    except Exception:
        shutil.rmtree(folder)
        raise
    return info


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('list')
    for action in ('install', 'upgrade', 'rollback', 'status'):
        p = sub.add_parser(action)
        p.add_argument('--dest', required=True, type=Path)
        if action == 'install':
            choice = p.add_mutually_exclusive_group(required=True)
            choice.add_argument('--skill', action='append')
            choice.add_argument('--all', action='store_true')
    args = parser.parse_args()
    try:
        lock = None
        if args.command in ('list', 'install', 'upgrade'):
            lock = validate(json.loads((ROOT / 'versions.json').read_text()), registry())
        result = lock if args.command == 'list' else apply(
            args.command, args.dest, lock, getattr(args, 'skill', None))
        print(json.dumps(result, indent=2))
    except (OSError, ValueError, KeyError, TypeError, StopIteration, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
