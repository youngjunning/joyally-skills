#!/usr/bin/env python3
"""Read npm source, lockfile and registry facts without modifying them."""

import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import urlsplit, urlunsplit


PACKAGE = re.compile(r"(?:@[a-z0-9][a-z0-9._-]*/)?[a-z0-9][a-z0-9._-]*")
DEPENDENCIES = ("dependencies", "devDependencies", "optionalDependencies", "peerDependencies")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def ancestors(path):
    return (path, *path.parents)


def display_source(value):
    if not isinstance(value, str):
        return value
    url = urlsplit(value)
    if not url.hostname:
        return value
    return urlunsplit((url.scheme, url.netloc.rsplit("@", 1)[-1], url.path, "", ""))


def consumer_status(path, name):
    manifest = read_json(path / "package.json")
    declared = {
        field: display_source(manifest[field][name])
        for field in DEPENDENCIES
        if name in manifest.get(field, {})
    }
    lock = next(
        (directory / filename for directory in ancestors(path)
         for filename in ("npm-shrinkwrap.json", "package-lock.json") if (directory / filename).is_file()),
        None,
    )
    locked = None
    if lock:
        data = read_json(lock)
        packages = data.get("packages", {})
        for directory in ancestors(path):
            relative = directory.relative_to(lock.parent) / "node_modules" / name
            locked = packages.get(relative.as_posix())
            if locked is not None or directory == lock.parent:
                break
        if not packages:
            locked = data.get("dependencies", {}).get(name)
        if locked is not None:
            locked = {
                key: display_source(locked[key])
                for key in ("version", "resolved", "integrity", "link") if key in locked
            }
    installed = None
    for directory in ancestors(path):
        candidate = directory / "node_modules" / name / "package.json"
        if candidate.is_file():
            installed = read_json(candidate).get("version")
            break
    return {
        "path": str(path), "declared": declared, "lockfile": str(lock) if lock else None,
        "locked": locked, "installedVersion": installed,
    }


def npm(cwd, *arguments):
    return subprocess.run(
        ("npm", *arguments), cwd=cwd, capture_output=True, text=True, timeout=20, check=False
    )


def choose_registry(name, cwd, specified):
    if specified:
        return specified
    if name.startswith("@"):
        scoped = npm(cwd, "config", "get", name.split("/")[0] + ":registry")
        if scoped.returncode:
            raise ValueError("npm scope registry configuration could not be read")
        if scoped.stdout.strip() not in ("", "undefined", "null"):
            return scoped.stdout.strip()
    default = npm(cwd, "config", "get", "registry")
    if default.returncode or not default.stdout.strip():
        raise ValueError("npm registry configuration could not be read")
    return default.stdout.strip()


def registry_status(name, cwd, target):
    url = urlsplit(target)
    if url.scheme not in ("http", "https") or not url.hostname or url.username or url.password or url.query or url.fragment:
        raise ValueError("use a registry URL without embedded credentials, query, or fragment")
    options = ["--registry=" + target]
    if name.startswith("@"):
        options.append("--" + name.split("/")[0] + ":registry=" + target)
    options.extend(("--prefer-online", "--fetch-retries=0", "--fetch-timeout=10000"))
    result = npm(cwd, "dist-tag", "ls", name, *options)
    if result.returncode:
        code = re.search(r"(?m)^npm (?:error|ERR!) code (\S+)", result.stderr)
        error = code.group(1) if code else "UNKNOWN"
        state = "not_found_or_not_visible" if error == "E404" else "query_failed"
        return {"url": target, "state": state, "code": error}
    tags = dict(re.findall(r"(?m)^([^\s:]+):\s+(\S+)$", result.stdout))
    version = tags.get("latest") or next(iter(tags.values()), None)
    if not version:
        return {"url": target, "state": "found", "versions": None, "tags": tags}
    # Query an existing version explicitly so npm does not have to resolve a latest tag.
    result = npm(cwd, "view", f"{name}@{version}", "versions", "--json", *options)
    versions = json.loads(result.stdout) if not result.returncode and result.stdout.strip() else None
    if not isinstance(versions, list):
        return {"url": target, "state": "query_failed", "code": "UNEXPECTED_METADATA"}
    return {"url": target, "state": "found", "versions": versions, "tags": tags}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, help="Directory containing the producer's package.json")
    parser.add_argument("--package", help="Exact npm package name, without a version or dist-tag")
    parser.add_argument("--consumer", type=Path, action="append", default=[])
    parser.add_argument("--registry", help="Registry URL, overriding npm and publishConfig")
    parser.add_argument("--local-only", action="store_true")
    parser.add_argument("--expect-tag", action="append", default=[], metavar="TAG=VERSION|absent")
    args = parser.parse_args()
    if args.local_only and args.expect_tag:
        parser.error("--expect-tag requires a registry lookup")
    expected = {}
    for value in args.expect_tag:
        tag, separator, version = value.partition("=")
        if not separator or not tag or not version or tag in expected:
            parser.error("--expect-tag must specify a unique TAG=VERSION or TAG=absent")
        expected[tag] = None if version == "absent" else version
    try:
        source = args.source or (Path.cwd() if not args.package else None)
        if source:
            source = source.resolve()
            manifest = read_json(source / "package.json")
        else:
            manifest = {}
        name = args.package or manifest.get("name")
        if not name or not PACKAGE.fullmatch(name) or (source and name != manifest.get("name")):
            parser.error("provide a valid npm package name matching the source manifest")
        info = {
            "package": name,
            "source": {"path": str(source), "version": manifest.get("version"), "private": manifest.get("private", False)}
            if source else None,
            "consumers": [consumer_status(path.resolve(), name) for path in args.consumer],
        }
        registry = {"state": "not_queried"}
        if not args.local_only:
            cwd = source or (args.consumer[0].resolve() if args.consumer else Path.cwd())
            try:
                target = choose_registry(name, cwd, args.registry or manifest.get("publishConfig", {}).get("registry"))
                registry = registry_status(name, cwd, target)
            except (OSError, ValueError, subprocess.TimeoutExpired) as error:
                registry = {"state": "query_failed", "code": type(error).__name__}
        info["registry"] = registry
        if registry["state"] == "found":
            if source and registry["versions"] is not None:
                info["source"]["published"] = manifest.get("version") in registry["versions"]
            info["tagChecks"] = [
                {"tag": tag, "expected": version, "actual": registry["tags"].get(tag),
                 "matches": registry["tags"].get(tag) == version}
                for tag, version in expected.items()
            ]
        print(json.dumps(info, ensure_ascii=False, indent=2))
        if any(not check["matches"] for check in info.get("tagChecks", [])):
            return 3
        return 0 if registry["state"] in ("found", "not_queried") else 2
    except (OSError, ValueError) as error:
        print("Cannot read the npm project: " + type(error).__name__, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
