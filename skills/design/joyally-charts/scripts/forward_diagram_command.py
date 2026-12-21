
import os
from pathlib import Path
import sys


def forward_diagram_command(legacy_file):
    name = Path(legacy_file).name
    target = Path(legacy_file).resolve().parents[2] / "joyally-diagrams" / "scripts" / name
    if not target.is_file():
        sys.exit("Install joyally-diagrams beside joyally-charts to use the legacy diagram command.")
    print(f"[deprecated] Use joyally-diagrams/scripts/{name}.", file=sys.stderr)
    os.execv(sys.executable, [sys.executable, str(target), *sys.argv[1:]])
