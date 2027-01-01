"""Run a bundled CPA workflow without changing the user's working directory."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "vendor" / "adoptai"


def commands():
    return {guide.parent.name: sorted((guide.parent / "scripts").glob("*.py"))
            for guide in sorted(ROOT.glob("*/GUIDE.md"))}


def main(args):
    workflows = commands()
    if not args or args[0] in ("list", "--help", "-h"):
        for name, files in workflows.items():
            print(name, *(path.name for path in files))
        return 0
    name, *options = args
    if name not in workflows:
        sys.exit("未知工作流。运行 cpa.py list 查看名称")
    files = {path.name: path for path in workflows[name]}
    if options and options[0] in files:
        script = files[options.pop(0)]
    elif len(files) == 1:
        script = next(iter(files.values()))
    else:
        sys.exit("请指定脚本名，可选 " + ", ".join(files))
    return subprocess.run([sys.executable, str(script), *options], check=False).returncode


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
