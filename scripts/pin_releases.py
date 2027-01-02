"""Resolve published professional tags to commits. No working checkout is installed."""
import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import bundle


def resolve(repo, tag, names):
    if not bundle.SOURCE.fullmatch(repo) or (tag and not bundle.TAG.fullmatch(tag)):
        raise ValueError(f'Unexpected release: {repo} {tag}')
    endpoint = 'tags/' + tag if tag else 'latest'
    release = json.loads(subprocess.check_output(
        ['gh', 'api', f'repos/{repo}/releases/{endpoint}']))
    if release['draft'] or release['prerelease'] or (tag and release['tag_name'] != tag):
        raise ValueError(f'Not a stable release: {repo}')
    tag = release['tag_name']
    if not bundle.TAG.fullmatch(tag):
        raise ValueError(f'Invalid tag: {tag}')
    ref = 'refs/tags/' + tag
    rows = bundle.git('ls-remote', '--exit-code', f'https://github.com/{repo}.git',
                      ref, ref + '^{}').splitlines()
    refs = {r: sha for sha, r in (line.split() for line in rows)}
    return {'tag': tag, 'commit': refs.get(ref + '^{}', refs[ref]),
            'skills': {n: bundle.entry_path(repo, n)
                       for n in sorted(names)}}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--update', action='append', metavar='REPOSITORY',
                   help='Update just this repository to its latest stable release')
    p.add_argument('--all', action='store_true', help='Update all repositories')
    args = p.parse_args()
    sources = bundle.registry()
    repos = set(sources.values())
    updates = set(args.update or ())
    if updates - repos or (updates and args.all):
        p.error('Choose registered repository names or --all')
    path = ROOT / 'versions.json'
    previous = {} if args.all and not path.exists() else json.loads(path.read_text())['sources']
    result = {'schema': 1, 'sources': {}}
    for repo in sorted(repos):
        refresh = args.all or repo in updates
        pin = resolve(repo, None if refresh else previous[repo]['tag'],
                      [n for n, source in sources.items() if source == repo])
        if not refresh and previous[repo] != pin:
            raise ValueError(f'Pinned tag or skill inventory changed: {repo}')
        if repo in previous and previous[repo]['tag'] == pin['tag'] and previous[repo]['commit'] != pin['commit']:
            raise ValueError(f'Retagged release: {repo}')
        result['sources'][repo] = pin
        print(repo, pin['tag'], pin['commit'])
    bundle.validate(result, sources)
    if args.all or updates:
        path.write_text(json.dumps(result, indent=2) + '\n')
    elif result['sources'] != previous:
        raise ValueError('Unexpected sources in lock')


if __name__ == '__main__':
    main()
