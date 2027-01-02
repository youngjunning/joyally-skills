"""按成果查找 Joyally 专业技能、已有材料和协作缺口。离线查询，不安装或执行技能。"""
import argparse
import json
from pathlib import Path


def key(text):
    return ''.join(text.casefold().split())


def lookup_key(query):
    term = key(query)
    if term == 'joyally-animated-illustration':
        return 'joyally-illust'
    return 'joyally-design' if term in ('theme', 'joyally-theme') else term


def group_matches(entries, term):
    groups = ('audio', 'video') if term in ('studio', '音视频') else (term,)
    return [row for row in entries if key(row['group']) in groups]


def candidates(entries, query):
    term = lookup_key(query)
    if not term:
        return []
    exact = [row for row in entries if key(row['name']) == term]
    return exact or [row for row in entries if term in map(key, row['provides'])]


def show(item, hints=False):
    name, repo = item['name'], item['repository']
    print(f"{name} · {item['group']} · {item['outcome']}")
    print("  能力  " + "、".join(item['provides']))
    print("  输入  " + item['inputs'])
    print("  验收  " + item['acceptance'])
    print(f"  公开来源  npx skills add {repo} --skill {name}" if repo else
          '  未登记公开安装源，请核对宿主已有的技能与版本。')
    if repo and name != 'joyally-skills':
        print('  版本  直接安装跟随来源仓。固定版本见 bundle.py list 与 versions.json。')
    if hints and item.get('helpers'):
        print("  常见协作（可选）  " + ", ".join(item['helpers']))


def overview(entries):
    groups = {}
    for item in entries:
        groups.setdefault(item['group'], []).append(item['name'])
    print('Joyally Skills · 按成果找主导技能，按缺口找协作者')
    for group, names in groups.items():
        print(f"{group} · " + '、'.join(names))
    print('浏览  python3 find.py --group Studio  ·  搜索  python3 find.py 仪表盘')
    print('分工  python3 find.py --task 网页 --have 配音 --need 背景音乐')
    print('用 --all 查看全部详情。候选来自目录，使用前核对宿主实际可用的技能。')


def plan_task(entries, task, have, needs):
    # Only explicitly reusable inputs can cover a need. Never suppress the lead
    # or infer that two capabilities from the same skill are interchangeable.
    inputs = {}
    for value in have:
        inputs.setdefault(key(value), value)
    plan = []
    selected = set()
    for index, term in enumerate([task, *needs]):
        if index and key(term) in inputs:
            continue
        options = candidates(entries, term)
        if not options:
            status = 'missing'
        elif len(options) > 1:
            status = 'ambiguous'
        elif options[0]['name'] in selected:
            status = 'covered'
        else:
            status = 'candidate'
            selected.add(options[0]['name'])
        plan.append(dict(role='support' if index else 'lead', request=term,
                         status=status, candidates=options))
        if not index:
            plan.extend(dict(role='input', request=value, status='reuse', candidates=[])
                        for value in inputs.values())
    return plan


def show_plan(plan):
    print('建议分工 · 使用前核对宿主能力和素材，尚未执行')
    for step in plan:
        term, status = step['request'], step['status']
        if status == 'reuse':
            print(f'复用 · {term} · 核对适用性与授权')
            continue
        role = '主导' if step['role'] == 'lead' else '协作'
        label = f'{role} · {term}'
        if status == 'missing':
            print(f'{label} · 未匹配，先用关键词查找相近能力或核对宿主')
        elif status == 'ambiguous':
            print(f'{label} · 待区分，请按成果与验收条件选择')
            for item in step['candidates']:
                show(item)
        else:
            item = step['candidates'][0]
            if status == 'covered':
                print(f"{label} · 由已列出的 {item['name']} 一并处理")
                continue
            print(f"{label} · {item['name']}")
            print('  专长  ' + item['outcome'])
            print('  输入  ' + item['inputs'])
            print('  验收  ' + item['acceptance'])
            print('  来源  ' + (item['repository'] or '仅核对宿主，未登记公开安装源'))
    if plan[0]['status'] == 'candidate':
        print("最终验收 · " + plan[0]['candidates'][0]['name'] + ' 在交付物中复验，标明缺口')
    else:
        print('主导方待确认，协作候选不能代替最终验收。')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('query', nargs='?', help='技能名或短关键词')
    mode.add_argument('--group', help='按专业分组列出技能，Studio 合并浏览 Audio 和 Video')
    mode.add_argument('--all', action='store_true', help='列出全部技能的详情')
    mode.add_argument('--task', help='最终成果的能力词或主导技能全名')
    parser.add_argument('--need', action='append', default=[], help='仍缺的能力，可重复')
    parser.add_argument('--have', action='append', default=[], help='已有且可复用的材料或能力词，可重复')
    parser.add_argument('--json', action='store_true', help='输出结构化结果')
    args = parser.parse_args()
    entries = json.loads(Path(__file__).with_name('registry.json').read_text(encoding='utf-8'))

    if args.task is not None:
        if any(not key(value) for value in args.have):
            parser.error('--have 需要非空的材料名或能力词')
        plan = plan_task(entries, args.task, args.have, args.need)
        if args.json:
            print(json.dumps(plan, ensure_ascii=False))
        else:
            show_plan(plan)
        return int(any(step['status'] in ('missing', 'ambiguous') for step in plan))

    if args.need or args.have:
        parser.error('--need 和 --have 需要与 --task 一起使用')
    if args.query is None and args.group is None and not args.all and not args.json:
        overview(entries)
        return 0
    if args.group is not None:
        matches = group_matches(entries, key(args.group))
    elif key(args.query or '') in ('studio', '音视频'):
        matches = group_matches(entries, key(args.query))
    else:
        term = lookup_key(args.query or '')
        exact = [item for item in entries if key(item['name']) == term]
        matches = exact or [
            item for item in entries
            if any(term in key(s) for s in (item['name'], item['outcome'], *item['provides']))
        ]
    if args.json:
        print(json.dumps(matches, ensure_ascii=False))
    elif not matches:
        parser.exit(1, '未找到匹配项，请换用短关键词或使用 --all 查看全部。\n')
    else:
        for item in matches:
            show(item, hints=True)
    return int(not matches)


if __name__ == '__main__':
    raise SystemExit(main())
