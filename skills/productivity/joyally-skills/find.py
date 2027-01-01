"""Look up a skill or a deliverable in the bundled public directory, offline."""
import argparse
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('query', nargs='?', default='', help='Skill name or keyword')
    query = parser.parse_args().query.strip().casefold()
    entries = json.loads(Path(__file__).with_name('registry.json').read_text(encoding='utf-8'))
    exact = [item for item in entries if item['name'] == query]
    matches = exact or [item for item in entries if query in item['name']
                        or query in item['outcome'].casefold()]
    if not matches:
        parser.exit(1, '未找到匹配项，请换用短关键词或省略参数查看全部。\n')
    for item in matches:
        name, repo = item['name'], item['repository']
        print(f"{name} · {item['outcome']}")
        print(f"  公开来源  npx skills add {repo} --skill {name}" if repo else
              '  仅有历史公开快照，未登记现行公开安装源。')
        if item['helpers']:
            print("  按需协作  " + ", ".join(item['helpers']))


if __name__ == '__main__':
    main()
