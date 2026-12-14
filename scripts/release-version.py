#!/usr/bin/env python3
"""Select release tags without changing the agent's upstream version."""
import json
import re
import sys
from pathlib import Path

BASE = r"v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)"
TAG = re.compile(r"(extra|windows)-" + BASE + r"(?:-security\.([1-9][0-9]*))?")
ROOT = Path(__file__).resolve().parents[1]


def key(tag, component):
    match = TAG.fullmatch(tag)
    if not match or match[1] != component:
        return None
    return tuple(int(x or 0) for x in match.groups()[1:])


def published(items, component):
    return [item["tagName"] for item in items
            if not item["isDraft"] and not item["isPrerelease"]
            and key(item["tagName"], component) is not None]


def choose(component, base, root=ROOT):
    if not re.fullmatch(BASE, base):
        raise ValueError("Invalid upstream version: " + base)
    normal = component + "-" + base
    if component == "windows":
        config = root / "windows/security-revision"
        if not config.exists():
            return normal
        fields = config.read_text().split()
        if (len(fields) != 2 or fields[0] != base
                or not re.fullmatch(r"0|[1-9][0-9]*", fields[1])):
            raise ValueError("Reset windows/security-revision to the new upstream version and revision 0")
        return normal + "-security." + fields[1] if int(fields[1]) else normal
    if component != "extra":
        raise ValueError("Unknown component")
    revisions = []
    for path in (root / "security").glob(normal + "-security.*"):
        if not path.is_dir():
            continue
        if key(path.name, component) is None:
            raise ValueError("Invalid security revision directory: " + path.name)
        if not (path / "Cargo.lock").is_file() or not (path / "upstream-lock.sha").is_file():
            raise ValueError("Incomplete security revision: " + path.name)
        if not re.fullmatch(r"[0-9a-f]{40}", (path / "upstream-lock.sha").read_text().strip()):
            raise ValueError("Invalid upstream lock provenance: " + path.name)
        revisions.append(path.name)
    return max(revisions, key=lambda tag: key(tag, component), default=normal)


def extra_publish_tag(base, root=ROOT):
    """Keep build-only compatibility revisions separate from security fixes."""
    lock_tag = choose("extra", base, root)
    path = root / "release" / lock_tag / "compat-revision"
    if not path.exists():
        return lock_tag
    revision = path.read_text().strip()
    if not re.fullmatch(r"[1-9][0-9]*", revision):
        raise ValueError("Invalid compatibility revision: " + str(path))
    return lock_tag + "-compat." + revision

def main(args):
    if len(args) == 2 and args[0] in ("extra", "windows"):
        print(choose(*args))
    elif len(args) == 2 and args[0] == "extra-publish":
        print(extra_publish_tag(args[1]))
    elif args == ["latest-windows"]:
        tags = published(json.load(sys.stdin), "windows")
        if not tags:
            raise ValueError("No published Windows release")
        print(max(tags, key=lambda tag: key(tag, "windows")))
    else:
        raise ValueError("Usage: release-version.py extra|extra-publish|windows vX.Y.Z, or latest-windows")


if __name__ == "__main__":
    main(sys.argv[1:])
