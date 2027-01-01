#!/usr/bin/env python3
"""Link this checkout into one explicitly selected Agent skill directory."""
import argparse
import json
import os
from datetime import datetime, timezone
from pathlib import Path
import shutil
import tempfile

ROOT = Path(__file__).resolve().parents[1]
AGENTS_BEGIN = '<!-- joyally-answer:begin -->'
AGENTS_END = '<!-- joyally-answer:end -->'
AGENTS_RULE = '每次给出最终回复前，使用 `joyally-answer` 技能：读取并遵循其 `SKILL.md`。'
AGENTS_BLOCK = f'{AGENTS_BEGIN}\n{AGENTS_RULE}\n{AGENTS_END}'


def has_equivalent_manual_rule(content):
    mentioned = [line.strip() for line in content.splitlines() if 'joyally-answer' in line]
    for line in mentioned:
        if line in (AGENTS_RULE, '每次给出最终回复前，使用 `joyally-answer` 技能。'):
            continue
        if (line.startswith('每次给出最终回复前，使用 `joyally-answer` 技能：读取并遵循 `')
                and line.endswith('/SKILL.md`。')):
            continue
        return False
    return bool(mentioned)


def plan_agents_update(path):
    path = Path(path).expanduser()
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise ValueError(f'Cannot safely update Codex instructions: {path}')
    current = path.read_text(encoding='utf-8') if path.exists() else ''
    begins, ends = current.count(AGENTS_BEGIN), current.count(AGENTS_END)
    if begins != ends or begins > 1:
        raise ValueError(f'Malformed joyally-answer block in {path}; review it manually.')
    if begins:
        start = current.index(AGENTS_BEGIN)
        end = current.index(AGENTS_END)
        if end < start:
            raise ValueError(f'Malformed joyally-answer block in {path}; review it manually.')
        outside = current[:start] + current[end + len(AGENTS_END):]
        if 'joyally-answer' in outside:
            raise ValueError(f'Additional joyally-answer guidance in {path}; review it manually.')
        updated = current[:start] + AGENTS_BLOCK + current[end + len(AGENTS_END):]
    elif 'joyally-answer' in current:
        if has_equivalent_manual_rule(current):
            return 'unchanged', None
        raise ValueError(f'Existing joyally-answer guidance in {path}; review it manually.')
    else:
        separator = '' if not current else '\n' if current.endswith('\n') else '\n\n'
        updated = current + separator + AGENTS_BLOCK + '\n'
    return ('unchanged', None) if updated == current else ('update', updated)


def write_agents_update(path, content):
    path = Path(path).expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile('w', encoding='utf-8', dir=path.parent, prefix='.AGENTS.', delete=False) as output:
            temporary = Path(output.name)
            output.write(content)
        if path.exists():
            os.chmod(temporary, path.stat().st_mode)
        os.replace(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def install(sources, dest, *, replace=False, dry_run=False, backup_root=None, agents_file=None):
    dest = Path(dest).expanduser().resolve()
    if dest == ROOT or ROOT in dest.parents:
        raise ValueError('The destination must be outside the source checkout.')
    actions = []
    for name, source in sources:
        source = Path(source).resolve()
        if not (source / 'SKILL.md').is_file():
            raise ValueError(f'Missing skill entry: {source}')
        target = dest / name
        if target.is_symlink() and target.resolve() == source:
            actions.append((name, source, target, 'unchanged'))
        elif target.exists() or target.is_symlink():
            if not replace:
                raise ValueError(f'Existing install: {target}; use --replace to back it up first.')
            actions.append((name, source, target, 'backup + link'))
        else:
            actions.append((name, source, target, 'link'))
    agents_plan = None
    if agents_file is not None and any(name == 'joyally-answer' for name, _ in sources):
        agents_plan = plan_agents_update(agents_file)
    # Finish every preflight check before changing any installation.
    if dry_run:
        result = [(name, action) for name, _, _, action in actions]
        if agents_plan is not None:
            result.append(('Codex AGENTS.md', agents_plan[0]))
        return result
    backup = None
    for name, source, target, action in actions:
        if action == 'unchanged':
            continue
        dest.mkdir(parents=True, exist_ok=True)
        if action == 'backup + link':
            if backup is None:
                base = Path(backup_root or Path.home() / '.local/share/youngjunning-skills/backups')
                base.mkdir(parents=True, exist_ok=True)
                import tempfile
                stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ-')
                backup = Path(tempfile.mkdtemp(prefix=stamp, dir=base))
            shutil.move(str(target), str(backup / name))
        try:
            target.symlink_to(source, target_is_directory=True)
        except OSError:
            if action == 'backup + link' and not target.exists() and not target.is_symlink():
                shutil.move(str(backup / name), str(target))
            raise
    if backup:
        print(f'Backup: {backup}')
    if agents_plan is not None and agents_plan[1] is not None:
        write_agents_update(agents_file, agents_plan[1])
    result = [(name, action) for name, _, _, action in actions]
    if agents_plan is not None:
        result.append(('Codex AGENTS.md', agents_plan[0]))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dest', type=Path, required=True)
    parser.add_argument('--replace', action='store_true')
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    catalog = json.loads((ROOT / 'catalog.json').read_text())
    sources = []
    for item in catalog:
        if item.get('snapshot'):
            print(f"{item['name']}: skipped compatibility snapshot")
            continue
        sources.append((item['name'], ROOT / item['path']))
    codex_home = Path(os.environ.get('CODEX_HOME', Path.home() / '.codex')).expanduser().resolve()
    agents_file = codex_home / 'AGENTS.md' if args.dest.expanduser().resolve() == (codex_home / 'skills').resolve() else None
    try:
        for name, action in install(sources, args.dest, replace=args.replace, dry_run=args.dry_run, agents_file=agents_file):
            print(f'{name}: {action}')
    except (ValueError, OSError) as error:
        parser.exit(1, f'{error}\n')


if __name__ == '__main__':
    main()
