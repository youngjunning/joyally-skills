"""Discover skills offline. An agent decomposes a request into one outcome and any gaps."""
import argparse
import json
from pathlib import Path


def key(text):
    return ''.join(text.casefold().split())


def candidates(entries, query):
    term = key(query)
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
          '  未登记现行公开安装源，请核对宿主可用版本，不能用历史快照代替。')
    if hints and item.get('helpers'):
        print("  常见协作（可选）  " + ", ".join(item['helpers']))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('query', nargs='?', help='技能名或短关键词')
    mode.add_argument('--group', help='按专业分组列出技能')
    mode.add_argument('--task', help='最终成果的能力词或主导技能全名')
    parser.add_argument('--need', action='append', default=[], help='仍缺的能力，可重复')
    parser.add_argument('--json', action='store_true', help='输出结构化结果')
    args = parser.parse_args()
    entries = json.loads(Path(__file__).with_name('registry.json').read_text(encoding='utf-8'))

    if args.task is not None:
        # Never infer requirements from helper lists, inputs or the delivery medium.
        plan = []
        selected = set()
        for i, term in enumerate([args.task, *args.need]):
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
            plan.append(dict(role='lead' if i == 0 else 'support', request=term,
                             status=status, candidates=options))
        if args.json:
            print(json.dumps(plan, ensure_ascii=False))
        else:
            labels = {'candidate': '候选', 'covered': '已列出，无需重复调用',
                      'missing': '未匹配，请核对目录与宿主', 'ambiguous': '需按验收条件区分'}
            for step in plan:
                role = '主导' if step['role'] == 'lead' else '协作'
                print(f"{role} · {step['request']} · {labels[step['status']]}")
                if step['status'] != 'covered':
                    for item in step['candidates']:
                        show(item)
        return int(any(step['status'] in ('missing', 'ambiguous') for step in plan))

    if args.need:
        parser.error('--need 需要与 --task 一起使用')
    if args.group is not None:
        matches = [item for item in entries if key(item['group']) == key(args.group)]
    else:
        term = key(args.query or '')
        exact = [item for item in entries if key(item['name']) == term]
        matches = exact or [
            item for item in entries
            if any(term in key(s) for s in (item['name'], item['outcome'], *item['provides']))
        ]
    if args.json:
        print(json.dumps(matches, ensure_ascii=False))
    elif not matches:
        parser.exit(1, '未找到匹配项，请换用短关键词或省略参数查看全部。\n')
    else:
        for item in matches:
            show(item, hints=True)
    return int(not matches)


if __name__ == '__main__':
    raise SystemExit(main())
