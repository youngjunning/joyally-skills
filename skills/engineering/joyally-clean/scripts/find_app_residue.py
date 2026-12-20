"""Read-only locator for conventionally named per-user macOS app data."""
import argparse
import json
from pathlib import Path
import re
import stat


def locate(library, bundle):
    found, unchecked = [], []
    for section, suffix in (
        ("Caches", ""), ("Logs", ""), ("Preferences", ".plist"),
        ("Saved Application State", ".savedState"), ("Application Support", ""),
        ("HTTPStorages", ""), ("WebKit", ""), ("Containers", ""),
    ):
        relative = Path(section) / (bundle + suffix)
        try:
            if (library / section).is_symlink():
                unchecked.append(section)
                continue
            mode = (library / relative).lstat().st_mode
        except FileNotFoundError:
            continue
        except OSError:
            unchecked.append(section)
            continue
        kind = "link" if stat.S_ISLNK(mode) else "directory" if stat.S_ISDIR(mode) else "entry"
        found.append({"relative": str(relative), "type": kind})
    return {"bundle_id": bundle, "exact_matches": found, "unchecked": unchecked}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bundle_id")
    parser.add_argument("--library", type=Path, default=Path.home() / "Library")
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+", args.bundle_id):
        parser.error("expected one dotted bundle identifier")
    if args.library.is_symlink() or not args.library.is_dir():
        parser.error("expected an accessible Library directory")
    print(json.dumps(locate(args.library, args.bundle_id), indent=2, ensure_ascii=False))
